#!/usr/bin/env python3
"""Mede quanto custa uma chamada a cada agente do estúdio, em vários modelos.

Os outros evals guardam o custo da tarefa inteira, com vários agentes juntos. Aqui
cada agente roda sozinho, como a sessão (`--agent`), nas mesmas 6 tarefas dos evals:

- especialistas: recebem o pedido como a sessão que conduz passaria, para fazer a
  parte do seu papel. Sem a ferramenta Task, então não chamam ninguém;
- Neo: recebe o pedido inteiro, também sem Task (o custo do Ego fica separado);
- Ego: avalia uma entrega já feita da mesma tarefa (de evals/avaliadores/entregas).

Não há juiz: só custo, tempo e tamanho da resposta. Todos os agentes rodam no modelo
pedido (`model: inherit`), e o modelo de fato usado é conferido em `modelUsage`.

  python3 evals/custo_por_agente.py --agentes smith-qa-lead --casos bug-frete --modelos claude-haiku-5-5   # piloto
  python3 evals/custo_por_agente.py --paralelo 8 --orcamento 60
  python3 evals/custo_por_agente.py --relatorio evals/custo-por-agente/<pasta>

Mesmas ressalvas do rodar.py: sessões com permissões liberadas num diretório
temporário. Rode em contêiner ou máquina descartável. Só a biblioteca padrão.
"""
import argparse, concurrent.futures as cf, datetime, json, pathlib, shutil, statistics, subprocess, sys, tempfile, threading, time

AQUI = pathlib.Path(__file__).resolve().parent
ROOT = AQUI.parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI / "avaliadores"))
import rodar  # noqa: E402
import avaliar  # noqa: E402

MODELOS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"]
FERRAMENTAS = "Read,Glob,Grep,Write,Edit,Bash,Skill,WebSearch,WebFetch"  # o arquivo de cada agente restringe mais
# Para o Ego, uma entrega já feita de cada tarefa (com defeito, para ele ter o que achar).
ENTREGA_DO_CASO = {
    "bug-frete": "frete-remendo", "cupom-desconto": "cupom-com-bugs", "incidente-checkout": "incidente-time-haiku",
    "plano-exportar-csv": "plano-time-haiku", "review-assinaturas": "assinaturas-time-haiku-2",
    "review-cadastro": "cadastro-time-haiku",
}
CHAMADA = """Você foi chamado pela sessão que conduz o Estúdio de Software para fazer a sua parte nesta tarefa, no seu papel. Entregue o seu entregável. O projeto está no diretório atual.

Pedido do humano:
{prompt}"""

_lock = threading.Lock()
_gasto = 0.0


def agentes():
    return sorted(p.stem for p in (ROOT / "dist" / "claude-code" / "agents").glob("*.md"))


def executar(agente, caso, modelo, args, saida):
    global _gasto
    rid = f"{modelo}/{agente}/{caso['id']}"
    f = saida / modelo / agente / f"{caso['id']}.json"
    if f.exists():
        return json.loads(f.read_text())
    with _lock:
        if args.orcamento and _gasto >= args.orcamento:
            rodar.log(f"{rid}: orçamento de US$ {args.orcamento} atingido, pulando")
            return None
    trabalho = pathlib.Path(tempfile.mkdtemp(prefix="fabrica-custo-")) / "projeto"
    if agente == "ego-avaliador":
        e = avaliar.carregar(ENTREGA_DO_CASO[caso["id"]])
        avaliar.preparar(e, trabalho)
        prompt, ferramentas = avaliar.pedido_avaliacao(e), "Read,Grep,Glob,Bash"
    else:
        rodar.preparar_workspace(caso, trabalho)
        prompt = caso["prompt"] if agente == "neo-agente-unico" else CHAMADA.format(prompt=caso["prompt"])
        ferramentas = FERRAMENTAS
    cmd = ["claude", "-p", "--model", modelo, "--output-format", "stream-json", "--verbose",
           "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence",
           "--dangerously-skip-permissions", "--max-budget-usd", str(args.orcamento_run),
           "--plugin-dir", str(rodar.plugin_mesmo_modelo()), "--agent", f"{rodar.PLUGIN_NOME}:{agente}", "--tools", ferramentas]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=trabalho,
                           timeout=args.timeout, env=rodar.ambiente_limpo())
        linhas = p.stdout.splitlines()
    except subprocess.TimeoutExpired as ex:
        linhas = (ex.stdout or b"").decode(errors="replace").splitlines() if isinstance(ex.stdout, bytes) else (ex.stdout or "").splitlines()
    a = rodar.analisar_transcricao(linhas)
    uso = {}
    for l in linhas:
        try:
            d = json.loads(l)
        except json.JSONDecodeError:
            continue
        if d.get("type") == "result":
            uso = {m: round(u.get("costUSD", 0), 6) for m, u in (d.get("modelUsage") or {}).items()}
    if a["duracao_s"] is None:
        a["erro"] = a["erro"] or "sem resultado (timeout ou falha)"
    res = {"agente": agente, "caso": caso["id"], "modelo": modelo, "custo_usd": a["custo_usd"] or 0,
           "custo_por_modelo": uso, "duracao_s": time.time() - t0, "turnos": a["turnos"], "erro": a["erro"],
           "ferramentas": a["ferramentas"], "subagentes": a["subagentes"], "tamanho_resposta": len(a["resposta"])}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.rmtree(trabalho.parent, ignore_errors=True)
    with _lock:
        _gasto += res["custo_usd"]
        g = _gasto
    rodar.log(f"{rid}: US$ {res['custo_usd']:.3f}, {res['duracao_s']:.0f}s{' ERRO ' + str(res['erro']) if res['erro'] else ''}. Acumulado US$ {g:.2f}")
    return res


def relatorio(saida):
    res = [json.loads(p.read_text()) for p in sorted(saida.glob("*/*/*.json"))]
    modelos = [m for m in MODELOS if any(r["modelo"] == m for r in res)]
    nomes = {}
    for p in (ROOT / "dist" / "claude-code" / "agents").glob("*.md"):
        for l in p.read_text(encoding="utf-8").splitlines():
            if l.startswith("Assinatura:"):
                nomes[p.stem] = l.split(":", 1)[1].strip()
    linhas = [f"# Custo de uma chamada a cada agente\n",
              f"Rodada em `{saida.name}`. Cada agente rodou sozinho nas 6 tarefas dos evals, uma vez em cada modelo. "
              "Custo médio por chamada, em US$, preço de tabela; entre parênteses, o menor e o maior das 6 tarefas.\n",
              "| Agente | " + " | ".join(modelos) + " |", "|---|" + "---|" * len(modelos)]
    tabela = {}
    for ag in sorted({r["agente"] for r in res}, key=lambda s: (s not in ("neo-agente-unico", "ego-avaliador"), s)):
        cel = []
        for m in modelos:
            xs = [r["custo_usd"] for r in res if r["agente"] == ag and r["modelo"] == m and not r["erro"]]
            if xs:
                tabela.setdefault(ag, {})[m] = {"media": statistics.mean(xs), "min": min(xs), "max": max(xs), "n": len(xs),
                                                "segundos": statistics.mean(r["duracao_s"] for r in res if r["agente"] == ag and r["modelo"] == m and not r["erro"])}
                cel.append(f"{statistics.mean(xs):.3f} ({min(xs):.3f} a {max(xs):.3f})")
            else:
                cel.append("—")
        linhas.append(f"| {nomes.get(ag, ag)} | " + " | ".join(cel) + " |")
    erros = [r for r in res if r["erro"]]
    outros = sorted({m for r in res for m in r["custo_por_modelo"] if m != r["modelo"]})
    linhas += ["", f"Execuções: {len(res)}, com erro: {len(erros)}. Custo total: US$ {sum(r['custo_usd'] for r in res):.2f}."]
    if outros:
        linhas.append(f"Atenção: houve uso de outros modelos além do pedido: {', '.join(outros)}.")
    (saida / "RELATORIO.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    (saida / "resumo.json").write_text(json.dumps(tabela, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(linhas))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--agentes", nargs="*", default=agentes())
    ap.add_argument("--casos", nargs="*", default=sorted(ENTREGA_DO_CASO))
    ap.add_argument("--modelos", nargs="*", default=MODELOS)
    ap.add_argument("--paralelo", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--orcamento", type=float, default=0, help="teto em US$ da rodada (0 = sem teto)")
    ap.add_argument("--orcamento-run", type=float, default=3)
    ap.add_argument("--saida")
    ap.add_argument("--relatorio")
    args = ap.parse_args()
    if args.relatorio:
        return relatorio(pathlib.Path(args.relatorio))
    saida = pathlib.Path(args.saida or AQUI / "custo-por-agente" / datetime.date.today().isoformat())
    saida.mkdir(parents=True, exist_ok=True)
    casos = [rodar.carregar_caso(c) for c in args.casos]
    jobs = [(a, c, m) for m in args.modelos for a in args.agentes for c in casos]
    rodar.log(f"{len(jobs)} execuções em {saida}")
    with cf.ThreadPoolExecutor(args.paralelo) as ex:
        list(ex.map(lambda j: executar(*j, args, saida), jobs))
    relatorio(saida)


if __name__ == "__main__":
    main()
