"""Confere snippets e links da adoção. Não interpreta o CLI."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECURITY = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
GUIDE = (ROOT / "docs/adocao.md").read_text(encoding="utf-8")
DOCS = [
    ROOT / "README.md",
    ROOT / "SECURITY.md",
    ROOT / "REVIEW.md",
    ROOT / "docs/adocao.md",
    ROOT / "docs/identidade-por-pessoa.md",
    ROOT / "docs/rituais.md",
    ROOT / "docs/faq.md",
]


def fenced(text, marker, language):
    match = re.search(rf"<!-- {marker} -->\s*```{language}\n(.*?)\n```", text, re.S)
    if not match:
        raise AssertionError(f"Exemplo ausente: {marker}")
    return match.group(1)


def json_examples(text):
    return [json.loads(block) for block in re.findall(r"```json\n(.*?)\n```", text, re.S)]


class AdocaoSegura(unittest.TestCase):
    def test_json_dos_docs_e_valido(self):
        for path in (ROOT / "SECURITY.md", ROOT / "docs/adocao.md", ROOT / "README.md"):
            text = path.read_text(encoding="utf-8")
            for i, block in enumerate(re.findall(r"```json\n(.*?)\n```", text, re.S), 1):
                with self.subTest(path=path.name, n=i):
                    json.loads(block)

    def test_config_compartilhada_sem_ask_nem_auto_desligado(self):
        shared = json.loads(fenced(SECURITY, "politica-claude-compartilhada", "json"))
        self.assertNotIn("ask", shared.get("permissions", {}))
        self.assertNotIn("disableAutoMode", shared)
        self.assertNotIn("disableAutoMode", shared.get("permissions", {}))
        auto = shared["autoMode"]
        for key in ("environment", "allow", "soft_deny", "hard_deny"):
            self.assertIn("$defaults", auto[key], key)
        self.assertIn("Bash(git push:*)", shared["permissions"]["deny"])

    def test_ask_pessoal_fica_no_snippet_local(self):
        local = json.loads(fenced(SECURITY, "politica-claude-local", "json"))
        self.assertEqual(local["permissions"]["ask"], ["Bash(git push:*)"])
        self.assertNotIn("deny", local.get("permissions", {}))

    def test_mcp_headless_nega_escrita_e_nao_pede_humano(self):
        headless = json.loads(fenced(GUIDE, "politica-claude-mcp-headless", "json"))["permissions"]
        self.assertNotIn("ask", headless)
        self.assertNotIn("disableAutoMode", headless)
        for name in (
            "mcp__github__create_pull_request",
            "mcp__github__update_pull_request",
            "mcp__github__projects_write",
            "mcp__github__merge_pull_request",
            "mcp__github__pull_request_review_write",
        ):
            self.assertIn(name, headless["deny"])

    def test_origem_oficial_e_pin_por_sha(self):
        for path in (ROOT / "SECURITY.md", ROOT / "docs/adocao.md", ROOT / "README.md"):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                self.assertIn("andrelemos2/estudio-de-software", text)
                self.assertRegex(text, r"SHA")

    def test_links_relativos_dos_docs_existem(self):
        for path in DOCS:
            text = path.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if link.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target = link.split("#", 1)[0]
                if not target:
                    continue
                resolved = (path.parent / target).resolve()
                with self.subTest(path=str(path.relative_to(ROOT)), link=link):
                    self.assertTrue(resolved.exists(), f"link quebrado {link}")

    def test_rituais_incluem_avaliar(self):
        rituais = (ROOT / "docs/rituais.md").read_text(encoding="utf-8")
        self.assertIn("/estudio:avaliar", rituais)
        self.assertIn("Métricas do estúdio", rituais)
        self.assertNotIn("Métricas da fábrica", rituais)


if __name__ == "__main__":
    unittest.main()
