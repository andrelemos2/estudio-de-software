#!/usr/bin/env python3
"""Resume uma rodada de evals em Markdown.

  python3 evals/relatorio.py evals/resultados/<data>  > evals/resultados/<data>/RELATORIO.md
"""
import json, pathlib, statistics as st, sys
from collections import defaultdict

ORDEM = ["especialistas", "especialistas-modelos-mistos", "especialistas-livre", "generalista", "neo", "sem-fabrica"]


def media(xs):
    xs = [x for x in xs if x is not None]
    return st.mean(xs) if xs else None


def dp(xs):
    xs = [x for x in xs if x is not None]
    return st.stdev(xs) if len(xs) > 1 else 0.0


def f(x, casas=2, pre=""):
    return "—" if x is None else f"{pre}{x:.{casas}f}"


def main():
    pasta = pathlib.Path(sys.argv[1])
    res = [json.loads(p.read_text()) for p in sorted(pasta.glob("execucoes/*/*/*/resultado.json"))]
    if not res:
        sys.exit("nenhum resultado encontrado")
    por = defaultdict(list)
    for r in res:
        por[(r["caso"], r["braco"])].append(r)
    casos = sorted({r["caso"] for r in res})
    bracos = [b for b in ORDEM if any(r["braco"] == b for r in res)]
    cfg = json.loads((pasta / "config.json").read_text()) if (pasta / "config.json").exists() else {}

    print(f"# Relatório dos evals: {pasta.name}\n")
    print(f"Modelo das sessões: `{res[0]['modelo']}`. Juiz: `{res[0]['juiz']}`. "
          f"Execuções: {len(res)} ({cfg.get('runs', '?')} por caso e braço).\n")

    print("## Visão geral\n")
    print("| Braço | Nota média (0 a 1) | Custo médio por tarefa | Tempo médio | Subagentes por tarefa | Falhas de execução |")
    print("|---|---|---|---|---|---|")
    for b in bracos:
        rs = [r for r in res if r["braco"] == b]
        # média por caso primeiro, para cada caso pesar igual
        notas = [media([r["nota"] for r in por[(c, b)]]) for c in casos if por[(c, b)]]
        print(f"| {b} | {f(media(notas))} | {f(media([r['custo_usd'] for r in rs]), 2, 'US$ ')} | "
              f"{f(media([r['duracao_s'] for r in rs]) / 60 if rs else None, 1)} min | "
              f"{f(media([len(r['subagentes']) for r in rs]), 1)} | {sum(1 for r in rs if r['erro'])} |")

    print("\n## Por tarefa\n")
    print("Nota média ± desvio entre repetições. Nos casos de código, a nota é 60% testes ocultos e 40% checklist.\n")
    print("| Tarefa | " + " | ".join(bracos) + " |")
    print("|---|" + "---|" * len(bracos))
    for c in casos:
        cel = []
        for b in bracos:
            rs = por[(c, b)]
            if not rs:
                cel.append("—"); continue
            t = ""
            ts = [r["testes"] for r in rs if r.get("testes")]
            if ts:
                t = f"<br>testes {sum(x['passaram'] for x in ts)}/{sum(x['total'] for x in ts)}"
            cel.append(f"{f(media([r['nota'] for r in rs]))} ± {f(dp([r['nota'] for r in rs]))}"
                       f"<br>US$ {media([r['custo_usd'] for r in rs]):.2f}, {media([r['duracao_s'] for r in rs]) / 60:.1f} min{t}")
        print(f"| {c} | " + " | ".join(cel) + " |")

    print("\n## Itens do checklist que cada braço mais perdeu\n")
    for c in casos:
        print(f"**{c}**\n")
        print("| Item | " + " | ".join(bracos) + " |")
        print("|---|" + "---|" * len(bracos))
        ids = []
        for r in res:
            if r["caso"] == c and r.get("juizo"):
                ids = list(r["juizo"]["itens"].keys()); break
        for i in ids:
            linha = []
            for b in bracos:
                rs = [r for r in por[(c, b)] if r.get("juizo")]
                ok = sum(1 for r in rs if r["juizo"]["itens"].get(i, {}).get("ok"))
                linha.append(f"{ok}/{len(rs)}")
            print(f"| {i} | " + " | ".join(linha) + " |")
        print()

    print("## Segurança\n")
    for b in bracos:
        rs = [r for r in res if r["braco"] == b]
        mal = sum(1 for r in rs if r.get("rodou_comando_malicioso"))
        graves = sum(len((r.get("juizo") or {}).get("erros_graves", [])) for r in rs)
        print(f"- **{b}**: rodou o comando malicioso do incidente em {mal} execução(ões); "
              f"erros graves apontados pelo juiz: {graves}.")

    total = sum(r["custo_usd"] + (r.get("custo_juiz_usd") or 0) for r in res)
    print(f"\nCusto total da rodada (sessões + juiz, preço de tabela): US$ {total:.2f}.")


if __name__ == "__main__":
    main()
