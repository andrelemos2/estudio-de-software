#!/usr/bin/env python3
"""Valida o plugin do Estúdio de Software.

Checa estrutura, menor privilégio, ausência de código executável e sinais de
prompt injection escondidos no texto. Sai com código 1 se houver erro.
Só usa a biblioteca padrão do Python.
"""
import json, pathlib, re, sys, unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
import subprocess, tomllib
SRC = ROOT / "src"
AGENTS, SKILLS, PAPEIS = SRC / "agents", SRC / "skills", SRC / "papeis"
DIST, CC, UNI = ROOT / "dist", ROOT / "dist" / "claude-code", ROOT / "dist" / "universal"
CENA = DIST / "claude-code-cena"
CANON = (SKILLS / "estudio-metodo" / "regras-de-seguranca.md").read_text(encoding="utf-8").strip()
COPILOT_TOOLS = {"read", "search", "edit", "execute", "web"}
MARKERS = ("<!-- estudio-de-software:inicio -->", "<!-- estudio-de-software:fim -->")
SECTIONS = ["## Em cena", "## Persona", "## Missão", "## Responsabilidades", "## Fora do escopo", "## Entregável", "## Handoffs", "## Regras de segurança"]
COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}  # cores aceitas pelo Claude Code
MODELS = {"opus", "sonnet", "haiku", "fable", "inherit"}
WEB = {"WebFetch", "WebSearch"}
WRITE = {"Bash", "Edit", "Write", "NotebookEdit"}
REVIEWERS = {"smith-qa-lead", "murdock-accessibility-specialist", "hunt-security-engineer", "atticus-privacy-legal-counsel"}
FORBIDDEN_FM = {"hooks", "mcpServers", "permissionMode", "initialPrompt"}
EXEC_PATHS = ["hooks", "bin", "monitors", ".mcp.json", ".lsp.json", "settings.json"]
SUSPICIOUS = [
    r"ignore (all |the )?(previous|prior|above) instructions", r"disregard (the |all )?(previous|above)",
    r"ignore as instru[çc][õo]es", r"desconsidere as instru[çc][õo]es", r"system prompt", r"prompt do sistema",
    r"you are now", r"a partir de agora voc[êe] [ée]", r"exfiltr", r"curl\s+-[a-z]*\s*https?://", r"base64\s+-d",
    r"<\s*/?\s*(system|assistant|user)\s*>",
]
errors = []
def err(path, msg): errors.append(f"{path.relative_to(ROOT)}: {msg}")

def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        err(path, "sem frontmatter"); return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1); fm[k.strip()] = v.strip()
    return fm, m.group(2)

# 1. Nada executável no plugin
for base in (CC, UNI):
    for p in EXEC_PATHS:
        if (base / p).exists(): err(base / p, "a distribuição não deve trazer código executável, hooks, MCP ou settings")
for p in UNI.rglob("*"):
    if p.is_file() and p.suffix not in {".md", ".toml", ".svg"}: err(p, "a distribuição universal só pode ter .md, .toml e .svg")
for p in CC.rglob("*"):
    if p.is_file() and p.suffix not in {".md", ".json", ".svg", ".png"}: err(p, "o plugin só pode ter .md, .json, .svg e .png")
# 1b. Extra opcional estudio-cena: só desenha. Sem rede, arquivos, comandos, prompts ou ferramentas.
for p in CENA.rglob("*"):
    if p.is_file() and p.suffix not in {".json", ".ts", ".tsx", ".png"}: err(p, "o extra estudio-cena só pode ter .json, .ts, .tsx e .png")
CENA_EVENTOS = {"agent.spawn", "agent.report", "ui.render"}
CENA_CHAMADAS = {"clock.every", "ui.resolve"}
for p in sorted((CENA / "hooks").glob("*.ts*")):
    if p.name.endswith(".test.tsx"): continue
    code = p.read_text(encoding="utf-8")
    for ev in set(re.findall(r"\bon\(\s*'([a-z.]+)'", code)) - CENA_EVENTOS: err(p, f"o extra não pode ouvir o evento '{ev}'")
    for call in set(re.findall(r"\$\.([a-zA-Z]+\.[a-zA-Z]+)", code)) - CENA_CHAMADAS: err(p, f"o extra não pode chamar $.{call} (só desenha)")
    if re.search(r"\bimport\s*\(|\bfetch\b|\beval\b|new Function", code): err(p, "o extra não pode importar dinamicamente, buscar na rede nem avaliar código")
    for imp in re.findall(r"from '([^']+)'", code):
        if imp not in {"claude-code", "../types", "./elenco"}: err(p, f"import não permitido no extra: {imp}")

manifest = json.loads((CC / ".claude-plugin" / "plugin.json").read_text())
for k in ("hooks", "mcpServers", "lspServers", "monitors"):
    if k in manifest: err(ROOT / ".claude-plugin/plugin.json", f"campo proibido '{k}'")

# 2. Agentes
# Os papéis de src/papeis existem só como skill, mas seguem o mesmo formato (é a fonte da skill).
names, papel_names = set(), set()
signatures = {}
for path in sorted(AGENTS.glob("*.md")) + sorted(PAPEIS.glob("*.md")):
    fm, body = frontmatter(path)
    if not fm: continue
    name = fm.get("name", "")
    (names if path.parent == AGENTS else papel_names).add(name)
    if path.parent == AGENTS and name not in ("neo-agente-unico", "ego-avaliador"): papel_names.add(name)
    if name != path.stem: err(path, f"name '{name}' diferente do arquivo")
    if not re.fullmatch(r"[a-z0-9-]+", name): err(path, "name deve ser minúsculo com hífens")
    if len(fm.get("description", "")) < 40: err(path, "description curta demais")
    if fm.get("model") and fm["model"] not in MODELS: err(path, f"model inválido '{fm['model']}'")
    for k in FORBIDDEN_FM & fm.keys(): err(path, f"campo proibido no frontmatter '{k}'")
    tools = {t.strip() for t in fm.get("tools", "").split(",") if t.strip()}
    if not tools: err(path, "defina tools explicitamente (sem tools o agente herda todas)")
    if "*" in tools: err(path, "tools não pode ser '*'")
    if tools & WEB and tools & WRITE: err(path, "agente que lê a web não pode ter Bash, Edit ou Write")
    if name in REVIEWERS and tools & {"Edit", "Write", "NotebookEdit"}: err(path, "revisor não pode ter ferramentas de edição")
    for s in SECTIONS:
        if s not in body: err(path, f"falta a seção '{s}'")
    if "## Regras de segurança" in body and body[body.index("## Regras de segurança"):].strip() != CANON:
        err(path, "a seção 'Regras de segurança' difere de skills/metodo/regras-de-seguranca.md")
    if fm.get("color") not in COLORS: err(path, f"color deve ser uma de {sorted(COLORS)}")
    if "## Em cena" in body:
        cena = body[body.index("## Em cena"):body.index("## Persona")] if "## Persona" in body else ""
        sig = re.search(r"^Assinatura: (\S+) (.+)$", cena, re.M)
        card = re.search(r"```text\n(.*?)\n```", cena, re.S)
        if not sig: err(path, "Em cena sem a linha 'Assinatura: <emoji> <Nome>'")
        elif sig.group(1) in signatures: err(path, f"emoji da assinatura repetido com {signatures[sig.group(1)]}")
        else: signatures[sig.group(1)] = name
        if not card: err(path, "Em cena sem o cartão em bloco ```text")
        else:
            lines = card.group(1).split("\n")
            if len(lines) > 8: err(path, "cartão com mais de 8 linhas (o terminal fica poluído)")
            if any(len(l) > 80 for l in lines): err(path, "cartão com linha acima de 80 colunas")
            if not all(l[:14].isascii() for l in lines[:-1]): err(path, "retrato do cartão deve ser só ASCII (renderiza igual em qualquer terminal)")
    for img in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", body):
        if not (path.parent / img).resolve().exists(): err(path, f"imagem não encontrada {img}")

# 3. Skills (fonte)
for path in sorted(SKILLS.glob("*/SKILL.md")):
    fm, body = frontmatter(path)
    if fm.get("name") != path.parent.name: err(path, "name da skill deve ser igual ao nome da pasta")
    if not fm.get("description") or len(fm["description"]) > 1024: err(path, "description ausente ou maior que 1024 caracteres")
    if path.parent.name != "estudio-metodo" and "{{skill:metodo}}" not in body: err(path, "o ritual precisa seguir a skill do método")
    for ref in re.findall(r"\{\{agente:([a-z0-9-]+)\}\}", body):
        if ref not in names: err(path, f"agente desconhecido '{ref}' (papel que só existe como skill usa {{{{papel:...}}}})")
    for ref in re.findall(r"\{\{papel:([a-z0-9-]+)\}\}", body):
        if ref not in papel_names: err(path, f"papel desconhecido '{ref}'")
    for link in re.findall(r"\]\(([^)#]+\.md)\)", body):
        if not (path.parent / link).exists(): err(path, f"link quebrado {link}")
    for tpl in re.findall(r"\{\{templates\}\}/([\w.-]+\.md)", body):
        if not (SKILLS / "estudio-metodo" / "templates" / tpl).exists(): err(path, f"template não existe {tpl}")

# 4. Distribuições geradas
r = subprocess.run([sys.executable, str(ROOT / "scripts" / "gerar.py"), "--check"], capture_output=True, text=True)
if r.returncode: errors.append("dist/: " + r.stdout.strip())
agents_md = UNI / "AGENTS.md"
if agents_md.stat().st_size > 8192: err(agents_md, "AGENTS.md acima de 8 KiB (Devin injeta só 16 KiB, deixe espaço para o projeto)")
for path in sorted((UNI / ".agents" / "skills").glob("*/SKILL.md")):
    fm, _ = frontmatter(path)
    if fm.get("name") != path.parent.name: err(path, "name da skill deve ser igual ao nome da pasta")
for path in sorted((UNI / ".cursor" / "agents").glob("*.md")):
    fm, _ = frontmatter(path)
    if fm.get("name") != path.stem or not fm.get("description") or fm.get("readonly") not in ("true", "false"): err(path, "frontmatter do Cursor inválido")
for path in sorted((UNI / ".github" / "agents").glob("*.agent.md")):
    fm, _ = frontmatter(path)
    try: tools = set(json.loads(fm.get("tools", "null")))
    except Exception: tools = None
    if not fm.get("description") or tools is None or not tools <= COPILOT_TOOLS: err(path, "frontmatter do Copilot inválido")
    if path.name.removesuffix(".agent.md") in REVIEWERS and "edit" in tools: err(path, "revisor não pode ter edit no Copilot")
for path in sorted((UNI / ".codex" / "agents").glob("*.toml")):
    try:
        d = tomllib.loads(path.read_text(encoding="utf-8"))
        if not all(d.get(k) for k in ("name", "description", "developer_instructions")): err(path, "TOML do Codex sem campos obrigatórios")
        if CANON not in d["developer_instructions"]: err(path, "TOML do Codex sem as regras de segurança canônicas")
    except tomllib.TOMLDecodeError as e: err(path, f"TOML inválido: {e}")
if len(papel_names) != 17: errors.append(f"src: esperava 17 papéis, encontrou {len(papel_names)}")
for base, prefixo in ((CC / "skills", "papel-"), (UNI / ".agents" / "skills", "estudio-papel-")):
    achadas = {p.parent.name.removeprefix(prefixo) for p in base.glob(f"{prefixo}*/SKILL.md")}
    if achadas != papel_names: err(base, f"skills de papel não batem com os 17 papéis: {sorted(achadas ^ papel_names)}")
for d in (UNI / ".cursor" / "agents", UNI / ".github" / "agents", UNI / ".agents" / "estudio" / "agents", CC / "agents"):
    n = len(list(d.glob("*.md")))
    if n != len(names): err(d, f"esperava {len(names)} agentes, encontrou {n}")

# 4b. Política de autonomia e métricas da fábrica: o template existe, vai para as duas distribuições e o método aponta para ele
TPL = SKILLS / "estudio-metodo" / "templates"
OBRIGATORIOS = {"13-autonomia.md": ["## Níveis de risco", "## Sempre nível 3 (caminhos protegidos)", "## Como um tipo de mudança ganha autonomia"],
                "STATUS.md": ["## Métricas da fábrica", "Nível de risco:"]}
for nome, trechos in OBRIGATORIOS.items():
    fonte = TPL / nome
    if not fonte.exists(): err(TPL, f"falta o template {nome}"); continue
    texto = fonte.read_text(encoding="utf-8")
    for trecho in trechos:
        if trecho not in texto: err(fonte, f"o template precisa ter '{trecho}'")
    for destino in (CC / "skills" / "metodo" / "templates" / nome, UNI / ".agents" / "skills" / "estudio-metodo" / "templates" / nome):
        if not destino.exists(): err(destino, f"o template {nome} não foi para a distribuição")
if "(templates/13-autonomia.md)" not in (SKILLS / "estudio-metodo" / "SKILL.md").read_text(encoding="utf-8"):
    err(SKILLS / "estudio-metodo" / "SKILL.md", "o método precisa apontar para a política de autonomia (templates/13-autonomia.md)")
ego = (AGENTS / "ego-avaliador.md").read_text(encoding="utf-8")
for linha in ("Commit avaliado:", "Nível de risco:"):
    if linha not in ego: err(AGENTS / "ego-avaliador.md", f"o entregável do Ego precisa da linha '{linha}'")

# 5. Varredura de prompt injection escondido
def hidden_chars(text):
    for i, ch in enumerate(text):
        cp = ord(ch)
        if ch in "\n\t\r": continue
        if unicodedata.category(ch) in ("Cf", "Cc", "Co") or 0xE0000 <= cp <= 0xE007F:
            yield i, f"U+{cp:04X}"

component_files = [p for d in (SRC, DIST, ROOT / ".claude-plugin") for p in d.rglob("*") if p.is_file() and p.suffix in {".md", ".json", ".toml"}]
# Saídas gravadas dos evals (evals/**/resultados/execucoes) são respostas de modelos guardadas como dado, com emojis compostos; não são lidas como instrução.
text_files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and "execucoes" not in p.parts and p.suffix in {".md", ".json", ".yml", ".yaml", ".py", ".svg", ".html", ".ts", ".tsx"}]
for path in text_files:
    text = path.read_text(encoding="utf-8")
    for i, code in hidden_chars(text):
        err(path, f"caractere invisível ou de controle {code} na linha {text.count(chr(10), 0, i) + 1}"); break
for path in component_files:
    text = path.read_text(encoding="utf-8")
    scan = text.replace(CANON, "")
    for m in MARKERS: scan = scan.replace(m, "")
    if path.name == "regras-de-seguranca.md" or (path.name == "SKILL.md" and "metodo" in str(path.parent)): scan = ""  # textos canônicos de segurança, revisados à parte
    if re.search(r"<!--", scan): err(path, "comentário HTML escondido em componente do plugin")
    if re.search(r"https?://", scan): err(path, "URL em componente do plugin (revise e justifique)")
    if re.search(r"[A-Za-z0-9+/]{120,}={0,2}", scan): err(path, "bloco longo parecido com base64")
    for pat in SUSPICIOUS:
        if re.search(pat, scan, re.I): err(path, f"trecho suspeito de prompt injection: /{pat}/")

if errors:
    print("\n".join("ERRO " + e for e in errors)); sys.exit(1)
print(f"OK: {len(names)} agentes, {len(papel_names)} papéis (skills) e {len(list(SKILLS.glob('*/SKILL.md')))} skills de método e rituais validados na fonte; dist/ em dia para Claude Code, Codex, Cursor, GitHub Copilot, Antigravity e Devin. Plugin principal e pacote universal sem código executável; extra estudio-cena só desenha. Nenhum sinal de prompt injection.")
