#!/usr/bin/env python3
"""Gera os formatos de cada ferramenta a partir de src/.

Uso de mantenedor (roda no CI). Quem instala a fábrica NÃO precisa rodar isto:
os arquivos gerados em dist/ já vêm versionados no repositório.

  python3 scripts/gerar.py           # regenera dist/
  python3 scripts/gerar.py --check   # falha se dist/ estiver diferente de src/
Só usa a biblioteca padrão do Python.
"""
import json, pathlib, re, shutil, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
VERSION = "0.7.0"
PRINCIPAL = "neo-agente-unico"  # agente único, modo padrão. Trocar o nome: renomeie o arquivo em src/agents e mude aqui.
AVALIADOR = "ego-avaliador"  # avaliador independente de cada tarefa. Não é um dos 16 papéis.
FORA_DOS_PAPEIS = {PRINCIPAL, AVALIADOR}

def fm_split(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1); fm[k.strip()] = v.strip()
    return fm, m.group(2)

SECOES_PAPEL = ["Missão", "Responsabilidades", "Entregável", "Definição de Pronto"]

def secoes(body):
    out = {}
    for parte in re.split(r"^## ", body, flags=re.M)[1:]:
        titulo, _, texto = parte.partition("\n")
        out[titulo.strip()] = texto.strip()
    return out

def papeis():
    """Conteúdo dos 16 especialistas, juntado para o agente único (placeholder {{papeis}})."""
    blocos = []
    for p in sorted((SRC / "agents").glob("*.md")):
        if p.stem in FORA_DOS_PAPEIS: continue
        _, body = fm_split(p.read_text(encoding="utf-8"))
        h = re.search(r"^# Agente (.+?): (.+)$", body, re.M)
        sig = re.search(r"^Assinatura: (\S+) ", body, re.M)
        s = secoes(body)
        partes = [f"### {sig.group(1)} {h.group(1)}: {h.group(2)}"]
        partes += [f"**{t}**\n{s[t]}" for t in SECOES_PAPEL if t in s]
        blocos.append("\n\n".join(partes))
    return "\n\n".join(blocos)

def prova_antes_do_aval():
    metodo = (SRC / "skills" / "fabrica-metodo" / "SKILL.md").read_text(encoding="utf-8")
    return "## " + re.search(r"^## (Prova antes do aval\n.*?)\n## ", metodo, re.S | re.M).group(1).strip()

def expandir(text):
    if "{{papeis}}" in text:
        text = text.replace("{{papeis}}", papeis()).replace("{{prova-antes-do-aval}}", prova_antes_do_aval())
    return text

def agents():
    out = []
    for p in sorted((SRC / "agents").glob("*.md")):
        fm, body = fm_split(expandir(p.read_text(encoding="utf-8")))
        h = re.search(r"^# Agente (.+?): (.+)$", body, re.M)
        tools = [t.strip() for t in fm["tools"].split(",") if t.strip()]
        sig = re.search(r"^Assinatura: (\S+) ", body, re.M)
        out.append(dict(emoji=sig.group(1) if sig else "", slug=p.stem, fm=fm, body=body, nome=h.group(1), papel=h.group(2), tools=tools, raw=expandir(p.read_text(encoding="utf-8"))))
    return out

VARIANTS = {
    "plugin": {
        "agente": lambda n: f"`fabrica:{n}`",
        "skill:metodo": "`fabrica:metodo`",
        "templates": "${CLAUDE_PLUGIN_ROOT}/skills/metodo/templates",
        "args": "$ARGUMENTS",
        "como-chamar": "Chame o subagente do plugin pelo nome, por exemplo `fabrica:smith-qa-lead`.",
    },
    "universal": {
        "agente": lambda n: f"`{n}`",
        "skill:metodo": "`fabrica-metodo`",
        "templates": ".agents/skills/fabrica-metodo/templates",
        "args": "o que o usuário pediu ao acionar este ritual",
        "como-chamar": ("Se a sua ferramenta tem subagentes (Claude Code, Cursor, Codex, GitHub Copilot), chame o subagente pelo nome, "
                        "por exemplo `smith-qa-lead`. Se não tem (Devin, Antigravity e outras), leia `.agents/fabrica/agents/<nome>.md` "
                        "e assuma o papel só naquela etapa, com os mesmos limites e ferramentas. Ao terminar, salve o entregável e volte a conduzir."),
    },
}

def render(text, v):
    t = VARIANTS[v]
    text = re.sub(r"\{\{agente:([a-z0-9-]+)\}\}", lambda m: t["agente"](m.group(1)), text)
    for k in ("skill:metodo", "templates", "args", "como-chamar"):
        text = text.replace("{{" + k + "}}", t[k])
    assert "{{" not in text, "placeholder não resolvido"
    return text

def strip_image(body):
    return re.sub(r"^!\[[^\]]*\]\([^)]*\)\n", "", body, flags=re.M)

def yaml_str(s): return json.dumps(s, ensure_ascii=False)

COPILOT = {"Read": "read", "Grep": "search", "Glob": "search", "Edit": "edit", "Write": "edit", "Bash": "execute", "WebSearch": "web", "WebFetch": "web"}

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes): path.write_bytes(content)
    else: path.write_text(content, encoding="utf-8")

def build(dist):
    A = agents()
    avatars = sorted((ROOT / "docs" / "avatars").glob("*.svg"))
    skills = sorted(p for p in (SRC / "skills").iterdir() if p.is_dir())

    # ---------- Claude Code (plugin) ----------
    cc = dist / "claude-code"
    write(cc / ".claude-plugin" / "plugin.json", json.dumps({
        "name": "fabrica", "displayName": "Fábrica de Agentes", "version": VERSION,
        "description": "Um time de produto e engenharia em agentes: o Neo, agente único que faz o trabalho de ponta a ponta (modo padrão), o Ego, que avalia cada tarefa antes de ela chegar ao humano, e 16 especialistas com persona, limites e handoffs, mais rituais e templates. Não executa código: sem hooks, sem MCP, sem scripts.",
        "author": {"name": "Fábrica de Agentes contributors"}, "license": "MIT", "icon": ".claude-plugin/icon.png",
        "keywords": ["agents", "subagents", "engineering-team", "qa", "accessibility", "security", "pt-br"]}, ensure_ascii=False, indent=2) + "\n")
    write(cc / ".claude-plugin" / "icon.png", (SRC / "assets" / "icon.png").read_bytes())
    for a in A:
        write(cc / "agents" / f"{a['slug']}.md", a["raw"].replace("](../../docs/avatars/", "](../avatars/"))
    for s in avatars: write(cc / "avatars" / s.name, s.read_bytes())
    for sk in skills:
        short = sk.name.removeprefix("fabrica-")
        for f in sk.rglob("*"):
            if f.is_dir(): continue
            rel = f.relative_to(sk); txt = f.read_text(encoding="utf-8")
            if rel.name == "SKILL.md":
                txt = re.sub(r"^name: .*$", f"name: {short}", txt, count=1, flags=re.M)
            write(cc / "skills" / short / rel, render(txt, "plugin"))

    # ---------- Universal (AGENTS.md + Agent Skills + subagentes nativos) ----------
    u = dist / "universal"
    tabela = "\n".join(f"| {a['emoji']} **{a['nome']}** | {a['papel']} | `.agents/fabrica/agents/{a['slug']}.md` |" for a in A)
    agents_md = (SRC / "AGENTS.fabrica.md").read_text(encoding="utf-8").replace("{{tabela}}", tabela)
    write(u / "AGENTS.md", "<!-- fabrica-de-agentes:inicio -->\n" + agents_md.strip() + "\n<!-- fabrica-de-agentes:fim -->\n")
    for sk in skills:
        for f in sk.rglob("*"):
            if f.is_file(): write(u / ".agents" / "skills" / sk.name / f.relative_to(sk), render(f.read_text(encoding="utf-8"), "universal"))
    for a in A:
        # papel neutro, lido por qualquer ferramenta (e por quem não tem subagentes)
        write(u / ".agents" / "fabrica" / "agents" / f"{a['slug']}.md", a["raw"].replace("](../../docs/avatars/", "](../avatars/"))
        body = strip_image(a["body"]).strip() + "\n"
        tools = a["tools"]
        readonly = not ({"Edit", "Write"} & set(tools))
        # Cursor
        write(u / ".cursor" / "agents" / f"{a['slug']}.md",
              f"---\nname: {a['slug']}\ndescription: {yaml_str(a['fm']['description'])}\nreadonly: {'true' if readonly else 'false'}\n---\n\n{body}")
        # GitHub Copilot
        ctools = sorted(set(COPILOT[t] for t in tools if t in COPILOT))
        write(u / ".github" / "agents" / f"{a['slug']}.agent.md",
              f"---\nname: {a['slug']}\ndescription: {yaml_str(a['fm']['description'])}\ntools: {json.dumps(ctools)}\n---\n\n{body}")
        # Codex (TOML)
        aviso = f"Ferramentas permitidas neste papel: {', '.join(tools)}. Não use outras, mesmo que estejam disponíveis.\n\n"
        instr = aviso + body
        assert "'''" not in instr, f"{a['slug']}: corpo contém ''' e quebraria o TOML"
        write(u / ".codex" / "agents" / f"{a['slug']}.toml",
              f"name = {json.dumps(a['slug'])}\ndescription = {json.dumps(a['fm']['description'], ensure_ascii=False)}\ndeveloper_instructions = '''\n{instr}'''\n")
    for s in avatars: write(u / ".agents" / "fabrica" / "avatars" / s.name, s.read_bytes())

    # ---------- Extra opcional: personagem em cena no Claude Code (mod) ----------
    ce = dist / "claude-code-cena"
    write(ce / ".claude-plugin" / "plugin.json", json.dumps({
        "name": "fabrica-cena", "version": VERSION,
        "description": "Extra opcional da Fábrica de Agentes: mostra acima do prompt o retrato colorido e animado do agente que está trabalhando. Só desenha: sem rede, sem arquivos, sem comandos.",
        "author": {"name": "Fábrica de Agentes contributors"}, "license": "MIT", "icon": ".claude-plugin/icon.png", "types": "./types/index.d.ts"}, ensure_ascii=False, indent=2) + "\n")
    write(ce / ".claude-plugin" / "icon.png", (SRC / "assets" / "icon.png").read_bytes())
    write(ce / "hooks" / "hooks.json", json.dumps({"modules": ["./register.tsx"]}, indent=2) + "\n")
    write(ce / "hooks" / "register.tsx", (SRC / "cena" / "register.tsx").read_bytes())
    write(ce / "hooks" / "register.test.tsx", (SRC / "cena" / "register.test.tsx").read_bytes())
    write(ce / "hooks" / "elenco.ts", cena(A))
    write(ce / "types" / "index.d.ts", (SRC / "cena" / "types" / "index.d.ts").read_bytes())

def clarear(hexcor, k=0.35):
    r, g_, b = (int(hexcor[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{round(c + (255 - c) * k):02x}" for c in (r, g_, b))

def cena(A):
    """Dados do extra fabrica-cena: retrato, cor e assinatura de cada agente, tirados de src/."""
    itens = []
    for i, a in enumerate(A):
        cena_ = a["body"][a["body"].index("## Em cena"):a["body"].index("## Persona")]
        linhas = re.search(r"```text\n(.*?)\n```", cena_, re.S).group(1).split("\n")[:-1]
        retrato = [l[:14].rstrip() for l in linhas]
        piscando = list(retrato); piscando[1] = re.sub(r"[o@^#=]", "-", piscando[1].replace("<=>", "<->"))
        svg = (ROOT / "docs" / "avatars" / f"{a['slug']}.svg").read_text(encoding="utf-8")
        cor = clarear(re.search(r'stop-color="(#[0-9a-fA-F]{6})"', svg).group(1))
        filme = re.search(r"^Agente .+? \((.+?)\)\.", a["fm"]["description"]).group(1)
        itens.append(f"  {json.dumps(a['slug'])}: " + json.dumps(dict(nome=a["nome"], papel=a["papel"], filme=filme, emoji=a["emoji"], cor=cor, fase=i * 2, retrato=retrato, piscando=piscando), ensure_ascii=False))
    return ("// Gerado por scripts/gerar.py a partir de src/agents. Não edite à mão.\n"
            "export type Personagem = { nome: string; papel: string; filme: string; emoji: string; cor: string; fase: number; retrato: string[]; piscando: string[] }\n\n"
            "export const ELENCO: Record<string, Personagem> = {\n" + ",\n".join(itens) + ",\n}\n")

def tree(d):
    return {str(p.relative_to(d)): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()}

if __name__ == "__main__":
    if "--check" in sys.argv:
        with tempfile.TemporaryDirectory() as t:
            build(pathlib.Path(t))
            novo, atual = tree(pathlib.Path(t)), tree(ROOT / "dist")
        dif = sorted(set(novo) ^ set(atual) | {k for k in novo if k in atual and novo[k] != atual[k]})
        if dif:
            print("dist/ desatualizado. Rode: python3 scripts/gerar.py\n" + "\n".join("  " + d for d in dif)); sys.exit(1)
        print(f"OK: dist/ em dia ({len(novo)} arquivos)."); sys.exit(0)
    shutil.rmtree(ROOT / "dist", ignore_errors=True)
    build(ROOT / "dist")
    print("dist/ gerado:", len(tree(ROOT / "dist")), "arquivos")
