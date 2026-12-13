#!/usr/bin/env python3
"""Gera as instruções de cada configuração ("braço") do eval a partir de src/.

  python3 evals/bracos.py          # regenera evals/bracos/*.md
  python3 evals/bracos.py --check  # falha se estiverem desatualizados

Os três braços recebem a MESMA tarefa e o MESMO modelo. Muda só a estrutura:

- especialistas: o plugin do estúdio (subagentes + skills), as instruções do
  AGENTS.md e uma regra explícita: a sessão principal só conduz e delega cada
  responsabilidade ao subagente do papel. É a arquitetura "um para cada".
- especialistas-livre: igual, mas sem a regra de delegar. Mostra o que o modelo
  faz sozinho com o estúdio instalado (no piloto, ele não delegou).
- generalista:   um único agente com TODO o conteúdo dos papéis (missão,
  responsabilidades, entregável, definição de pronto), as regras de segurança e
  o "Prova antes do aval". Sem subagentes: a ferramenta de delegar é retirada.
- sem-fabrica:   o Claude Code puro, sem nada do estúdio. Serve de régua.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "evals" / "bracos"

SECOES = ["Missão", "Responsabilidades", "Entregável", "Definição de Pronto"]


def fm_split(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    return m.group(1), m.group(2)


def secoes(body):
    """Divide o corpo em {titulo: texto} pelas seções de nível 2."""
    partes = re.split(r"^## ", body, flags=re.M)
    out = {}
    for p in partes[1:]:
        titulo, _, texto = p.partition("\n")
        out[titulo.strip()] = texto.strip()
    return out


def especialistas():
    agents_md = (ROOT / "dist" / "universal" / "AGENTS.md").read_text(encoding="utf-8")
    m = re.search(r"<!-- estudio-de-software:inicio -->\n(.*)<!-- estudio-de-software:fim -->", agents_md, re.S)
    texto = m.group(1)
    # No Claude Code os papéis são subagentes do plugin, com prefixo estudio:
    texto = re.sub(r"`\.agents/estudio/agents/([a-z0-9-]+)\.md`", r"`estudio:\1`", texto)
    texto = texto.replace("(`m-engineering-manager`)", "(`estudio:m-engineering-manager`)")
    texto = texto.replace("| Arquivo |", "| Subagente |")
    texto = texto.replace("definidos em `.agents/estudio/agents/<nome>.md`", "definidos nos subagentes `estudio:<nome>` do plugin")
    texto = texto.replace("skill `estudio-metodo`", "skill `estudio:metodo`")
    texto = re.sub(r"`estudio-(missao|daily|review|adr|incidente|fechar|retro)`", r"`estudio:\1`", texto)
    return texto.strip() + "\n"


DELEGAR = """
### Regra desta sessão: modo time. Você conduz, os especialistas fazem
O humano pediu o modo time ("use o time"): não assuma o papel do Neo. Você é a sessão que conduz o estúdio. Não faça você mesmo o trabalho de um papel. Para cada responsabilidade que o pedido exige, chame o subagente daquele papel (ferramenta Task, `subagent_type` = nome do subagente na tabela), passe o contexto e os caminhos dos arquivos, e depois consolide o que os especialistas devolveram numa resposta única para o humano. Pedido pequeno não precisa de missão completa nem do M, mas o trabalho ainda é feito pelo especialista do papel (por exemplo, Q corrige e Smith confere).
"""


def generalista():
    blocos = []
    # Os papéis: os revisores com veto e o pesquisador (src/agents) e os que só existem como skill (src/papeis, desde a v0.8.0).
    for p in sorted(list((SRC / "agents").glob("*.md")) + list((SRC / "papeis").glob("*.md")), key=lambda p: p.stem):
        if p.stem in ("neo-agente-unico", "ego-avaliador"):  # o agente único (o braço é a versão de referência dele) e o avaliador, que não é um papel
            continue
        _, body = fm_split(p.read_text(encoding="utf-8"))
        h = re.search(r"^# Agente (.+?): (.+)$", body, re.M)
        nome, papel = h.group(1), h.group(2)
        s = secoes(body)
        partes = [f"### {papel}"]
        for t in SECOES:
            if t in s:
                texto = s[t]
                partes.append(f"**{t}**\n{texto}")
        blocos.append("\n\n".join(partes))
    seguranca = (SRC / "skills" / "estudio-metodo" / "regras-de-seguranca.md").read_text(encoding="utf-8")
    metodo = (SRC / "skills" / "estudio-metodo" / "SKILL.md").read_text(encoding="utf-8")
    prova = re.search(r"## Prova antes do aval\n(.*?)\n## ", metodo, re.S).group(1).strip()
    cab = """## Agente único do estúdio

Você é o agente único deste projeto. Você acumula, sozinho, as 17 responsabilidades de um time de produto e engenharia descritas abaixo. Não existe outro agente para quem delegar: você faz tudo.

### Como trabalhar
- Para cada pedido, decida quais responsabilidades abaixo ele exige e cubra cada uma delas você mesmo, na ordem que fizer sentido (produto, design, arquitetura, código, qualidade, acessibilidade, segurança, privacidade, operação, dados, documentação, comunicação).
- Antes de dar um trabalho por pronto ou aprovar algo, passe pelas checagens que têm poder de veto: arquitetura, código (merge), qualidade, acessibilidade, segurança, privacidade e jurídico, deploy. Se uma delas reprova, o trabalho não está aprovado.
- Quando o texto de uma responsabilidade citar outro papel pelo nome (M, Smith, Hunt, Q...), entenda como "você, naquele papel".
- Pedido pequeno (pergunta, ajuste de uma linha) não precisa de cerimônia: resolva direto.
- Pedido não trivial vira missão: guarde os entregáveis em `docs/missoes/<AAAA-MM-DD>-<slug>/`, com `STATUS.md`.
- Merge, deploy, mudança em produção, mensagem para fora e aceite de ADR exigem um humano. Seu "aprovado" é só um parecer.
"""
    return (cab + "\n### Prova antes do aval\n" + prova + "\n\n### Segurança\n"
            + seguranca.split("\n", 1)[1].strip() + "\n\n## As 17 responsabilidades\n\n"
            + "\n\n---\n\n".join(blocos) + "\n")


def main():
    arquivos = {"especialistas.md": especialistas() + DELEGAR, "especialistas-livre.md": especialistas(),
                "generalista.md": generalista()}
    if "--check" in sys.argv:
        ruins = [n for n, t in arquivos.items() if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != t]
        if ruins:
            sys.exit("Desatualizado: " + ", ".join(ruins) + ". Rode python3 evals/bracos.py")
        print("bracos ok")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for n, t in arquivos.items():
        (OUT / n).write_text(t, encoding="utf-8")
        print(f"gerado evals/bracos/{n} ({len(t)} caracteres)")


if __name__ == "__main__":
    main()
