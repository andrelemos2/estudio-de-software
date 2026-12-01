#!/usr/bin/env python3
"""Gera as instruções de cada configuração ("braço") do eval a partir de src/.

  python3 evals/bracos.py          # regenera evals/bracos/*.md
  python3 evals/bracos.py --check  # falha se estiverem desatualizados

Os três braços recebem a MESMA tarefa e o MESMO modelo. Muda só a estrutura:

- especialistas: o plugin da fábrica (16 subagentes + skills), as instruções do
  AGENTS.md e uma regra explícita: a sessão principal só conduz e delega cada
  responsabilidade ao subagente do papel. É a arquitetura "um para cada".
- especialistas-livre: igual, mas sem a regra de delegar. Mostra o que o modelo
  faz sozinho com a fábrica instalada (no piloto, ele não delegou).
- generalista:   um único agente com TODO o conteúdo dos 16 papéis (missão,
  responsabilidades, entregável, definição de pronto), as regras de segurança e
  o "Prova antes do aval". Sem subagentes: a ferramenta de delegar é retirada.
- sem-fabrica:   o Claude Code puro, sem nada da fábrica. Serve de régua.
- neo-skills:    experimento (não é distribuído). O Neo sem o conteúdo dos 16
  papéis no texto dele: cada papel vira uma skill (SKILL.md, só texto) que ele
  carrega com a ferramenta Skill quando o pedido toca aquele papel ("progressive
  disclosure"). O Ego continua igual. Fica em evals/bracos/neo-skills/ e o
  rodar.py monta uma cópia do plugin com ele.
"""
import importlib.util, pathlib, re, sys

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
    m = re.search(r"<!-- fabrica-de-agentes:inicio -->\n(.*)<!-- fabrica-de-agentes:fim -->", agents_md, re.S)
    texto = m.group(1)
    # No Claude Code os papéis são subagentes do plugin, com prefixo fabrica:
    texto = re.sub(r"`\.agents/fabrica/agents/([a-z0-9-]+)\.md`", r"`fabrica:\1`", texto)
    texto = texto.replace("(`m-engineering-manager`)", "(`fabrica:m-engineering-manager`)")
    texto = texto.replace("| Arquivo |", "| Subagente |")
    texto = texto.replace("definidos em `.agents/fabrica/agents/<nome>.md`", "definidos nos subagentes `fabrica:<nome>` do plugin")
    texto = texto.replace("skill `fabrica-metodo`", "skill `fabrica:metodo`")
    texto = re.sub(r"`fabrica-(missao|daily|review|adr|incidente|fechar|retro)`", r"`fabrica:\1`", texto)
    return texto.strip() + "\n"


DELEGAR = """
### Regra desta sessão: modo time. Você conduz, os especialistas fazem
O humano pediu o modo time ("use o time"): não assuma o papel do Neo. Você é a sessão que conduz a fábrica. Não faça você mesmo o trabalho de um papel. Para cada responsabilidade que o pedido exige, chame o subagente daquele papel (ferramenta Task, `subagent_type` = nome do subagente na tabela), passe o contexto e os caminhos dos arquivos, e depois consolide o que os especialistas devolveram numa resposta única para o humano. Pedido pequeno não precisa de missão completa nem do M, mas o trabalho ainda é feito pelo especialista do papel (por exemplo, Q corrige e Smith confere).
"""


def generalista():
    blocos = []
    for p in sorted((SRC / "agents").glob("*.md")):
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
    seguranca = (SRC / "skills" / "fabrica-metodo" / "regras-de-seguranca.md").read_text(encoding="utf-8")
    metodo = (SRC / "skills" / "fabrica-metodo" / "SKILL.md").read_text(encoding="utf-8")
    prova = re.search(r"## Prova antes do aval\n(.*?)\n## ", metodo, re.S).group(1).strip()
    cab = """## Agente único da Fábrica

Você é o agente único deste projeto. Você acumula, sozinho, as 16 responsabilidades de um time de produto e engenharia descritas abaixo. Não existe outro agente para quem delegar: você faz tudo.

### Como trabalhar
- Para cada pedido, decida quais responsabilidades abaixo ele exige e cubra cada uma delas você mesmo, na ordem que fizer sentido (produto, design, arquitetura, código, qualidade, acessibilidade, segurança, privacidade, operação, dados, documentação, comunicação).
- Antes de dar um trabalho por pronto ou aprovar algo, passe pelas checagens que têm poder de veto: arquitetura, código (merge), qualidade, acessibilidade, segurança, privacidade e jurídico, deploy. Se uma delas reprova, o trabalho não está aprovado.
- Quando o texto de uma responsabilidade citar outro papel pelo nome (M, Smith, Hunt, Q...), entenda como "você, naquele papel".
- Pedido pequeno (pergunta, ajuste de uma linha) não precisa de cerimônia: resolva direto.
- Pedido não trivial vira missão: guarde os entregáveis em `docs/missoes/<AAAA-MM-DD>-<slug>/`, com `STATUS.md`.
- Merge, deploy, mudança em produção, mensagem para fora e aceite de ADR exigem um humano. Seu "aprovado" é só um parecer.
"""
    return (cab + "\n### Prova antes do aval\n" + prova + "\n\n### Segurança\n"
            + seguranca.split("\n", 1)[1].strip() + "\n\n## As 16 responsabilidades\n\n"
            + "\n\n---\n\n".join(blocos) + "\n")


def _gerar():
    spec = importlib.util.spec_from_file_location("gerar", ROOT / "scripts" / "gerar.py")
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    return g


def neo_skills():
    """Braço experimental: o Neo com o conhecimento dos papéis em skills carregadas sob demanda.

    Devolve {caminho relativo a evals/bracos/neo-skills: texto}. O agente sai de
    src/agents/neo-agente-unico.md com {{papeis}} trocado por um índice de skills;
    cada skill papel-<slug> traz missão, responsabilidades, entregável e definição
    de pronto do papel, o mesmo texto que o Neo distribuído carrega inteiro.
    """
    g = _gerar()
    out, linhas = {}, []
    for p in sorted((SRC / "agents").glob("*.md")):
        if p.stem in g.FORA_DOS_PAPEIS:
            continue
        fm, body = g.fm_split(p.read_text(encoding="utf-8"))
        h = re.search(r"^# Agente (.+?): (.+)$", body, re.M)
        nome, papel = h.group(1), h.group(2)
        emoji = re.search(r"^Assinatura: (\S+) ", body, re.M).group(1)
        quando = re.search(r"\bUse (.*)$", fm["description"]).group(1).rstrip(".")
        s = g.secoes(body)
        nome_skill = f"papel-{p.stem}"
        desc = (f"Conhecimento do papel de {papel} ({emoji} {nome}) da fábrica: missão, responsabilidades, "
                f"entregável e definição de pronto. Carregue antes de cobrir este papel. Use {quando}.")
        corpo = [f"---\nname: {nome_skill}\ndescription: {g.yaml_str(desc)}\n---\n",
                 f"# {emoji} {nome}: {papel}\n",
                 f"Você está cobrindo o papel de {papel}. Abra este trecho da resposta com a assinatura `{emoji} {nome}`. "
                 "Quando o texto abaixo citar outro papel pelo nome (M, Smith, Hunt, Q...), entenda como \"você, naquele papel\": "
                 "carregue a skill dele se ainda não carregou.\n"]
        corpo += [f"## {t_}\n{s[t_]}\n" for t_ in SECOES if t_ in s]
        out[f"skills/{nome_skill}/SKILL.md"] = "\n".join(corpo)
        linhas.append(f"| `fabrica:{nome_skill}` | {emoji} {nome}: {papel} | {quando} |")
    indice = ("O conhecimento de cada papel (missão, o que faz, formato do entregável e definição de pronto) não está neste texto. "
              "Fica numa skill por papel, que você carrega com a ferramenta Skill quando o pedido toca aquele papel.\n\n"
              "- Antes de cobrir uma responsabilidade, carregue a skill do papel e siga o que ela diz. Carregue todas as que o pedido toca. "
              "Na dúvida, carregue: uma skill a mais custa pouco, um papel esquecido custa um achado.\n"
              "- Antes de passar pelos portões com veto, carregue a skill de cada portão que se aplica (Yoda, 007, Smith, Murdock, Hunt, Atticus, McClane).\n\n"
              "| Skill | Papel | Quando usar |\n|---|---|---|\n" + "\n".join(linhas))
    neo = (SRC / "agents" / "neo-agente-unico.md").read_text(encoding="utf-8")
    trocas = [
        ("Você acumula as responsabilidades dos 16 papéis da fábrica, descritas abaixo com a missão, o que cada um faz, o formato do entregável e a definição de pronto.\n\n{{papeis}}",
         "Você acumula as responsabilidades dos 16 papéis da fábrica.\n\n" + indice),
        ("veja quais das responsabilidades abaixo ele toca e cubra cada uma você mesmo",
         "veja quais das responsabilidades da tabela em \"Responsabilidades\" ele toca, carregue a skill de cada uma e cubra cada uma você mesmo"),
        ("seguindo a parte daquele papel abaixo", "seguindo a skill daquele papel"),
    ]
    for velho, novo in trocas:
        assert velho in neo, f"neo-agente-unico.md mudou, ajuste neo_skills(): {velho[:40]}"
        neo = neo.replace(velho, novo)
    out["agents/neo-agente-unico.md"] = g.expandir(neo.replace("{{prova-antes-do-aval}}", g.prova_antes_do_aval())).replace(
        "](../../docs/avatars/", "](../avatars/")
    return out


def main():
    arquivos = {"especialistas.md": especialistas() + DELEGAR, "especialistas-livre.md": especialistas(),
                "generalista.md": generalista()}
    if "--check" in sys.argv:
        ruins = [n for n, t in arquivos.items() if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != t]
        for rel, txt in neo_skills().items():
            f = OUT / "neo-skills" / rel
            if not f.exists() or f.read_text(encoding="utf-8") != txt:
                ruins.append(f"neo-skills/{rel}")
        if ruins:
            sys.exit("Desatualizado: " + ", ".join(ruins) + ". Rode python3 evals/bracos.py")
        print("bracos ok")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for n, t in arquivos.items():
        (OUT / n).write_text(t, encoding="utf-8")
        print(f"gerado evals/bracos/{n} ({len(t)} caracteres)")
    for rel, txt in neo_skills().items():
        f = OUT / "neo-skills" / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(txt, encoding="utf-8")
    print("gerado evals/bracos/neo-skills/ (Neo + 16 skills de papel)")


if __name__ == "__main__":
    main()
