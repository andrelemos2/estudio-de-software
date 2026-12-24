"""Regressão offline do contrato dos exemplos. NÃO é o matcher dos CLIs."""
import fnmatch
import json
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = (ROOT / "docs/adocao.md").read_text(encoding="utf-8")
PREFIX = "mcp__github__"
READ = {"pull_request_read", "list_pull_requests", "search_pull_requests"}
WRITE = {"create_pull_request", "update_pull_request", "projects_write"}
BLOCK = {"merge_pull_request", "pull_request_review_write"}


def example(marker, language):
    match = re.search(
        rf"<!-- {marker} -->\s*```{language}\n(.*?)\n```", GUIDE, re.S
    )
    if not match:
        raise AssertionError(f"Exemplo ausente: {marker}")
    return match[1]


# Apenas o subconjunto documentado neste guia; sem modelar hooks,
# outros servidores, settings herdados ou modos de execução do CLI.
def claude_contract(policy, name, args, *, parameter_rules=True, human=True):
    def matches(rule):
        tool, sep, param = rule.partition("(")
        if not fnmatch.fnmatchcase(PREFIX + name, tool):
            return False
        if not sep:
            return True
        if not parameter_rules:
            return False
        key, value = param.removesuffix(")").split(":", 1)
        if key not in args:
            return False
        literal = args[key]
        if isinstance(literal, bool):
            literal = str(literal).lower()
        if not isinstance(literal, str):
            return False
        return fnmatch.fnmatchcase(literal, value)

    for action in ("deny", "ask", "allow"):
        if any(matches(rule) for rule in policy.get(action, [])):
            return "deny" if action == "ask" and not human else action
    # Política conservadora no laboratório para nomes não permitidos.
    return "deny" if not human else "ask"


def codex_contract(policy, name, *, human=True):
    if name in policy["disabled_tools"] or name not in policy["enabled_tools"]:
        return "deny"
    mode = policy.get("tools", {}).get(name, {}).get(
        "approval_mode", policy["default_tools_approval_mode"]
    )
    if mode == "approve":
        return "allow"
    if mode == "prompt":
        return "ask" if human else "deny"
    raise AssertionError(f"Modo não auditado: {mode}")


class Permissions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.claude = json.loads(example("politica-claude-mcp", "json"))["permissions"]
        cls.codex_full = tomllib.loads(example("politica-codex-mcp", "toml"))
        cls.codex = cls.codex_full["mcp_servers"]["github"]

    def test_claude_regras_exatas_sem_allow_escrita(self):
        for action, names in (("allow", READ), ("ask", WRITE), ("deny", BLOCK)):
            self.assertEqual(set(self.claude[action]), {PREFIX + n for n in names})
        self.assertEqual(self.claude["defaultMode"], "default")
        self.assertEqual(self.claude["disableBypassPermissionsMode"], "disable")
        self.assertNotIn("disableAutoMode", self.claude)
        headless = json.loads(example("politica-claude-mcp-headless", "json"))["permissions"]
        self.assertNotIn("ask", headless)
        self.assertEqual(set(headless["allow"]), {PREFIX + n for n in READ})
        self.assertEqual(set(headless["deny"]), {PREFIX + n for n in WRITE | BLOCK})

    def test_codex_catalogo_minimo_e_revisor_humano(self):
        self.assertEqual(self.codex_full["approval_policy"], "on-request")
        self.assertEqual(self.codex_full["approvals_reviewer"], "user")
        self.assertEqual(set(self.codex["enabled_tools"]), READ | WRITE)
        self.assertEqual(set(self.codex["disabled_tools"]), BLOCK)
        self.assertEqual(self.codex["default_tools_approval_mode"], "prompt")
        self.assertEqual(self.codex["tools"], {n: {"approval_mode": "approve"} for n in READ})

    def test_reproducao_regra_antiga(self):
        old = {
            "allow": [PREFIX + "create_pull_request"],
            "ask": [PREFIX + "create_pull_request(repo:sua-org/*)",
                    PREFIX + "create_pull_request(draft:false)"],
        }
        args = {"owner": "sua-org", "repo": "produto"}
        self.assertEqual(claude_contract(old, "create_pull_request", args), "allow")
        self.assertEqual(claude_contract(old, "create_pull_request", args | {"draft": False}), "ask")
        self.assertEqual(claude_contract(old, "create_pull_request", args | {"draft": True}), "allow")
        self.assertEqual(claude_contract(old, "create_pull_request", args | {"draft": False},
                                         parameter_rules=False), "allow")

    def test_criacao_com_ou_sem_draft_em_qualquer_destino(self):
        for owner in ("sua-org", "SUA-ORG", "externa", ""):
            for f in ({}, {"draft": False}, {"draft": True}, {"draft": None},
                      {"draft": "false"}, {"draft": 0}):
                args = {"owner": owner, "repo": "produto"} | f
                for parameter_rules in (True, False):
                    with self.subTest(args=args, parameter_rules=parameter_rules):
                        self.assertEqual(claude_contract(self.claude, "create_pull_request", args,
                                                         parameter_rules=parameter_rules), "ask")
                        self.assertEqual(claude_contract(self.claude, "create_pull_request", args,
                                                         parameter_rules=parameter_rules, human=False), "deny")
                        self.assertEqual(codex_contract(self.codex, "create_pull_request"), "ask")
                        self.assertEqual(codex_contract(self.codex, "create_pull_request", human=False), "deny")

    def test_promocao_e_board_por_id_sem_repo(self):
        for tool, args in (("update_pull_request", {"draft": False}),
                           ("projects_write", {"method": "update_project_item", "item_id": "fake"})):
            with self.subTest(tool=tool):
                self.assertEqual(claude_contract(self.claude, tool, args), "ask")
                self.assertEqual(claude_contract(self.claude, tool, args, human=False), "deny")
                self.assertEqual(codex_contract(self.codex, tool), "ask")
                self.assertEqual(codex_contract(self.codex, tool, human=False), "deny")

    def test_leitura(self):
        for name in READ:
            with self.subTest(name=name):
                self.assertEqual(claude_contract(self.claude, name, {}), "allow")
                self.assertEqual(codex_contract(self.codex, name), "allow")

    def test_merge_review_e_precedencia(self):
        for name in BLOCK:
            with self.subTest(name=name):
                # Simula conflito com regra herdada; deny prevalece.
                conflict = self.claude | {
                    "allow": self.claude["allow"] + [PREFIX + name],
                    "ask": self.claude["ask"] + [PREFIX + name]}
                self.assertEqual(claude_contract(conflict, name, {}), "deny")
                cconflict = self.codex | {"enabled_tools": self.codex["enabled_tools"] + [name]}
                self.assertEqual(codex_contract(cconflict, name), "deny")

    def test_ask_prevalece_sobre_allow_de_criacao(self):
        conflict = self.claude | {"allow": self.claude["allow"] + [PREFIX + "create_pull_request"]}
        self.assertEqual(claude_contract(conflict, "create_pull_request", {}), "ask")

    def test_mock_stdio_registra_apenas_chamadas_recebidas(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "chamadas.jsonl"
            requests = [
                {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
                {"method": "notifications/initialized"},
                {"id": 2, "method": "tools/list"},
                {"id": 3, "method": "tools/call", "params": {
                    "name": "create_pull_request", "arguments": {"owner": "sua-org", "repo": "produto"}}},
                {"id": 4, "method": "tools/call", "params": {"name": "nao_existe"}},
            ]
            data = "".join(json.dumps({"jsonrpc": "2.0"} | r) + "\n" for r in requests)
            run = subprocess.run([sys.executable, str(ROOT / "scripts/mcp_permissoes_mock.py"), str(log)],
                                 input=data, text=True, capture_output=True, check=True, timeout=5)
            responses = [json.loads(line) for line in run.stdout.splitlines()]
            self.assertEqual([r["id"] for r in responses], [1, 2, 3, 4])
            catalog = {t["name"] for t in responses[1]["result"]["tools"]}
            self.assertEqual(catalog, READ | WRITE | BLOCK | {"unknown_write"})
            self.assertIn("error", responses[3])
            self.assertEqual([json.loads(line) for line in log.read_text().splitlines()], [
                {"tool": "create_pull_request", "arguments": {"owner": "sua-org", "repo": "produto"}}])

    def test_ferramentas_nao_auditadas_nao_sao_pre_aprovadas(self):
        for name in ("create_draft_pull_request", "update_project_item", "publish_release",
                     "set_pull_request_ready_for_review"):
            with self.subTest(name=name):
                self.assertEqual(claude_contract(self.claude, name, {}), "ask")
                self.assertEqual(claude_contract(self.claude, name, {}, human=False), "deny")
                self.assertEqual(codex_contract(self.codex, name), "deny")


if __name__ == "__main__":
    unittest.main()
