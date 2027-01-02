#!/usr/bin/env python3
"""Testes unitários do Evidence Gate determinístico e retomada idempotente."""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import evidencia_gate  # noqa: E402

SCHEMA = json.loads((ROOT / "scripts" / "evidencia.schema.json").read_text(encoding="utf-8"))
HEAD_SHA = "ea45a0b9c8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3"


def fontes_caso_feliz() -> dict[str, Any]:
    return {
        "github": {
            "pr": 37,
            "head_sha": HEAD_SHA,
            "reviews": [
                {
                    "autor": "andrelemos2",
                    "tipo_autor": "User",
                    "estado": "APPROVED",
                }
            ],
            "merge": {
                "feito": False,
                "por": None,
                "tipo_autor": None,
            },
        },
        "ci": {
            "run_id": 987654321,
            "head_sha": HEAD_SHA,
            "checks": [
                {"nome": "validate", "conclusao": "success", "obrigatorio": True},
                {"nome": "evidencia-unit", "conclusao": "success", "obrigatorio": True},
                {"nome": "lint-opcional", "conclusao": "failure", "obrigatorio": False},
            ],
        },
        "ego": {
            "veredito": "APROVADA",
            "commit_avaliado": HEAD_SHA,
        },
        "execucao": {
            "exit_code": 0,
            "artefatos_esperados": [
                {"nome": "scripts/evidencia_gate.py", "sha": "1111aaaa"},
                {"nome": "scripts/test_evidencia_gate.py", "sha": "2222bbbb"},
            ],
            "artefatos_produzidos": [
                {"nome": "scripts/evidencia_gate.py", "sha": "1111aaaa"},
                {"nome": "scripts/test_evidencia_gate.py", "sha": "2222bbbb"},
            ],
        },
        "diff_resumo": "+620 -0 em 6 arquivos",
        "custo_fixo_mensal_usd": 0,
        "precheck": [
            "Escopo: contrato determinístico de evidências por missão (#36).",
            "Risco: nível 3 por adicionar workflow em .github/workflows/evidencia.yml.",
            "Operação: stdlib Python 3.9+, somente leitura no GitHub, custo fixo US$ 0/mês.",
        ],
    }


def validar_contra_schema(instancia: Any, schema: dict[str, Any], caminho: str = "$") -> None:
    """Validador leve (stdlib) do subconjunto Draft 2020-12 usado em evidencia.schema.json."""
    tipos = schema.get("type")
    if tipos is not None:
        lista_tipos = tipos if isinstance(tipos, list) else [tipos]
        ok = False
        for t in lista_tipos:
            if t == "object" and isinstance(instancia, dict):
                ok = True
            elif t == "array" and isinstance(instancia, list):
                ok = True
            elif t == "string" and isinstance(instancia, str):
                ok = True
            elif t == "boolean" and isinstance(instancia, bool):
                ok = True
            elif t == "integer" and isinstance(instancia, int) and not isinstance(instancia, bool):
                ok = True
            elif (
                t == "number"
                and isinstance(instancia, (int, float))
                and not isinstance(instancia, bool)
            ):
                ok = True
            elif t == "null" and instancia is None:
                ok = True
        if not ok:
            raise AssertionError(
                f"{caminho}: esperava tipo {lista_tipos}, recebeu {type(instancia).__name__}"
            )

    if "const" in schema and instancia != schema["const"]:
        raise AssertionError(
            f"{caminho}: esperava const {schema['const']!r}, recebeu {instancia!r}"
        )
    if "enum" in schema and instancia not in schema["enum"]:
        raise AssertionError(f"{caminho}: {instancia!r} fora de enum {schema['enum']}")
    if isinstance(instancia, str):
        if "minLength" in schema and len(instancia) < schema["minLength"]:
            raise AssertionError(f"{caminho}: string menor que minLength")
        if "pattern" in schema and not re.fullmatch(schema["pattern"], instancia):
            raise AssertionError(f"{caminho}: {instancia!r} não casa com {schema['pattern']}")
    if isinstance(instancia, (int, float)) and not isinstance(instancia, bool):
        if "minimum" in schema and instancia < schema["minimum"]:
            raise AssertionError(f"{caminho}: {instancia} < {schema['minimum']}")
    if isinstance(instancia, dict):
        for req in schema.get("required", []):
            if req not in instancia:
                raise AssertionError(f"{caminho}: campo obrigatório ausente '{req}'")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extras = set(instancia.keys()) - set(props.keys())
            if extras:
                raise AssertionError(
                    f"{caminho}: campos extras não permitidos {sorted(extras)}"
                )
        for k, v in instancia.items():
            if k in props:
                validar_contra_schema(v, props[k], f"{caminho}.{k}")
    if isinstance(instancia, list) and "items" in schema:
        for idx, elem in enumerate(instancia):
            validar_contra_schema(elem, schema["items"], f"{caminho}[{idx}]")


def _criar_fake_gh(
    tmp_path: Path,
    *,
    issue_body: str = "## Artefatos esperados\n- `scripts/evidencia_gate.py`\n",
    issue_author_association: str = "OWNER",
    issue_comments: list[dict[str, Any]] | None = None,
    pr_files: list[dict[str, Any]] | None = None,
    reviews: list[dict[str, Any]] | None = None,
    pr_comments: list[dict[str, Any]] | None = None,
    pr_body: str | None = None,
    issue_eh_pr: bool = False,
    ci_runs: list[dict[str, Any]] | None = None,
    check_runs: list[dict[str, Any]] | None = None,
) -> tuple[Path, Path]:
    chamadas_log = tmp_path / "gh_calls.jsonl"
    dados_mock = tmp_path / "gh_mock_data.json"
    payload = {
        "head_sha": HEAD_SHA,
        "issue_body": issue_body,
        "issue_author_association": issue_author_association,
        "issue_comments": issue_comments if issue_comments is not None else [],
        "pr_files": pr_files
        if pr_files is not None
        else [
            {
                "filename": "scripts/evidencia_gate.py",
                "sha": "abcd1234",
                "status": "added",
            }
        ],
        "reviews": reviews
        if reviews is not None
        else [
            {
                "user": {"login": "andrelemos2", "type": "User"},
                "state": "APPROVED",
                "author_association": "OWNER",
            }
        ],
        "pr_comments": pr_comments if pr_comments is not None else [],
        "pr_body": pr_body,
        "issue_eh_pr": issue_eh_pr,
        "ci_runs": ci_runs
        if ci_runs is not None
        else [
            {
                "id": 555,
                "head_sha": HEAD_SHA,
                "status": "completed",
                "conclusion": "success",
            }
        ],
        "check_runs": check_runs
        if check_runs is not None
        else [
            {
                "id": 1,
                "name": "validate",
                "status": "completed",
                "conclusion": "success",
            }
        ],
    }
    dados_mock.write_text(json.dumps(payload), encoding="utf-8")

    fake_gh = tmp_path / "gh"
    fake_gh.write_text(
        "#!/usr/bin/env python3\n"
        "import json, os, pathlib, sys\n"
        "args = sys.argv[1:]\n"
        "with open(os.environ['FAKE_GH_LOG'], 'a', encoding='utf-8') as f:\n"
        "    f.write(json.dumps(args) + '\\n')\n"
        "assert args[:3] == ['api', '--method', 'GET'], args\n"
        "ep = args[3]\n"
        f"dados = json.loads(pathlib.Path({str(dados_mock)!r}).read_text(encoding='utf-8'))\n"
        "sha = dados['head_sha']\n"
        "if '/pulls/37/reviews' in ep:\n"
        "    print(json.dumps(dados['reviews']))\n"
        "elif '/pulls/37/files' in ep:\n"
        "    print(json.dumps(dados['pr_files']))\n"
        "elif ep.split('?',1)[0].endswith('/pulls/37'):\n"
        "    corpo = dados.get('pr_body')\n"
        "    if not corpo:\n"
        "        corpo = ('Ref #36\\nCusto fixo: US$ 0/mês\\n## Pré-check\\n- Escopo ok\\n- Risco 3\\n- Sem segredo\\n'\n"
        "                 + f'Avaliação: APROVADA\\nCommit avaliado: {sha}\\n')\n"
        "    print(json.dumps({'number': 37, 'head': {'sha': sha}, 'merged': False,\n"
        "        'merged_by': None, 'additions': 120, 'deletions': 0, 'changed_files': 1,\n"
        "        'body': corpo}))\n"
        "elif '/issues/37/comments' in ep:\n"
        "    print(json.dumps(dados['pr_comments']))\n"
        "elif ep.split('?',1)[0].endswith('/issues/37'):\n"
        "    print(json.dumps({'number': 37, 'body': 'PR body', 'pull_request': {'url': 'x'}}))\n"
        "elif ep.split('?',1)[0].endswith('/issues/36'):\n"
        "    payload = {'number': 36, 'body': dados['issue_body'], 'author_association': dados.get('issue_author_association') or 'OWNER'}\n"
        "    if dados.get('issue_eh_pr'):\n"
        "        payload['pull_request'] = {'url': 'x'}\n"
        "    print(json.dumps(payload))\n"
        "elif '/issues/36/comments' in ep:\n"
        "    print(json.dumps(dados['issue_comments']))\n"
        "elif '/actions/runs?' in ep:\n"
        "    print(json.dumps({'workflow_runs': dados['ci_runs']}))\n"
        "elif '/check-runs' in ep:\n"
        "    print(json.dumps({'check_runs': dados['check_runs']}))\n"
        "else:\n"
        "    raise SystemExit(f'endpoint inesperado: {ep}')\n",
        encoding="utf-8",
    )
    fake_gh.chmod(fake_gh.stat().st_mode | stat.S_IEXEC)
    return fake_gh, chamadas_log


class EvidenciaGateTests(unittest.TestCase):
    def test_queda_depois_da_operacao_e_retomada_sem_duplicar(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "ledger.json"
            efeitos_externos: list[str] = []

            def chamada_com_queda_apos_conclusao() -> str:
                evidencia_gate.registrar_operacao(
                    "36-t1",
                    "abrir-pr-draft",
                    ledger_path=ledger,
                    operacao=lambda: efeitos_externos.append("pr-criado"),
                )
                raise ConnectionError("queda de conexão depois da operação concluída")

            with self.assertRaises(ConnectionError):
                chamada_com_queda_apos_conclusao()

            self.assertEqual(efeitos_externos, ["pr-criado"])

            # Retomada na mesma tentativa (36-t1): não duplica a operação já concluída.
            retomada = evidencia_gate.registrar_operacao(
                "36-t1",
                "abrir-pr-draft",
                ledger_path=ledger,
                operacao=lambda: efeitos_externos.append("pr-duplicado"),
            )
            self.assertEqual(retomada, "ja_registrada")
            self.assertEqual(efeitos_externos, ["pr-criado"])
            self.assertEqual(
                evidencia_gate.operacoes_concluidas("36-t1", ledger_path=ledger),
                ["abrir-pr-draft"],
            )

    def test_queda_entre_execucao_e_registro_de_conclusao_write_ahead(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "ledger.json"
            efeitos_externos: list[str] = []
            gravar_original = evidencia_gate._gravar_json_atomico
            escritas = 0

            def gravar_com_queda_na_conclusao(path: Path, payload: dict[str, Any]) -> None:
                nonlocal escritas
                escritas += 1
                if escritas == 2:
                    raise OSError("processo caiu após executar e antes de gravar concluída")
                gravar_original(path, payload)

            # A operação externa executa, mas o processo cai antes de marcar "concluida".
            with mock.patch.object(
                evidencia_gate, "_gravar_json_atomico", side_effect=gravar_com_queda_na_conclusao
            ):
                with self.assertRaises(OSError):
                    evidencia_gate.registrar_operacao(
                        "36-t1",
                        "comentar-evidencia",
                        ledger_path=ledger,
                        operacao=lambda: efeitos_externos.append("comentario-enviado"),
                    )

            self.assertEqual(efeitos_externos, ["comentario-enviado"])
            # Intenção ficou gravada write-ahead e não conta como concluída.
            dados_ledger = evidencia_gate.carregar_ledger(ledger)
            self.assertEqual(
                dados_ledger["missoes"]["36-t1"]["operacoes"]["comentar-evidencia"]["fase"],
                "intencao",
            )
            self.assertEqual(
                evidencia_gate.operacoes_concluidas("36-t1", ledger_path=ledger),
                [],
            )

            # Retomada sem verificador: NÃO repete a operação e devolve "intencao_pendente".
            retomada_sem_verificador = evidencia_gate.registrar_operacao(
                "36-t1",
                "comentar-evidencia",
                ledger_path=ledger,
                operacao=lambda: efeitos_externos.append("comentario-duplicado"),
            )
            self.assertEqual(retomada_sem_verificador, "intencao_pendente")
            self.assertEqual(efeitos_externos, ["comentario-enviado"])

            # Retomada com verificador ja_ocorreu() confirmando que o efeito já existe:
            # marca concluída sem reexecutar.
            retomada_reconciliada = evidencia_gate.registrar_operacao(
                "36-t1",
                "comentar-evidencia",
                ledger_path=ledger,
                operacao=lambda: efeitos_externos.append("comentario-duplicado-2"),
                ja_ocorreu=lambda: "comentario-enviado" in efeitos_externos,
            )
            self.assertEqual(retomada_reconciliada, "ja_registrada")
            self.assertEqual(efeitos_externos, ["comentario-enviado"])
            self.assertEqual(
                evidencia_gate.operacoes_concluidas("36-t1", ledger_path=ledger),
                ["comentar-evidencia"],
            )

            # Se a operação lançou exceção antes do efeito externo e ja_ocorreu() diz False,
            # a retomada autorizada pelo verificador pode executar uma única vez.
            def falhar_antes_do_efeito() -> None:
                raise RuntimeError("falha antes de criar recurso")

            with self.assertRaises(RuntimeError):
                evidencia_gate.registrar_operacao(
                    "36-t1",
                    "abrir-issue-followup",
                    ledger_path=ledger,
                    operacao=falhar_antes_do_efeito,
                )
            self.assertEqual(
                evidencia_gate.registrar_operacao(
                    "36-t1",
                    "abrir-issue-followup",
                    ledger_path=ledger,
                    operacao=lambda: efeitos_externos.append("indevido"),
                ),
                "intencao_pendente",
            )
            self.assertEqual(
                evidencia_gate.registrar_operacao(
                    "36-t1",
                    "abrir-issue-followup",
                    ledger_path=ledger,
                    operacao=lambda: efeitos_externos.append("followup-criado"),
                    ja_ocorreu=lambda: "followup-criado" in efeitos_externos,
                ),
                "executada",
            )
            self.assertEqual(
                efeitos_externos, ["comentario-enviado", "followup-criado"]
            )

    def test_repeticao_de_chamada(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "ledger.json"
            contador = 0

            def incrementar() -> None:
                nonlocal contador
                contador += 1

            r1 = evidencia_gate.registrar_operacao(
                "36-t1", "publicar-evidencia", ledger_path=ledger, operacao=incrementar
            )
            r2 = evidencia_gate.registrar_operacao(
                "36-t1", "publicar-evidencia", ledger_path=ledger, operacao=incrementar
            )
            self.assertEqual(r1, "executada")
            self.assertEqual(r2, "ja_registrada")
            self.assertEqual(contador, 1)

            # Também via subcomando CLI `registrar` (padrão e com --fase intencao|concluida).
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "registrar",
                    "--mission-id",
                    "36-t1",
                    "--chave",
                    "publicar-evidencia",
                    "--ledger",
                    str(ledger),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertEqual(proc.stdout.strip(), "ja_registrada")

            for fase, esperado in (
                ("intencao", "intencao"),
                ("intencao", "intencao_pendente"),
                ("concluida", "concluida"),
                ("concluida", "ja_registrada"),
            ):
                p_fase = subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "scripts" / "evidencia_gate.py"),
                        "registrar",
                        "--mission-id",
                        "36-t1",
                        "--chave",
                        "etapa-cli-wal",
                        "--fase",
                        fase,
                        "--ledger",
                        str(ledger),
                    ],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertEqual(p_fase.stdout.strip(), esperado)

    def test_reprovacao_do_ego(self) -> None:
        fontes_reprovada = fontes_caso_feliz()
        fontes_reprovada["ego"]["veredito"] = "REPROVADA"
        ev1 = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", fontes_reprovada)
        self.assertFalse(ev1["aprovada"])
        self.assertFalse(ev1["evidencia_tecnica"]["ok"])
        self.assertIn("ego_reprovado", ev1["motivos_reprovacao"])
        validar_contra_schema(ev1, SCHEMA)

        # Ego aprovou, mas avaliou um commit anterior ao HEAD atual do PR.
        fontes_outro_commit = fontes_caso_feliz()
        fontes_outro_commit["ego"]["commit_avaliado"] = "1111111222222233333334444444555555566666"
        ev2 = evidencia_gate.avaliar_evidencia("36-t1", "codex", fontes_outro_commit)
        self.assertFalse(ev2["aprovada"])
        self.assertFalse(ev2["evidencia_tecnica"]["ok"])
        self.assertIn("ego_commit_divergente", ev2["motivos_reprovacao"])
        validar_contra_schema(ev2, SCHEMA)

    def test_sucesso_sem_artefato_detectado_como_falha(self) -> None:
        # Caso real: exit_code 0, porém nenhum artefato produzido.
        fontes_vazio = fontes_caso_feliz()
        fontes_vazio["execucao"] = {
            "exit_code": 0,
            "artefatos_esperados": ["scripts/evidencia_gate.py"],
            "artefatos_produzidos": [],
        }
        ev_vazio = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", fontes_vazio)
        self.assertFalse(ev_vazio["aprovada"])
        self.assertFalse(ev_vazio["evidencia_tecnica"]["ok"])
        self.assertEqual(ev_vazio["execucao"]["status"], "FALHA")
        self.assertIn("execucao_sem_artefato", ev_vazio["motivos_reprovacao"])
        self.assertEqual(
            ev_vazio["execucao"]["artefatos_ausentes"], ["scripts/evidencia_gate.py"]
        )
        validar_contra_schema(ev_vazio, SCHEMA)

        # Caso com exit_code 0, mas artefato produzido com SHA diferente do esperado.
        fontes_sha_diff = fontes_caso_feliz()
        fontes_sha_diff["execucao"]["artefatos_produzidos"][0]["sha"] = "9999ffff"
        ev_sha = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", fontes_sha_diff)
        self.assertFalse(ev_sha["aprovada"])
        self.assertEqual(ev_sha["execucao"]["status"], "FALHA")
        self.assertIn("execucao_sem_artefato", ev_sha["motivos_reprovacao"])
        self.assertIn("artefato_sha_divergente", ev_sha["motivos_reprovacao"])
        self.assertEqual(
            ev_sha["execucao"]["artefatos_sha_divergente"], ["scripts/evidencia_gate.py"]
        )
        validar_contra_schema(ev_sha, SCHEMA)

        # Caso sem nenhum artefato esperado declarado: reprova, não aprova por omissão.
        fontes_sem_decl = fontes_caso_feliz()
        fontes_sem_decl["execucao"]["artefatos_esperados"] = []
        ev_sem_decl = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", fontes_sem_decl)
        self.assertFalse(ev_sem_decl["aprovada"])
        self.assertFalse(ev_sem_decl["evidencia_tecnica"]["ok"])
        self.assertIn(
            "artefatos_esperados_nao_declarados", ev_sem_decl["motivos_reprovacao"]
        )
        validar_contra_schema(ev_sem_decl, SCHEMA)

    def test_exit_code_ausente_nunca_assume_zero(self) -> None:
        fontes_ausente = fontes_caso_feliz()
        del fontes_ausente["execucao"]["exit_code"]
        ev = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", fontes_ausente)
        self.assertFalse(ev["aprovada"])
        self.assertFalse(ev["evidencia_tecnica"]["ok"])
        self.assertIsNone(ev["execucao"]["exit_code"])
        self.assertEqual(ev["execucao"]["status"], "FALHA")
        self.assertIn("execucao_exit_code_ausente", ev["motivos_reprovacao"])
        validar_contra_schema(ev, SCHEMA)

    def test_sha_divergente(self) -> None:
        fontes = fontes_caso_feliz()
        fontes["ci"]["head_sha"] = "0000000111111122222223333333444444455555"
        ev = evidencia_gate.avaliar_evidencia("36-t1", "claude", fontes)
        self.assertFalse(ev["aprovada"])
        self.assertFalse(ev["ci"]["sha_compativel"])
        self.assertIn("sha_divergente", ev["motivos_reprovacao"])

    def test_teste_obrigatorio_falhando(self) -> None:
        fontes = fontes_caso_feliz()
        fontes["ci"]["checks"][0]["conclusao"] = "failure"
        ev = evidencia_gate.avaliar_evidencia("36-t1", "claude", fontes)
        self.assertFalse(ev["aprovada"])
        self.assertFalse(ev["evidencia_tecnica"]["ok"])
        self.assertEqual(ev["status"], "REPROVADA")
        self.assertFalse(ev["ci"]["obrigatorios_ok"])
        self.assertEqual(ev["ci"]["checks_obrigatorios_falhos"], ["validate"])
        self.assertIn("check_obrigatorio_falhando", ev["motivos_reprovacao"])
        validar_contra_schema(ev, SCHEMA)

    def test_check_obrigatorio_in_progress_fica_pendente(self) -> None:
        fontes = fontes_caso_feliz()
        fontes["ci"]["checks"][0] = {
            "nome": "validate",
            "conclusao": "in_progress",
            "obrigatorio": True,
        }
        ev = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", fontes)
        self.assertTrue(ev["evidencia_tecnica"]["ok"])
        self.assertEqual(ev["evidencia_tecnica"]["status"], "ok")
        self.assertEqual(ev["evidencia_tecnica"]["motivos"], [])
        self.assertFalse(ev["aprovada"])
        self.assertEqual(ev["status"], "PENDENTE_APROVACAO_HUMANA")
        self.assertIn("check_obrigatorio_pendente", ev["motivos_reprovacao"])
        self.assertNotIn("check_obrigatorio_falhando", ev["motivos_reprovacao"])
        validar_contra_schema(ev, SCHEMA)

    def test_check_evidencia_com_failure_eh_ignorado(self) -> None:
        fontes = fontes_caso_feliz()
        fontes["ci"]["checks"] = [
            {"nome": "validate", "conclusao": "success", "obrigatorio": True},
            {"nome": "evidencia", "conclusao": "failure", "obrigatorio": True},
        ]
        ev = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", fontes)
        self.assertTrue(ev["evidencia_tecnica"]["ok"])
        self.assertTrue(ev["aprovada"])
        self.assertEqual(ev["status"], "APROVADA")
        self.assertEqual(ev["motivos_reprovacao"], [])
        self.assertEqual([c["nome"] for c in ev["ci"]["checks"]], ["validate"])
        validar_contra_schema(ev, SCHEMA)

    def test_parecer_ego_ausente_fica_pendente(self) -> None:
        fontes = fontes_caso_feliz()
        fontes["ego"] = {
            "veredito": "AUSENTE",
            "commit_avaliado": "",
        }
        ev = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", fontes)
        self.assertTrue(ev["evidencia_tecnica"]["ok"])
        self.assertFalse(ev["aprovada"])
        self.assertFalse(ev["ego"]["aprovado"])
        self.assertEqual(ev["status"], "PENDENTE_APROVACAO_HUMANA")
        self.assertIn("parecer_ego_pendente", ev["motivos_reprovacao"])
        self.assertNotIn("ego_reprovado", ev["motivos_reprovacao"])
        self.assertNotIn("ego_commit_divergente", ev["motivos_reprovacao"])
        validar_contra_schema(ev, SCHEMA)

    def test_aprovacao_de_bot_nao_conta(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fontes = copy.deepcopy(fontes_caso_feliz())
            fontes["approved"] = True
            fontes["github"]["approved"] = True
            fontes["github"]["reviews"] = [
                {
                    "autor": "github-actions[bot]",
                    "tipo_autor": "Bot",
                    "estado": "APPROVED",
                },
                {
                    "autor": "revisor-auto",
                    "tipo_autor": "Bot",
                    "estado": "APPROVED",
                },
            ]
            arq_fontes = Path(tmp) / "fontes.json"
            arq_saida = Path(tmp) / "evidencia-36-t1.json"
            arq_fontes.write_text(json.dumps(fontes), encoding="utf-8")

            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "antigravity",
                    "--fontes",
                    str(arq_fontes),
                    "--saida",
                    str(arq_saida),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            # Bot não conta como humano: aprovação humana fica pendente e o check
            # do CI sai em não-sucesso, mesmo com evidência técnica ok.
            self.assertEqual(proc.returncode, 1, msg=proc.stderr or proc.stdout)
            self.assertIn("NAO_SUCESSO", proc.stderr)
            self.assertIn("PENDENTE_APROVACAO_HUMANA", proc.stderr)
            ev = json.loads(arq_saida.read_text(encoding="utf-8"))
            self.assertTrue(ev["evidencia_tecnica"]["ok"])
            self.assertEqual(ev["evidencia_tecnica"]["status"], "ok")
            self.assertFalse(ev["aprovacao_humana"]["aprovado"])
            self.assertEqual(ev["aprovacao_humana"]["estado"], "pendente")
            self.assertFalse(ev["aprovada"])
            self.assertEqual(ev["status"], "PENDENTE_APROVACAO_HUMANA")
            self.assertEqual(ev["motivos_reprovacao"], [])
            self.assertIn("approved", ev["aprovacao_humana"]["campos_ignorados"])
            self.assertIn("github.approved", ev["aprovacao_humana"]["campos_ignorados"])
            validar_contra_schema(ev, SCHEMA)

    def test_changes_requested_de_humano_bloqueia_aprovacao_humana(self) -> None:
        fontes = fontes_caso_feliz()
        fontes["github"]["reviews"] = [
            {
                "autor": "andrelemos2",
                "tipo_autor": "User",
                "estado": "CHANGES_REQUESTED",
            }
        ]
        ev = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", fontes)
        self.assertTrue(ev["evidencia_tecnica"]["ok"])
        self.assertEqual(ev["aprovacao_humana"]["estado"], "bloqueada")
        self.assertFalse(ev["aprovacao_humana"]["aprovado"])
        self.assertEqual(ev["aprovacao_humana"]["bloqueadores"], ["andrelemos2"])
        self.assertFalse(ev["aprovada"])
        self.assertEqual(ev["status"], "REPROVADA")
        self.assertIn("aprovacao_humana_bloqueada", ev["motivos_reprovacao"])
        validar_contra_schema(ev, SCHEMA)

    def test_merge_sem_humano(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fontes = fontes_caso_feliz()
            fontes["github"]["reviews"] = []
            fontes["github"]["merge"] = {
                "feito": True,
                "por": "auto-merge[bot]",
                "tipo_autor": "Bot",
            }
            arq_fontes = Path(tmp) / "fontes.json"
            arq_saida = Path(tmp) / "evidencia-36-t1.json"
            arq_fontes.write_text(json.dumps(fontes), encoding="utf-8")

            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "claude",
                    "--fontes",
                    str(arq_fontes),
                    "--saida",
                    str(arq_saida),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(proc.returncode, 0)
            ev = json.loads(arq_saida.read_text(encoding="utf-8"))
            self.assertFalse(ev["aprovada"])
            self.assertFalse(ev["evidencia_tecnica"]["ok"])
            self.assertEqual(ev["aprovacao_humana"]["estado"], "bloqueada")
            self.assertIn("merge_sem_aprovacao_humana", ev["motivos_reprovacao"])
            validar_contra_schema(ev, SCHEMA)

    def test_mission_id_com_tentativa_e_executor(self) -> None:
        self.assertEqual(evidencia_gate.validar_mission_id("36-t1"), (36, 1))
        self.assertEqual(evidencia_gate.validar_mission_id("108-t3"), (108, 3))
        for invalido in ("36", "36-1", "0-t1", "36-t0", "issue36-t1", "36-t1-x", ""):
            with self.subTest(mission_id=invalido):
                with self.assertRaises(ValueError):
                    evidencia_gate.validar_mission_id(invalido)

        for exec_ok in ("antigravity", "codex", "claude", "humano", "outro-agente"):
            self.assertEqual(evidencia_gate.validar_executor(exec_ok), exec_ok)
        with self.assertRaises(ValueError):
            evidencia_gate.validar_executor("")
        with self.assertRaises(ValueError):
            evidencia_gate.validar_executor("   ")

    def test_caso_feliz_aprovado_e_conformidade_com_schema(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            arq_fontes = Path(tmp) / "fontes.json"
            arq_ledger = Path(tmp) / "ledger.json"
            arq_saida = Path(tmp) / "evidencia-36-t2.json"
            arq_fontes.write_text(json.dumps(fontes_caso_feliz()), encoding="utf-8")

            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t2",
                    "--executor",
                    "antigravity",
                    "--fontes",
                    str(arq_fontes),
                    "--ledger",
                    str(arq_ledger),
                    "--saida",
                    str(arq_saida),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
            ev = json.loads(arq_saida.read_text(encoding="utf-8"))
            self.assertTrue(ev["aprovada"])
            self.assertTrue(ev["evidencia_tecnica"]["ok"])
            self.assertEqual(ev["aprovacao_humana"]["estado"], "aprovada")
            self.assertEqual(ev["status"], "APROVADA")
            self.assertEqual(ev["issue"], 36)
            self.assertEqual(ev["tentativa"], 2)
            self.assertEqual(ev["motivos_reprovacao"], [])
            validar_contra_schema(ev, SCHEMA)

    def test_modo_github_somente_leitura_via_gh_api(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                issue_body=(
                    "## Escopo\nContrato de evidências\n\n"
                    "## Artefatos esperados\n"
                    "- `scripts/evidencia_gate.py`\n"
                ),
            )

            saida = tmp_path / "evidencia-36-t1.json"
            env = os.environ.copy()
            env["GH_BIN"] = str(fake_gh)
            env["FAKE_GH_LOG"] = str(chamadas_log)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "antigravity",
                    "--github",
                    "37",
                    "--repo",
                    "andrelemos2/estudio-de-software",
                    "--saida",
                    str(saida),
                ],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertTrue(ev["aprovada"])
            self.assertEqual(ev["execucao"]["fonte_esperados"], "issue#36")
            self.assertEqual(ev["execucao"]["exit_code"], 0)
            validar_contra_schema(ev, SCHEMA)
            chamadas = [
                json.loads(ln) for ln in chamadas_log.read_text(encoding="utf-8").splitlines()
            ]
            self.assertTrue(all(c[:3] == ["api", "--method", "GET"] for c in chamadas))
            self.assertTrue(any(c[3].endswith("/issues/36") for c in chamadas))

    def test_modo_github_issue_independente_exit_code_ci_e_bloqueio_de_override(self) -> None:
        # 1. Issue não declara artefatos esperados => reprova por omissão proibida.
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                issue_body="Issue #36 sem seção de artefatos esperados.",
            )
            saida = tmp_path / "ev-sem-esperados.json"
            env = os.environ.copy()
            env["GH_BIN"] = str(fake_gh)
            env["FAKE_GH_LOG"] = str(chamadas_log)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "antigravity",
                    "--github",
                    "37",
                    "--repo",
                    "andrelemos2/estudio-de-software",
                    "--saida",
                    str(saida),
                ],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertFalse(ev["evidencia_tecnica"]["ok"])
            self.assertIn("artefatos_esperados_nao_declarados", ev["motivos_reprovacao"])

        # 2. Issue pede 2 artefatos (bloco JSON), PR só entrega 1, CI sem conclusão,
        # e --fontes tenta injetar esperados falsos e exit_code 0 => fonte GitHub prevalece.
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                issue_body=(
                    "Especificação:\n```json\n"
                    '{"artefatos_esperados": ["scripts/evidencia_gate.py", "docs/evidencia.md"]}\n'
                    "```\n"
                ),
                ci_runs=[
                    {
                        "id": 555,
                        "head_sha": HEAD_SHA,
                        "status": "in_progress",
                        "conclusion": None,
                    }
                ],
            )
            fontes_tentativa_override = {
                "execucao": {
                    "exit_code": 0,
                    "artefatos_esperados": ["scripts/evidencia_gate.py"],
                }
            }
            arq_fontes = tmp_path / "override.json"
            arq_fontes.write_text(json.dumps(fontes_tentativa_override), encoding="utf-8")
            saida = tmp_path / "ev-sem-override.json"
            env = os.environ.copy()
            env["GH_BIN"] = str(fake_gh)
            env["FAKE_GH_LOG"] = str(chamadas_log)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "codex",
                    "--github",
                    "37",
                    "--fontes",
                    str(arq_fontes),
                    "--repo",
                    "andrelemos2/estudio-de-software",
                    "--saida",
                    str(saida),
                ],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertIsNone(ev["execucao"]["exit_code"])
            self.assertEqual(ev["execucao"]["fonte_esperados"], "issue#36")
            self.assertEqual(ev["execucao"]["artefatos_ausentes"], ["docs/evidencia.md"])
            self.assertNotIn("execucao_exit_code_ausente", ev["motivos_reprovacao"])
            self.assertIn("execucao_sem_artefato", ev["motivos_reprovacao"])
            validar_contra_schema(ev, SCHEMA)

        # 3. CI com conclusão diferente de "success" => exit_code != 0 => execucao_falhou,
        # e --manifesto funciona apenas offline (proibido com --github).
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                ci_runs=[
                    {
                        "id": 555,
                        "head_sha": HEAD_SHA,
                        "status": "completed",
                        "conclusion": "failure",
                    }
                ],
            )
            saida = tmp_path / "ev-ci-falhou.json"
            env = os.environ.copy()
            env["GH_BIN"] = str(fake_gh)
            env["FAKE_GH_LOG"] = str(chamadas_log)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "claude",
                    "--github",
                    "37",
                    "--repo",
                    "andrelemos2/estudio-de-software",
                    "--saida",
                    str(saida),
                ],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertNotEqual(ev["execucao"]["exit_code"], 0)
            self.assertIsNotNone(ev["execucao"]["exit_code"])
            self.assertIn("execucao_falhou", ev["motivos_reprovacao"])

            manifesto = tmp_path / "issue-local.md"
            manifesto.write_text(
                "## Artefatos esperados\n- scripts/evidencia_gate.py\n- scripts/test_evidencia_gate.py\n",
                encoding="utf-8",
            )
            proc_proibido = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--github",
                    "37",
                    "--manifesto",
                    str(manifesto),
                ],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_proibido.returncode, 2)

            fontes_local = fontes_caso_feliz()
            fontes_local["execucao"]["artefatos_esperados"] = []
            arq_local = tmp_path / "fontes-local.json"
            saida_local = tmp_path / "ev-local.json"
            arq_local.write_text(json.dumps(fontes_local), encoding="utf-8")
            proc_local = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "antigravity",
                    "--fontes",
                    str(arq_local),
                    "--manifesto",
                    str(manifesto),
                    "--saida",
                    str(saida_local),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_local.returncode, 0, msg=proc_local.stderr)
            ev_local = json.loads(saida_local.read_text(encoding="utf-8"))
            self.assertEqual(ev_local["execucao"]["fonte_esperados"], "manifesto:issue-local.md")

    def test_modo_github_ignora_run_evidence_gate_e_fica_pendente_com_validar_plugin_in_progress(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                ci_runs=[
                    {
                        "id": 554,
                        "name": "Evidence Gate",
                        "head_sha": HEAD_SHA,
                        "status": "completed",
                        "conclusion": "failure",
                    },
                    {
                        "id": 555,
                        "name": "Validar plugin",
                        "head_sha": HEAD_SHA,
                        "status": "in_progress",
                        "conclusion": None,
                    },
                ],
                check_runs=[
                    {
                        "id": 1,
                        "name": "validate",
                        "status": "completed",
                        "conclusion": "success",
                    },
                    {
                        "id": 2,
                        "name": "evidencia",
                        "status": "completed",
                        "conclusion": "failure",
                    },
                ],
            )
            saida = tmp_path / "ev-em-andamento.json"
            env = os.environ.copy()
            env.pop("GITHUB_RUN_ID", None)
            env.pop("EVIDENCIA_ESPERA_S", None)
            env["GH_BIN"] = str(fake_gh)
            env["FAKE_GH_LOG"] = str(chamadas_log)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "antigravity",
                    "--github",
                    "37",
                    "--repo",
                    "andrelemos2/estudio-de-software",
                    "--saida",
                    str(saida),
                ],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1, msg=proc.stderr or proc.stdout)
            self.assertIn("NAO_SUCESSO", proc.stderr)
            self.assertIn("execucao_em_andamento", proc.stderr)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertTrue(ev["evidencia_tecnica"]["ok"])
            self.assertFalse(ev["aprovada"])
            self.assertEqual(ev["status"], "PENDENTE_APROVACAO_HUMANA")
            self.assertIsNone(ev["execucao"]["exit_code"])
            self.assertNotIn("execucao_exit_code_ausente", ev["motivos_reprovacao"])
            self.assertNotIn("execucao_falhou", ev["motivos_reprovacao"])
            self.assertIn("execucao_em_andamento", ev["motivos_reprovacao"])
            validar_contra_schema(ev, SCHEMA)

    def test_modo_github_run_completed_com_conclusion_null_gera_exit_code_ausente(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                ci_runs=[
                    {
                        "id": 555,
                        "name": "Validar plugin",
                        "head_sha": HEAD_SHA,
                        "status": "completed",
                        "conclusion": None,
                    }
                ],
            )
            saida = tmp_path / "ev-conclusion-null.json"
            env = os.environ.copy()
            env.pop("GITHUB_RUN_ID", None)
            env.pop("EVIDENCIA_ESPERA_S", None)
            env["GH_BIN"] = str(fake_gh)
            env["FAKE_GH_LOG"] = str(chamadas_log)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "antigravity",
                    "--github",
                    "37",
                    "--repo",
                    "andrelemos2/estudio-de-software",
                    "--saida",
                    str(saida),
                ],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertFalse(ev["evidencia_tecnica"]["ok"])
            self.assertFalse(ev["aprovada"])
            self.assertEqual(ev["status"], "REPROVADA")
            self.assertIsNone(ev["execucao"]["exit_code"])
            self.assertEqual(ev["execucao"]["status"], "FALHA")
            self.assertIn("execucao_exit_code_ausente", ev["motivos_reprovacao"])
            validar_contra_schema(ev, SCHEMA)

    def test_modo_github_check_obrigatorio_concluido_com_failure_falha(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                check_runs=[
                    {
                        "id": 1,
                        "name": "validate",
                        "status": "completed",
                        "conclusion": "failure",
                    }
                ],
            )
            saida = tmp_path / "ev-check-failure.json"
            env = os.environ.copy()
            env.pop("GITHUB_RUN_ID", None)
            env.pop("EVIDENCIA_ESPERA_S", None)
            env["GH_BIN"] = str(fake_gh)
            env["FAKE_GH_LOG"] = str(chamadas_log)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "claude",
                    "--github",
                    "37",
                    "--repo",
                    "andrelemos2/estudio-de-software",
                    "--saida",
                    str(saida),
                ],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertFalse(ev["evidencia_tecnica"]["ok"])
            self.assertFalse(ev["aprovada"])
            self.assertEqual(ev["status"], "REPROVADA")
            self.assertFalse(ev["ci"]["obrigatorios_ok"])
            self.assertEqual(ev["ci"]["checks_obrigatorios_falhos"], ["validate"])
            self.assertIn("check_obrigatorio_falhando", ev["motivos_reprovacao"])
            validar_contra_schema(ev, SCHEMA)

    def test_documentacao_e_workflow_consistentes(self) -> None:
        doc = ROOT / "docs" / "evidencia.md"
        texto_doc = doc.read_text(encoding="utf-8")
        self.assertIn(
            "Issue → Indy (quando precisar, antes do Neo) → Neo → revisores com veto + Ego lendo a evidência → André decide o merge",
            texto_doc,
        )
        blocos_json = re.findall(r"```json\n(.*?)\n```", texto_doc, re.S)
        self.assertGreaterEqual(len(blocos_json), 1)
        exemplo_fontes = json.loads(blocos_json[0])
        ev = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", exemplo_fontes)
        self.assertTrue(ev["aprovada"])
        validar_contra_schema(ev, SCHEMA)

        for link in re.findall(r"\]\(([^)]+)\)", texto_doc):
            if link.startswith(("http://", "https://", "mailto:", "#")):
                continue
            alvo = (doc.parent / link.split("#", 1)[0]).resolve()
            self.assertTrue(alvo.exists(), f"link quebrado em docs/evidencia.md: {link}")

        wf = (ROOT / ".github" / "workflows" / "evidencia.yml").read_text(encoding="utf-8")
        for exigido in (
            "pull_request:",
            "contents: read",
            "issues: read",
            "pull-requests: read",
            "checks: read",
            "actions: read",
            "runs-on: ubuntu-latest",
            "concurrency:",
            "cancel-in-progress: true",
            "github.event.workflow_run.pull_requests[0].number",
        ):
            self.assertIn(exigido, wf)
        self.assertIn(
            "github.event_name == 'workflow_run' && github.event.repository.default_branch",
            wf,
        )
        self.assertNotIn(
            "ref: ${{ github.event.pull_request.head.sha || github.event.workflow_run.head_sha }}",
            wf,
        )

        padrao_permissao_escrita = re.compile(
            r"(?im)(?:^\s*permissions\s*:\s*write(?:-all)?\b|:\s*write(?:-all)?\b)"
        )
        self.assertIsNone(
            padrao_permissao_escrita.search(wf),
            "workflow não pode declarar permissões de escrita",
        )
        self.assertIsNotNone(padrao_permissao_escrita.search("  contents: write\n"))
        self.assertIsNotNone(padrao_permissao_escrita.search("permissions: write-all\n"))
        self.assertNotIn("--ledger", wf)
        self.assertNotIn("ledger-", wf)
        self.assertIn("não-sucesso", wf)
        self.assertIn("não-sucesso", texto_doc)
        self.assertIn("não** depende de estado entre runs", texto_doc)
        self.assertIn("NAO_SUCESSO", texto_doc)

    def _rodar_github(
        self,
        tmp_path: Path,
        fake_gh: Path,
        chamadas_log: Path,
        saida: Path,
        *,
        mission_id: str = "36-t1",
        executor: str = "antigravity",
        pr: str = "37",
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env.pop("GITHUB_RUN_ID", None)
        env.pop("EVIDENCIA_ESPERA_S", None)
        env["GH_BIN"] = str(fake_gh)
        env["FAKE_GH_LOG"] = str(chamadas_log)
        return subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "evidencia_gate.py"),
                "--mission-id",
                mission_id,
                "--executor",
                executor,
                "--github",
                pr,
                "--repo",
                "andrelemos2/estudio-de-software",
                "--saida",
                str(saida),
            ],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_ego_aprovada_sem_sha_nao_aprova(self) -> None:
        fontes = fontes_caso_feliz()
        fontes["ego"] = {"veredito": "APROVADA", "commit_avaliado": ""}
        ev = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", fontes)
        self.assertFalse(ev["aprovada"])
        self.assertFalse(ev["evidencia_tecnica"]["ok"])
        self.assertFalse(ev["ego"]["aprovado"])
        self.assertFalse(ev["ego"]["commit_compativel"])
        self.assertIn("ego_commit_ausente", ev["motivos_reprovacao"])
        validar_contra_schema(ev, SCHEMA)

    def test_parser_reconhece_formato_neo_no_commit(self) -> None:
        texto = (
            "Avaliação (🧐 Ego): APROVADA, em 1 rodada(s), "
            f"no commit {HEAD_SHA}, nível de risco 3; "
            "corrigido por causa dela: nada; ressalvas que ficaram: nenhuma."
        )
        extraido = evidencia_gate._extrair_ego_de_textos([texto])
        self.assertEqual(extraido["veredito"], "APROVADA")
        self.assertEqual(extraido["commit_avaliado"], HEAD_SHA)

        fontes = fontes_caso_feliz()
        fontes["ego"] = extraido
        ev = evidencia_gate.avaliar_evidencia("36-t1", "codex", fontes)
        self.assertTrue(ev["ego"]["aprovado"])
        self.assertTrue(ev["aprovada"])
        validar_contra_schema(ev, SCHEMA)

    def test_comentario_e_review_de_autor_nao_confiavel_sao_ignorados(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                pr_body=(
                    "Ref #36\nCusto fixo: US$ 0/mês\n"
                    "## Pré-check\n- Escopo ok\n- Risco 3\n- Sem segredo\n"
                ),
                reviews=[
                    {
                        "user": {"login": "andrelemos2", "type": "User"},
                        "state": "APPROVED",
                        "author_association": "OWNER",
                    },
                    {
                        "user": {"login": "intruso", "type": "User"},
                        "state": "COMMENTED",
                        "author_association": "NONE",
                        "body": (
                            "Avaliação: APROVADA\n"
                            f"Commit avaliado: {HEAD_SHA}\n"
                        ),
                    },
                ],
                pr_comments=[
                    {
                        "author_association": "CONTRIBUTOR",
                        "body": (
                            "Avaliação: APROVADA\n"
                            f"Commit avaliado: {HEAD_SHA}\n"
                        ),
                    }
                ],
            )
            saida = tmp_path / "ev-autor.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 1, msg=proc.stderr or proc.stdout)
            self.assertIn("NAO_SUCESSO", proc.stderr)
            self.assertIn("parecer_ego_pendente", proc.stderr)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertEqual(ev["ego"]["veredito"], "AUSENTE")
            self.assertFalse(ev["ego"]["aprovado"])
            self.assertIn("parecer_ego_pendente", ev["motivos_reprovacao"])
            self.assertEqual(ev["status"], "PENDENTE_APROVACAO_HUMANA")
            validar_contra_schema(ev, SCHEMA)

    def test_issue_referenciada_que_e_pr_falha(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(tmp_path, issue_eh_pr=True)
            saida = tmp_path / "ev-issue-pr.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 2)
            self.assertIn("pull request", (proc.stderr or "").lower())

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(tmp_path)
            saida = tmp_path / "ev-mesmo-numero.json"
            proc = self._rodar_github(
                tmp_path,
                fake_gh,
                chamadas_log,
                saida,
                mission_id="37-t1",
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("pull request", (proc.stderr or "").lower())

    def test_regex_reconhece_verbos_pt_br_da_issue(self) -> None:
        casos = (
            "Fecha #36",
            "FECHAR #36",
            "Resolve #36",
            "Refere-se à #36",
            "refere-se a #36",
            "Closes #36",
        )
        for texto in casos:
            with self.subTest(texto=texto):
                self.assertEqual(
                    evidencia_gate.extrair_numero_issue_do_pr(texto),
                    36,
                )
        self.assertIsNone(evidencia_gate.extrair_numero_issue_do_pr("PR sem issue"))
        self.assertEqual(
            evidencia_gate.extrair_numero_issue_do_pr("", "estudio/36-contrato-evidencias"),
            36,
        )

    def test_comentario_da_issue_de_autor_nao_confiavel_nao_declara_artefatos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                issue_body="Issue #36 sem seção de artefatos esperados.",
                issue_comments=[
                    {
                        "author_association": "NONE",
                        "body": "## Artefatos esperados\n- `scripts/evidencia_gate.py`\n",
                    }
                ],
            )
            saida = tmp_path / "ev-issue-comment.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 1)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertIn("artefatos_esperados_nao_declarados", ev["motivos_reprovacao"])

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                issue_body="Issue #36 sem seção de artefatos esperados.",
                issue_comments=[
                    {
                        "id": 9001,
                        "created_at": "2026-12-29T09:52:17Z",
                        "author_association": "OWNER",
                        "body": "## Artefatos esperados\n- `scripts/evidencia_gate.py`\n",
                    }
                ],
            )
            saida = tmp_path / "ev-issue-comment-owner.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertEqual(
                ev["execucao"]["fonte_esperados"], "issue#36/comentario#9001"
            )
            self.assertTrue(ev["evidencia_tecnica"]["ok"])

    def test_executor_livre_nao_e_reescrito_para_humano(self) -> None:
        fontes = fontes_caso_feliz()
        ev = evidencia_gate.avaliar_evidencia("36-t1", "neo-agente-unico", fontes)
        self.assertEqual(ev["executor"], "neo-agente-unico")
        validar_contra_schema(ev, SCHEMA)

        with tempfile.TemporaryDirectory() as tmp:
            arq_fontes = Path(tmp) / "fontes.json"
            arq_saida = Path(tmp) / "evidencia-36-t1.json"
            arq_fontes.write_text(json.dumps(fontes), encoding="utf-8")
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "cursor-cloud",
                    "--fontes",
                    str(arq_fontes),
                    "--saida",
                    str(arq_saida),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
            gravado = json.loads(arq_saida.read_text(encoding="utf-8"))
            self.assertEqual(gravado["executor"], "cursor-cloud")

    def test_custo_ausente_nao_vira_zero_e_precheck_aceita_mandante(self) -> None:
        fontes = fontes_caso_feliz()
        del fontes["custo_fixo_mensal_usd"]
        ev = evidencia_gate.avaliar_evidencia("36-t1", "humano", fontes)
        self.assertIsNone(ev["custo_fixo_mensal_usd"])
        self.assertFalse(ev["evidencia_tecnica"]["ok"])
        self.assertIn("custo_fixo_ausente", ev["motivos_reprovacao"])
        validar_contra_schema(ev, SCHEMA)

        self.assertIsNone(evidencia_gate._extrair_custo_fixo("PR sem custo declarado"))
        precheck = evidencia_gate._extrair_precheck(
            "## Pré-check\n"
            "1. CI verde\n"
            "2. Zero diff em infra\n"
            "3. Testes locais\n"
            "4. Mandante (modo só registro): @andrelemos2 | executor: antigravity\n"
        )
        self.assertEqual(len(precheck), 4)
        self.assertTrue(precheck[3].startswith("Mandante"))

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                pr_body=(
                    "Ref #36\n"
                    "## Pré-check\n"
                    "- Escopo ok\n"
                    "- Risco 3\n"
                    "- Sem segredo\n"
                    "- Mandante: @andrelemos2\n"
                    f"Avaliação: APROVADA\nCommit avaliado: {HEAD_SHA}\n"
                ),
            )
            saida = tmp_path / "ev-custo-ausente.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 1)
            ev_gh = json.loads(saida.read_text(encoding="utf-8"))
            self.assertIsNone(ev_gh["custo_fixo_mensal_usd"])
            self.assertIn("custo_fixo_ausente", ev_gh["motivos_reprovacao"])
            self.assertEqual(len(ev_gh["precheck"]), 4)
            self.assertTrue(any(ln.startswith("Mandante") for ln in ev_gh["precheck"]))
            validar_contra_schema(ev_gh, SCHEMA)

    def test_modo_github_rerun_em_andamento_nao_usa_run_anterior_concluido(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                ci_runs=[
                    {
                        "id": 555,
                        "name": "Validar plugin",
                        "head_sha": HEAD_SHA,
                        "status": "completed",
                        "conclusion": "success",
                        "created_at": "2026-12-29T10:00:00Z",
                    },
                    {
                        "id": 556,
                        "name": "Validar plugin",
                        "head_sha": HEAD_SHA,
                        "status": "in_progress",
                        "conclusion": None,
                        "created_at": "2026-12-29T11:00:00Z",
                    },
                ],
            )
            saida = tmp_path / "ev-rerun.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 1, msg=proc.stderr or proc.stdout)
            self.assertIn("NAO_SUCESSO", proc.stderr)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertTrue(ev["evidencia_tecnica"]["ok"])
            self.assertIsNone(ev["execucao"]["exit_code"])
            self.assertIn("execucao_em_andamento", ev["motivos_reprovacao"])
            self.assertEqual(ev["status"], "PENDENTE_APROVACAO_HUMANA")
            validar_contra_schema(ev, SCHEMA)

    def test_check_pendente_sai_em_nao_sucesso(self) -> None:
        fontes = fontes_caso_feliz()
        fontes["ci"]["checks"][0] = {
            "nome": "validate",
            "conclusao": "in_progress",
            "obrigatorio": True,
        }
        with tempfile.TemporaryDirectory() as tmp:
            arq_fontes = Path(tmp) / "fontes.json"
            arq_saida = Path(tmp) / "evidencia-36-t1.json"
            arq_fontes.write_text(json.dumps(fontes), encoding="utf-8")
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "antigravity",
                    "--fontes",
                    str(arq_fontes),
                    "--saida",
                    str(arq_saida),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1, msg=proc.stderr or proc.stdout)
            self.assertIn("NAO_SUCESSO", proc.stderr)
            self.assertIn("check_obrigatorio_pendente", proc.stderr)
            ev = json.loads(arq_saida.read_text(encoding="utf-8"))
            self.assertFalse(ev["aprovada"])
            self.assertEqual(ev["status"], "PENDENTE_APROVACAO_HUMANA")
            self.assertIn("check_obrigatorio_pendente", ev["motivos_reprovacao"])
            validar_contra_schema(ev, SCHEMA)

        fontes_ego = fontes_caso_feliz()
        fontes_ego["ego"] = {"veredito": "AUSENTE", "commit_avaliado": ""}
        with tempfile.TemporaryDirectory() as tmp:
            arq_fontes = Path(tmp) / "fontes.json"
            arq_saida = Path(tmp) / "evidencia-ego.json"
            arq_fontes.write_text(json.dumps(fontes_ego), encoding="utf-8")
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "evidencia_gate.py"),
                    "--mission-id",
                    "36-t1",
                    "--executor",
                    "antigravity",
                    "--fontes",
                    str(arq_fontes),
                    "--saida",
                    str(arq_saida),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1, msg=proc.stderr or proc.stdout)
            self.assertIn("parecer_ego_pendente", proc.stderr)

    def test_ci_recalcula_evidencia_sem_ledger_entre_runs(self) -> None:
        wf = (ROOT / ".github" / "workflows" / "evidencia.yml").read_text(encoding="utf-8")
        self.assertNotIn("--ledger", wf)
        self.assertNotIn("download-artifact", wf)

        with tempfile.TemporaryDirectory() as tmp:
            arq_fontes = Path(tmp) / "fontes.json"
            arq_fontes.write_text(json.dumps(fontes_caso_feliz()), encoding="utf-8")
            saidas = []
            for idx in (1, 2):
                arq_saida = Path(tmp) / f"evidencia-run-{idx}.json"
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "scripts" / "evidencia_gate.py"),
                        "--mission-id",
                        "36-t1",
                        "--executor",
                        "antigravity",
                        "--fontes",
                        str(arq_fontes),
                        "--saida",
                        str(arq_saida),
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
                ev = json.loads(arq_saida.read_text(encoding="utf-8"))
                self.assertEqual(ev["idempotencia"]["status_operacao"], "sem_ledger")
                self.assertTrue(ev["aprovada"])
                saidas.append(ev)
            self.assertEqual(saidas[0]["status"], saidas[1]["status"])
            self.assertEqual(saidas[0]["github"]["head_sha"], saidas[1]["github"]["head_sha"])

    def test_artefatos_esperados_fora_de_lista_markdown(self) -> None:
        paragrafo = (
            "## Artefatos esperados\n\n"
            "Os entregáveis são `scripts/evidencia_gate.py` e `docs/evidencia.md`.\n"
        )
        nomes_paragrafo = [
            item["nome"]
            for item in evidencia_gate.extrair_artefatos_esperados_de_texto(paragrafo)
        ]
        self.assertEqual(
            nomes_paragrafo,
            ["scripts/evidencia_gate.py", "docs/evidencia.md"],
        )

        bloco = (
            "## Artefatos esperados\n\n"
            "```\n"
            "scripts/evidencia_gate.py\n"
            "scripts/test_evidencia_gate.py\n"
            "```\n"
        )
        nomes_bloco = [
            item["nome"]
            for item in evidencia_gate.extrair_artefatos_esperados_de_texto(bloco)
        ]
        self.assertEqual(
            nomes_bloco,
            ["scripts/evidencia_gate.py", "scripts/test_evidencia_gate.py"],
        )

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                issue_body=paragrafo,
                pr_files=[
                    {
                        "filename": "scripts/evidencia_gate.py",
                        "sha": "abcd1234",
                        "status": "added",
                    },
                    {
                        "filename": "docs/evidencia.md",
                        "sha": "efgh5678",
                        "status": "added",
                    },
                ],
            )
            saida = tmp_path / "ev-paragrafo.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            esperados = [a["nome"] for a in ev["execucao"]["artefatos_esperados"]]
            self.assertEqual(
                esperados,
                ["scripts/evidencia_gate.py", "docs/evidencia.md"],
            )
            self.assertTrue(ev["aprovada"])
            validar_contra_schema(ev, SCHEMA)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                issue_body=bloco,
                pr_files=[
                    {
                        "filename": "scripts/evidencia_gate.py",
                        "sha": "abcd1234",
                        "status": "added",
                    },
                    {
                        "filename": "scripts/test_evidencia_gate.py",
                        "sha": "ijkl9012",
                        "status": "added",
                    },
                ],
            )
            saida = tmp_path / "ev-bloco.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            esperados = [a["nome"] for a in ev["execucao"]["artefatos_esperados"]]
            self.assertEqual(
                esperados,
                ["scripts/evidencia_gate.py", "scripts/test_evidencia_gate.py"],
            )
            self.assertTrue(ev["aprovada"])
            validar_contra_schema(ev, SCHEMA)

    def test_precheck_aceita_quarta_linha_mandante_do_pr_42(self) -> None:
        corpo_pr_42 = (
            "PR Draft para revisão Neo + Ego. Refere-se à #36.\n\n"
            "## Pré-check\n"
            "1. CI: aguardando checks neste head.\n"
            "2. Zero diff em infra/custo fixo: sem mudança em infra, workflows ou custo fixo.\n"
            "3. Testes locais: `python3 -m pytest scripts/` (17 passed), "
            "`scripts/validate_agents.py`, `evals/bracos.py --check`, "
            "`scripts/test_permissoes_mcp.py` (10 testes) e "
            "`scripts/test_adocao_segura.py` (7 testes).\n"
            "4. Mandante (modo só registro): @andrelemos2 (declarado no corpo do PR/issue) | "
            "executor: declarado | credencial: sessão do gh do mandante, escopo declarado, "
            "sem valor | fonte: GitHub prova o autor do commit/PR; executor e escopo são declarados.\n\n"
            f"Avaliação: APROVADA\nCommit avaliado: {HEAD_SHA}\n"
            "Custo fixo: US$ 0/mês\n"
        )
        precheck = evidencia_gate._extrair_precheck(corpo_pr_42)
        self.assertEqual(len(precheck), 4)
        self.assertTrue(precheck[3].startswith("Mandante"))
        self.assertIn("modo só registro", precheck[3])
        self.assertIn("@andrelemos2", precheck[3])

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(tmp_path, pr_body=corpo_pr_42)
            saida = tmp_path / "ev-mandante-42.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertEqual(len(ev["precheck"]), 4)
            self.assertTrue(ev["precheck"][3].startswith("Mandante"))
            self.assertIn("modo só registro", ev["precheck"][3])
            self.assertTrue(ev["aprovada"])
            validar_contra_schema(ev, SCHEMA)

    def test_precheck_le_corpo_real_do_pr_42(self) -> None:
        fixture = ROOT / "scripts" / "fixtures" / "pr-42-body.md"
        corpo = fixture.read_text(encoding="utf-8")
        self.assertIn("## Pré-check", corpo)
        self.assertIn("Mandante (modo só registro)", corpo)

        # Menção anterior ao título não pode desviar a leitura da seção.
        corpo_com_mencao_anterior = (
            "4ª linha do pré-check: formato de exemplo antes do título.\n\n" + corpo
        )
        precheck = evidencia_gate._extrair_precheck(corpo_com_mencao_anterior)
        self.assertEqual(len(precheck), 4)
        self.assertTrue(precheck[0].startswith("CI verde:"))
        self.assertTrue(precheck[1].startswith("Zero diff em infra/custo fixo:"))
        self.assertTrue(precheck[2].startswith("Testes locais:"))
        self.assertTrue(precheck[3].startswith("Mandante"))
        self.assertIn("modo só registro", precheck[3])
        self.assertNotIn("docs/identidade-por-pessoa.md", precheck[0])

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(tmp_path, pr_body=corpo)
            saida = tmp_path / "ev-pr42-real.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertEqual(len(ev["precheck"]), 4)
            self.assertTrue(ev["precheck"][3].startswith("Mandante"))
            self.assertNotIn("precheck_ausente", ev["motivos_reprovacao"])
            validar_contra_schema(ev, SCHEMA)
            # O corpo real do #42 não traz parecer do Ego neste recorte; o
            # importante aqui é o pré-check extraído, não o código de saída.
            self.assertIn(proc.returncode, (0, 1))

    def test_precheck_ausente_quando_secao_nao_existe(self) -> None:
        self.assertEqual(
            evidencia_gate._extrair_precheck(
                "Ref #36\nCusto fixo: US$ 0/mês\n- Escopo ok\n- Risco 3\n"
            ),
            [],
        )
        self.assertEqual(evidencia_gate._extrair_precheck(""), [])
        self.assertEqual(
            evidencia_gate._extrair_precheck("Pré-check:\n- Escopo ok\n- Risco 3\n"),
            [],
        )

        fontes = fontes_caso_feliz()
        fontes["precheck"] = []
        ev = evidencia_gate.avaliar_evidencia("36-t1", "antigravity", fontes)
        self.assertFalse(ev["evidencia_tecnica"]["ok"])
        self.assertIn("precheck_ausente", ev["motivos_reprovacao"])
        validar_contra_schema(ev, SCHEMA)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                pr_body=(
                    "Ref #36\nCusto fixo: US$ 0/mês\n"
                    "Resumo sem seção de pré-check.\n"
                    "- item do diff que não é pré-check\n"
                    f"Avaliação: APROVADA\nCommit avaliado: {HEAD_SHA}\n"
                ),
            )
            saida = tmp_path / "ev-sem-precheck.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 1, msg=proc.stderr or proc.stdout)
            ev_gh = json.loads(saida.read_text(encoding="utf-8"))
            self.assertEqual(ev_gh["precheck"], [])
            self.assertIn("precheck_ausente", ev_gh["motivos_reprovacao"])
            self.assertNotIn("PR lido via GitHub API", ev_gh["precheck"])
            validar_contra_schema(ev_gh, SCHEMA)

    def test_issue_de_autor_none_ignora_corpo_com_artefatos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                issue_author_association="NONE",
                issue_body=(
                    "## Artefatos esperados\n"
                    "- `scripts/evidencia_gate.py`\n"
                ),
            )
            saida = tmp_path / "ev-issue-none-corpo.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 1, msg=proc.stderr or proc.stdout)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertEqual(ev["execucao"]["artefatos_esperados"], [])
            self.assertIsNone(ev["execucao"]["fonte_esperados"])
            self.assertIn("artefatos_esperados_nao_declarados", ev["motivos_reprovacao"])
            validar_contra_schema(ev, SCHEMA)

    def test_issue_de_autor_none_aceita_comentario_owner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                issue_author_association="NONE",
                issue_body=(
                    "## Artefatos esperados\n"
                    "- `docs/nao-deve-valer.md`\n"
                ),
                issue_comments=[
                    {
                        "id": 41,
                        "created_at": "2027-01-02T10:00:00Z",
                        "author_association": "OWNER",
                        "body": "## Artefatos esperados\n- `CHANGELOG.md`\n",
                    },
                    {
                        "id": 42,
                        "created_at": "2027-01-02T11:00:00Z",
                        "author_association": "OWNER",
                        "body": "## Artefatos esperados\n- `scripts/evidencia_gate.py`\n",
                    },
                    {
                        "id": 43,
                        "created_at": "2027-01-02T12:00:00Z",
                        "author_association": "NONE",
                        "body": "## Artefatos esperados\n- `docs/intruso.md`\n",
                    },
                ],
            )
            saida = tmp_path / "ev-issue-none-comentario-owner.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertEqual(
                ev["execucao"]["fonte_esperados"], "issue#36/comentario#42"
            )
            self.assertEqual(
                [item["nome"] for item in ev["execucao"]["artefatos_esperados"]],
                ["scripts/evidencia_gate.py"],
            )
            self.assertTrue(ev["evidencia_tecnica"]["ok"])
            validar_contra_schema(ev, SCHEMA)

    def test_issue_de_autor_none_sem_comentario_confiavel_reprova(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                issue_author_association="NONE",
                issue_body="Issue aberta por autor sem vínculo.",
                issue_comments=[
                    {
                        "id": 77,
                        "created_at": "2027-01-02T11:00:00Z",
                        "author_association": "NONE",
                        "body": "## Artefatos esperados\n- `scripts/evidencia_gate.py`\n",
                    }
                ],
            )
            saida = tmp_path / "ev-issue-none-sem-confiavel.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 1, msg=proc.stderr or proc.stdout)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertIn("artefatos_esperados_nao_declarados", ev["motivos_reprovacao"])
            self.assertIsNone(ev["execucao"]["fonte_esperados"])
            validar_contra_schema(ev, SCHEMA)

    def test_issue_de_autor_owner_aceita_corpo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_gh, chamadas_log = _criar_fake_gh(
                tmp_path,
                issue_author_association="OWNER",
                issue_body="## Artefatos esperados\n- `scripts/evidencia_gate.py`\n",
            )
            saida = tmp_path / "ev-issue-owner-corpo.json"
            proc = self._rodar_github(tmp_path, fake_gh, chamadas_log, saida)
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)
            ev = json.loads(saida.read_text(encoding="utf-8"))
            self.assertEqual(ev["execucao"]["fonte_esperados"], "issue#36")
            self.assertEqual(
                [item["nome"] for item in ev["execucao"]["artefatos_esperados"]],
                ["scripts/evidencia_gate.py"],
            )
            self.assertTrue(ev["evidencia_tecnica"]["ok"])
            validar_contra_schema(ev, SCHEMA)


if __name__ == "__main__":
    unittest.main()
