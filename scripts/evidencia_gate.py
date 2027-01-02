#!/usr/bin/env python3
"""Evidence Gate determinístico por missão (Python 3.9+, biblioteca padrão).

Monta e valida `evidencia-<mission_id>.json` a partir das fontes primárias
(GitHub, Issue da missão, CI, Ego, execução e pacote de revisão do REVIEW.md),
separa `evidencia_tecnica` de `aprovacao_humana` e mantém um ledger JSON
write-ahead idempotente por `mission_id` para retomadas após queda e repetição
de chamadas sem reexecutar operações.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from typing import Any, Callable

SCHEMA_VERSION = "1.0.0"
EXECUTORES_CONHECIDOS = ("antigravity", "codex", "claude", "humano")
ASSOCIACOES_AUTOR_CONFIAVEIS = frozenset({"OWNER", "MEMBER", "COLLABORATOR"})
VEREDITOS_EGO_APROVADOS = ("APROVADA", "APROVADA COM RESSALVAS")
CONCLUSOES_CHECK_PENDENTES = ("in_progress", "queued", "pending", "waiting", "requested")
FASES_LEDGER_VALIDAS = ("intencao", "concluida")
MISSION_ID_RE = re.compile(r"^([1-9][0-9]*)-t([1-9][0-9]*)$")
SHA_RE = re.compile(r"^[0-9a-fA-F]{7,40}$")
SHA_NO_TEXTO_RE = re.compile(r"\b([0-9a-fA-F]{7,40})\b")
CAMPOS_APROVACAO_IGNORADOS = ("approved", "aprovado", "human_approved", "aprovacao_humana")
ISSUE_REF_RE = re.compile(
    r"(?:"
    r"refere-se\s+[àa]"
    r"|fecha(?:r)?"
    r"|resolve(?:r)?"
    r"|closes"
    r"|fixes"
    r"|issue"
    r"|ref"
    r")\s+#([1-9][0-9]*)",
    re.IGNORECASE,
)


def validar_mission_id(mission_id: str) -> tuple[int, int]:
    """Valida `<issue>-t<tentativa>` (ex.: `36-t1`) e devolve `(issue, tentativa)`."""
    if not isinstance(mission_id, str):
        raise ValueError("mission_id deve ser texto no formato '<issue>-t<tentativa>'")
    match = MISSION_ID_RE.fullmatch(mission_id.strip())
    if not match:
        raise ValueError(
            f"mission_id inválido '{mission_id}': use '<issue>-t<tentativa>' (ex.: 36-t1)"
        )
    return int(match.group(1)), int(match.group(2))


def validar_executor(executor: str) -> str:
    """Aceita qualquer executor não vazio (agentes conhecidos e nomes livres)."""
    if not isinstance(executor, str) or not executor.strip():
        exemplos = ", ".join(EXECUTORES_CONHECIDOS)
        raise ValueError(
            f"executor inválido '{executor}': informe um texto não vazio "
            f"(ex.: {exemplos})"
        )
    return executor.strip()


def _autor_confiavel(obj: Any) -> bool:
    """Aceita só issue, comentário ou review de OWNER, MEMBER ou COLLABORATOR."""
    if not isinstance(obj, dict):
        return False
    assoc = str(obj.get("author_association") or "").strip().upper()
    return assoc in ASSOCIACOES_AUTOR_CONFIAVEIS


def _chave_recencia_comentario(comentario: dict[str, Any]) -> tuple[str, int]:
    criado = str(comentario.get("created_at") or "")
    try:
        cid = int(comentario.get("id") or 0)
    except (TypeError, ValueError):
        cid = 0
    return criado, cid


def _artefatos_esperados_da_missao(
    issue_num: int,
    issue_raw: dict[str, Any],
    issue_comments: list[Any],
) -> tuple[list[dict[str, str | None]], str | None]:
    """Lê artefatos esperados só de autor confiável.

    O corpo da issue vale apenas se quem a abriu for OWNER, MEMBER ou
    COLLABORATOR. Caso contrário o corpo é ignorado. Sem declaração no
    corpo confiável, usa o comentário confiável mais recente que tenha a
    seção. Sem fonte confiável, devolve lista vazia.
    """
    if _autor_confiavel(issue_raw):
        do_corpo = extrair_artefatos_esperados_de_texto(str(issue_raw.get("body") or ""))
        if do_corpo:
            return do_corpo, f"issue#{issue_num}"

    escolhido: tuple[tuple[str, int], list[dict[str, str | None]], str] | None = None
    for comentario in issue_comments:
        if not isinstance(comentario, dict) or not comentario.get("body"):
            continue
        if not _autor_confiavel(comentario):
            continue
        extraidos = extrair_artefatos_esperados_de_texto(str(comentario["body"]))
        if not extraidos:
            continue
        cid = comentario.get("id")
        if cid is None or str(cid).strip() == "":
            continue
        chave = _chave_recencia_comentario(comentario)
        fonte = f"issue#{issue_num}/comentario#{cid}"
        if escolhido is None or chave > escolhido[0]:
            escolhido = (chave, extraidos, fonte)
    if escolhido is None:
        return [], None
    return escolhido[1], escolhido[2]


def _extrair_sha_de_texto(texto: str) -> str:
    if not isinstance(texto, str) or not texto.strip():
        return ""
    match = SHA_NO_TEXTO_RE.search(texto)
    return match.group(1) if match else ""


def _shas_equivalentes(avaliado: str, head_sha: str) -> bool:
    a = (avaliado or "").strip().lower()
    b = (head_sha or "").strip().lower()
    if not SHA_RE.fullmatch(a) or not SHA_RE.fullmatch(b):
        return False
    return a == b or a.startswith(b) or b.startswith(a)


def extrair_numero_issue_do_pr(body: str, ref: str = "") -> int | None:
    """Resolve a issue da missão a partir do corpo ou do nome da branch.

    Reconhece verbos em inglês e pt-BR (Fecha, Fechar, Resolve, Refere-se a/à).
    Não usa o número do próprio PR como fallback.
    """
    texto = body or ""
    match = ISSUE_REF_RE.search(texto)
    if match:
        return int(match.group(1))
    match_ref = re.search(r"(?:^|/)([1-9][0-9]*)-", ref or "")
    if match_ref:
        return int(match_ref.group(1))
    return None


def _caminho_ledger_padrao(ledger_path: str | Path | None = None) -> Path:
    if ledger_path is not None:
        return Path(ledger_path)
    env_path = os.environ.get("EVIDENCIA_LEDGER")
    if env_path:
        return Path(env_path)
    return Path(tempfile.gettempdir()) / "estudio-evidencia-ledger.json"


def carregar_ledger(ledger_path: str | Path | None = None) -> dict[str, Any]:
    """Lê o ledger JSON ou devolve estrutura vazia caso ainda não exista."""
    path = _caminho_ledger_padrao(ledger_path)
    if not path.exists():
        return {"missoes": {}}
    dados = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(dados, dict) or not isinstance(dados.get("missoes"), dict):
        raise ValueError(f"ledger inválido em {path}")
    return dados


def _gravar_json_atomico(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    conteudo = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(conteudo)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def _fase_registro_operacao(registro: Any) -> str | None:
    if not isinstance(registro, dict):
        return None
    fase = registro.get("fase")
    if fase in FASES_LEDGER_VALIDAS:
        return str(fase)
    if "registrada_em" in registro or "concluida_em" in registro:
        return "concluida"
    return None


def _garantir_entrada_missao(
    ledger: dict[str, Any], mission_id: str, issue: int, tentativa: int
) -> dict[str, Any]:
    missoes = ledger.setdefault("missoes", {})
    missao = missoes.setdefault(
        mission_id,
        {"issue": issue, "tentativa": tentativa, "operacoes": {}},
    )
    operacoes = missao.setdefault("operacoes", {})
    if not isinstance(operacoes, dict):
        missao["operacoes"] = {}
    return missao["operacoes"]


def registrar_operacao(
    mission_id: str,
    chave: str,
    ledger_path: str | Path | None = None,
    operacao: Callable[[], Any] | None = None,
    *,
    ja_ocorreu: Callable[[], bool] | None = None,
    fase: str | None = None,
) -> str:
    """Registra operação idempotente por `mission_id` em modo write-ahead.

    Grava `"intencao"` antes de executar `operacao` e marca `"concluida"` após a
    execução:
    - Primeira conclusão completa: devolve `"executada"`.
    - Chave já `"concluida"`: devolve `"ja_registrada"` sem executar.
    - Chave em `"intencao"` (queda entre intenção e conclusão): NÃO repete a
      operação e devolve `"intencao_pendente"`, salvo quando `ja_ocorreu` for
      informado (`True` => marca `"concluida"` sem executar e devolve
      `"ja_registrada"`; `False` => executa, marca `"concluida"` e devolve
      `"executada"`).
    - Com `fase="intencao"` ou `fase="concluida"`, controla as etapas
      separadamente (ex.: uso via CLI antes e depois de comando externo).
    """
    issue, tentativa = validar_mission_id(mission_id)
    mission_limpo = mission_id.strip()
    if not isinstance(chave, str) or not chave.strip():
        raise ValueError("chave idempotente não pode ser vazia")
    if fase is not None and fase not in FASES_LEDGER_VALIDAS:
        raise ValueError(f"fase inválida '{fase}': esperado intencao ou concluida")

    chave_limpa = chave.strip()
    path = _caminho_ledger_padrao(ledger_path)
    ledger = carregar_ledger(path)
    operacoes = _garantir_entrada_missao(ledger, mission_limpo, issue, tentativa)
    registro_atual = operacoes.get(chave_limpa)
    fase_atual = _fase_registro_operacao(registro_atual)

    if fase == "intencao":
        if fase_atual == "concluida":
            return "ja_registrada"
        if fase_atual == "intencao":
            return "intencao_pendente"
        agora = datetime.now(timezone.utc).isoformat()
        operacoes[chave_limpa] = {
            "fase": "intencao",
            "intencao_em": agora,
        }
        _gravar_json_atomico(path, ledger)
        return "intencao"

    if fase == "concluida":
        if fase_atual == "concluida":
            return "ja_registrada"
        agora = datetime.now(timezone.utc).isoformat()
        intencao_em = (
            registro_atual.get("intencao_em", agora)
            if isinstance(registro_atual, dict)
            else agora
        )
        operacoes[chave_limpa] = {
            "fase": "concluida",
            "intencao_em": intencao_em,
            "concluida_em": agora,
            "registrada_em": agora,
        }
        _gravar_json_atomico(path, ledger)
        return "concluida"

    # Fluxo padrão write-ahead: intenção -> execução -> conclusão.
    if fase_atual == "concluida":
        return "ja_registrada"

    if fase_atual == "intencao":
        if ja_ocorreu is None:
            return "intencao_pendente"
        if bool(ja_ocorreu()):
            agora = datetime.now(timezone.utc).isoformat()
            intencao_em = (
                registro_atual.get("intencao_em", agora)
                if isinstance(registro_atual, dict)
                else agora
            )
            operacoes[chave_limpa] = {
                "fase": "concluida",
                "intencao_em": intencao_em,
                "concluida_em": agora,
                "registrada_em": agora,
            }
            _gravar_json_atomico(path, ledger)
            return "ja_registrada"
        intencao_em = (
            registro_atual.get("intencao_em")
            if isinstance(registro_atual, dict)
            and isinstance(registro_atual.get("intencao_em"), str)
            else datetime.now(timezone.utc).isoformat()
        )
    else:
        intencao_em = datetime.now(timezone.utc).isoformat()
        operacoes[chave_limpa] = {
            "fase": "intencao",
            "intencao_em": intencao_em,
        }
        _gravar_json_atomico(path, ledger)

    if operacao is not None:
        operacao()

    # Recarrega o ledger antes de marcar concluída para não sobrescrever outras chaves
    # eventualmente registradas durante `operacao()`.
    ledger_pos = carregar_ledger(path)
    operacoes_pos = _garantir_entrada_missao(ledger_pos, mission_limpo, issue, tentativa)
    agora_fim = datetime.now(timezone.utc).isoformat()
    operacoes_pos[chave_limpa] = {
        "fase": "concluida",
        "intencao_em": intencao_em,
        "concluida_em": agora_fim,
        "registrada_em": agora_fim,
    }
    _gravar_json_atomico(path, ledger_pos)
    return "executada"


def operacoes_concluidas(
    mission_id: str, ledger_path: str | Path | None = None
) -> list[str]:
    """Lista apenas as chaves de operações em fase `concluida` para `mission_id`."""
    validar_mission_id(mission_id)
    ledger = carregar_ledger(ledger_path)
    missao = ledger.get("missoes", {}).get(mission_id.strip(), {})
    ops = missao.get("operacoes", {})
    if not isinstance(ops, dict):
        return []
    return [
        chave
        for chave, reg in ops.items()
        if _fase_registro_operacao(reg) == "concluida"
    ]


def _coletar_campos_aprovacao_ignorados(fontes: dict[str, Any]) -> list[str]:
    achados: list[str] = []
    for chave in CAMPOS_APROVACAO_IGNORADOS:
        if chave in fontes:
            achados.append(chave)
    github = fontes.get("github")
    if isinstance(github, dict):
        for chave in CAMPOS_APROVACAO_IGNORADOS:
            if chave in github:
                achados.append(f"github.{chave}")
        merge = github.get("merge")
        if isinstance(merge, dict):
            for chave in CAMPOS_APROVACAO_IGNORADOS:
                if chave in merge:
                    achados.append(f"github.merge.{chave}")
    return achados


def _normalizar_precheck(precheck: Any) -> list[str]:
    if isinstance(precheck, str):
        return [ln.strip() for ln in precheck.splitlines() if ln.strip()]
    if isinstance(precheck, list) and all(isinstance(x, str) for x in precheck):
        return [x.strip() for x in precheck if x.strip()]
    return []


def _normalizar_esperados(esperados_raw: Any) -> tuple[list[dict[str, str | None]], bool]:
    if not isinstance(esperados_raw, list):
        return [], False
    normalizados: list[dict[str, str | None]] = []
    for item in esperados_raw:
        if isinstance(item, str) and item.strip():
            normalizados.append({"nome": item.strip(), "sha": None})
        elif isinstance(item, dict):
            nome = item.get("nome")
            sha = item.get("sha")
            if not isinstance(nome, str) or not nome.strip():
                return [], False
            if sha is not None and (not isinstance(sha, str) or not sha.strip()):
                return [], False
            normalizados.append(
                {"nome": nome.strip(), "sha": sha.strip() if isinstance(sha, str) else None}
            )
        else:
            return [], False
    return normalizados, True


def _normalizar_produzidos(produzidos_raw: Any) -> tuple[list[dict[str, str]], bool]:
    if not isinstance(produzidos_raw, list):
        return [], False
    normalizados: list[dict[str, str]] = []
    for item in produzidos_raw:
        if not isinstance(item, dict):
            return [], False
        nome = item.get("nome")
        sha = item.get("sha")
        if not isinstance(nome, str) or not nome.strip():
            return [], False
        if not isinstance(sha, str) or not sha.strip():
            return [], False
        normalizados.append({"nome": nome.strip(), "sha": sha.strip()})
    return normalizados, True


def _parece_caminho_artefato(nome: str) -> bool:
    candidato = (nome or "").strip().strip("`").strip()
    if not candidato or " " in candidato or candidato.startswith(("http://", "https://")):
        return False
    return "/" in candidato or bool(re.search(r"\.[A-Za-z0-9]{1,8}$", candidato))


def _artefatos_de_trecho_livre(trecho: str) -> list[dict[str, str | None]]:
    """Lê caminhos em crases, linhas soltas ou bloco de código sem lista Markdown."""
    itens: list[dict[str, str | None]] = []
    vistos: set[str] = set()

    def _guardar(nome: str) -> None:
        limpo = nome.strip().strip("`").strip().rstrip(".,;:")
        if not limpo or limpo in vistos or not _parece_caminho_artefato(limpo):
            return
        vistos.add(limpo)
        itens.append({"nome": limpo, "sha": None})

    for crase in re.findall(r"`([^`]+)`", trecho):
        _guardar(crase)
    for linha in trecho.splitlines():
        bruto = linha.strip()
        if not bruto or bruto.startswith(("```", "<!--", "#")):
            continue
        m_item = re.match(r"^(?:[-*+]|[0-9]+[.)])\s+(?:\[[ xX]\]\s+)?(.+)$", bruto)
        if m_item:
            bruto = m_item.group(1).strip()
        _guardar(bruto.split()[0] if bruto else "")
    return itens


def extrair_artefatos_esperados_de_texto(texto: str) -> list[dict[str, str | None]]:
    """Extrai artefatos esperados declarados em seção Markdown ou bloco JSON.

    Aceita:
    1. Seção `## Artefatos esperados` com itens de lista (`-`, `*`, `+`, `1.`),
       com ou sem crases;
    2. Na mesma seção, parágrafo com caminhos em code spans e bloco de código
       com um caminho por linha;
    3. Bloco JSON cercado (```json ... ```) contendo `"artefatos_esperados"`;
    4. Documento JSON puro (objeto com `"artefatos_esperados"` ou lista).
    """
    if not isinstance(texto, str) or not texto.strip():
        return []

    encontrados: list[dict[str, str | None]] = []
    indice_por_nome: dict[str, int] = {}

    def _adicionar(itens: list[dict[str, str | None]]) -> None:
        for item in itens:
            nome = item.get("nome")
            sha = item.get("sha")
            if not isinstance(nome, str) or not nome.strip():
                continue
            nome_limpo = nome.strip()
            if nome_limpo in indice_por_nome:
                idx = indice_por_nome[nome_limpo]
                if encontrados[idx]["sha"] is None and isinstance(sha, str):
                    encontrados[idx]["sha"] = sha
            else:
                indice_por_nome[nome_limpo] = len(encontrados)
                encontrados.append({"nome": nome_limpo, "sha": sha})

    # 1. Documento JSON puro (útil para --manifesto JSON).
    bruto = texto.strip()
    if bruto.startswith(("{", "[")):
        try:
            doc_json = json.loads(bruto)
        except json.JSONDecodeError:
            doc_json = None
        if isinstance(doc_json, dict) and "artefatos_esperados" in doc_json:
            norm, ok = _normalizar_esperados(doc_json.get("artefatos_esperados"))
            if ok:
                _adicionar(norm)
                return encontrados
        elif isinstance(doc_json, list):
            norm, ok = _normalizar_esperados(doc_json)
            if ok:
                _adicionar(norm)
                return encontrados

    # 2. Blocos JSON cercados com chave "artefatos_esperados".
    for bloco in re.findall(r"```(?:json)?\s*\r?\n(.*?)\r?\n```", texto, re.S | re.I):
        try:
            dados = json.loads(bloco.strip())
        except json.JSONDecodeError:
            continue
        if isinstance(dados, dict) and "artefatos_esperados" in dados:
            norm, ok = _normalizar_esperados(dados.get("artefatos_esperados"))
            if ok:
                _adicionar(norm)

    # 3. Seção Markdown "## Artefatos esperados".
    padrao_secao = re.compile(
        r"^(#{1,6})\s+Artefatos\s+esperados\s*:?\s*$",
        re.IGNORECASE | re.MULTILINE,
    )
    for match in padrao_secao.finditer(texto):
        nivel = len(match.group(1))
        restante = texto[match.end() :]
        prox_titulo = re.search(
            rf"^#{{1,{nivel}}}\s+\S",
            restante,
            re.MULTILINE,
        )
        corpo_secao = restante[: prox_titulo.start()] if prox_titulo else restante

        em_bloco_codigo = False
        bloco_atual: list[str] = []
        for linha in corpo_secao.splitlines():
            if linha.strip().startswith("```"):
                if em_bloco_codigo:
                    conteudo_bloco = "\n".join(bloco_atual).strip()
                    if conteudo_bloco and not conteudo_bloco.lstrip().startswith(("{", "[")):
                        _adicionar(_artefatos_de_trecho_livre(conteudo_bloco))
                    bloco_atual = []
                    em_bloco_codigo = False
                else:
                    em_bloco_codigo = True
                    bloco_atual = []
                continue
            if em_bloco_codigo:
                bloco_atual.append(linha)
                continue
            if "`" in linha:
                _adicionar(_artefatos_de_trecho_livre(linha))
            m_item = re.match(
                r"^\s*(?:[-*+]|[0-9]+[.)])\s+(?:\[[ xX]\]\s+)?(.+?)\s*$",
                linha,
            )
            if not m_item:
                continue
            conteudo = m_item.group(1).strip()
            if not conteudo or conteudo.startswith("<!--"):
                continue
            if conteudo.startswith("`"):
                m_crase = re.match(r"^`([^`]+)`(?:\s*(?:[-—:(\[]|$).*)?$", conteudo)
                if m_crase and m_crase.group(1).strip():
                    _adicionar([{"nome": m_crase.group(1).strip(), "sha": None}])
                continue
            m_link = re.match(r"^\[([^\]]+)\]\([^)]+\)", conteudo)
            if m_link and m_link.group(1).strip():
                conteudo = m_link.group(1).strip()
            caminho = re.split(r"\s+(?:—|--)\s+", conteudo, maxsplit=1)[0].strip()
            if " " in caminho:
                primeiro = caminho.split()[0].strip(".,;:")
                if "/" in primeiro or "." in primeiro:
                    caminho = primeiro
            caminho = caminho.strip("`").strip()
            if caminho:
                _adicionar([{"nome": caminho, "sha": None}])

    return encontrados


def carregar_manifesto_esperados(caminho: str | Path) -> list[dict[str, str | None]]:
    """Lê manifesto local (JSON ou Markdown) com artefatos esperados."""
    path = Path(caminho)
    conteudo = path.read_text(encoding="utf-8")
    return extrair_artefatos_esperados_de_texto(conteudo)


def avaliar_evidencia(
    mission_id: str,
    executor: str,
    fontes: dict[str, Any],
    *,
    ledger_path: str | Path | None = None,
    chave_operacao: str | None = None,
) -> dict[str, Any]:
    """Avalia deterministicamente as fontes e monta o dicionário da evidência."""
    issue, tentativa = validar_mission_id(mission_id)
    executor_limpo = validar_executor(executor)
    if not isinstance(fontes, dict):
        raise ValueError("fontes deve ser um objeto JSON")

    motivos_tecnicos: list[str] = []
    pendencias_tecnicas: list[str] = []

    def reprovar_tecnico(codigo: str) -> None:
        if codigo not in motivos_tecnicos:
            motivos_tecnicos.append(codigo)

    def registrar_pendencia(codigo: str) -> None:
        if codigo not in pendencias_tecnicas:
            pendencias_tecnicas.append(codigo)

    campos_ignorados = _coletar_campos_aprovacao_ignorados(fontes)

    # 1. GitHub: PR, head_sha, reviews e merge
    gh_in = fontes.get("github") if isinstance(fontes.get("github"), dict) else {}
    pr_raw = gh_in.get("pr")
    pr_num = (
        pr_raw
        if isinstance(pr_raw, int) and not isinstance(pr_raw, bool) and pr_raw > 0
        else 0
    )
    if pr_num <= 0:
        reprovar_tecnico("github_pr_invalido")

    head_sha = str(gh_in.get("head_sha") or "").strip()
    if not SHA_RE.fullmatch(head_sha):
        reprovar_tecnico("github_head_sha_invalido")

    reviews_in = gh_in.get("reviews") if isinstance(gh_in.get("reviews"), list) else []
    reviews_norm: list[dict[str, str]] = []
    estado_por_humano: dict[str, str] = {}
    for item in reviews_in:
        if not isinstance(item, dict):
            continue
        autor = str(item.get("autor") or "").strip()
        tipo_autor = str(item.get("tipo_autor") or "").strip()
        estado = str(item.get("estado") or "").strip().upper()
        if not autor or not tipo_autor or not estado:
            continue
        assoc = str(item.get("author_association") or "").strip()
        if assoc and assoc.upper() not in ASSOCIACOES_AUTOR_CONFIAVEIS:
            continue
        reviews_norm.append(
            {"autor": autor, "tipo_autor": tipo_autor, "estado": estado}
        )
        eh_humano = tipo_autor == "User" and not autor.lower().endswith("[bot]")
        if eh_humano:
            if estado == "APPROVED":
                estado_por_humano[autor] = "APPROVED"
            elif estado in ("CHANGES_REQUESTED", "DISMISSED"):
                estado_por_humano[autor] = estado

    aprovadores_review = sorted(
        autor for autor, est in estado_por_humano.items() if est == "APPROVED"
    )
    bloqueios_review = sorted(
        autor for autor, est in estado_por_humano.items() if est == "CHANGES_REQUESTED"
    )
    aprovado_por_review = bool(aprovadores_review) and not bloqueios_review

    merge_in = gh_in.get("merge") if isinstance(gh_in.get("merge"), dict) else {}
    merge_feito = merge_in.get("feito") is True
    merge_por_raw = merge_in.get("por")
    merge_por = (
        str(merge_por_raw).strip()
        if isinstance(merge_por_raw, str) and merge_por_raw.strip()
        else None
    )
    merge_tipo_raw = merge_in.get("tipo_autor")
    merge_tipo = (
        str(merge_tipo_raw).strip()
        if isinstance(merge_tipo_raw, str) and merge_tipo_raw.strip()
        else None
    )
    aprovado_por_merge = (
        merge_feito
        and merge_tipo == "User"
        and merge_por is not None
        and not merge_por.lower().endswith("[bot]")
        and not bloqueios_review
    )

    aprovacao_humana_ok = aprovado_por_review or aprovado_por_merge
    fonte_aprovacao: str | None = None
    aprovadores_finais = list(aprovadores_review)
    if aprovado_por_review:
        fonte_aprovacao = "review"
    elif aprovado_por_merge and merge_por is not None:
        fonte_aprovacao = "merge"
        aprovadores_finais = [merge_por]

    if merge_feito and not aprovacao_humana_ok:
        reprovar_tecnico("merge_sem_aprovacao_humana")

    if aprovacao_humana_ok:
        estado_aprovacao = "aprovada"
    elif merge_feito or bloqueios_review:
        estado_aprovacao = "bloqueada"
    else:
        estado_aprovacao = "pendente"

    # 2. CI: run_id, head_sha e checks obrigatórios
    ci_in = fontes.get("ci") if isinstance(fontes.get("ci"), dict) else {}
    run_id_raw = ci_in.get("run_id")
    if isinstance(run_id_raw, int) and not isinstance(run_id_raw, bool) and run_id_raw > 0:
        run_id: int | str = run_id_raw
    elif isinstance(run_id_raw, str) and run_id_raw.strip():
        run_id = run_id_raw.strip()
    else:
        run_id = 0
        reprovar_tecnico("ci_run_id_invalido")

    ci_head_sha = str(ci_in.get("head_sha") or "").strip()
    sha_compativel = (
        bool(head_sha)
        and SHA_RE.fullmatch(head_sha) is not None
        and ci_head_sha == head_sha
    )
    if not sha_compativel:
        reprovar_tecnico("sha_divergente")

    checks_in = ci_in.get("checks")
    checks_norm: list[dict[str, Any]] = []
    checks_obrigatorios_falhos: list[str] = []
    checks_obrigatorios_pendentes: list[str] = []
    ha_check_invalido = False
    if not isinstance(checks_in, list) or len(checks_in) == 0:
        reprovar_tecnico("ci_sem_checks")
    else:
        for chk in checks_in:
            if not isinstance(chk, dict):
                ha_check_invalido = True
                reprovar_tecnico("ci_check_invalido")
                continue
            nome = str(chk.get("nome") or "").strip()
            conclusao_raw = chk.get("conclusao")
            conclusao = (
                str(conclusao_raw).strip().lower()
                if conclusao_raw is not None
                else "pending"
            ) or "pending"
            obrigatorio = bool(chk.get("obrigatorio"))
            if not nome:
                ha_check_invalido = True
                reprovar_tecnico("ci_check_invalido")
                continue
            if nome.lower() == "evidencia":
                continue
            checks_norm.append(
                {"nome": nome, "conclusao": conclusao, "obrigatorio": obrigatorio}
            )
            if obrigatorio and conclusao != "success":
                if conclusao in CONCLUSOES_CHECK_PENDENTES:
                    checks_obrigatorios_pendentes.append(nome)
                else:
                    checks_obrigatorios_falhos.append(nome)
        if not checks_norm and not ha_check_invalido:
            reprovar_tecnico("ci_sem_checks")

    obrigatorios_ok = (
        len(checks_norm) > 0
        and len(checks_obrigatorios_falhos) == 0
        and len(checks_obrigatorios_pendentes) == 0
    )
    if checks_obrigatorios_falhos:
        reprovar_tecnico("check_obrigatorio_falhando")
    if checks_obrigatorios_pendentes:
        registrar_pendencia("check_obrigatorio_pendente")

    # 3. Ego: veredito e commit_avaliado
    ego_in = fontes.get("ego") if isinstance(fontes.get("ego"), dict) else {}
    ego_veredito = str(ego_in.get("veredito") or "").strip().upper()
    ego_commit_bruto = str(ego_in.get("commit_avaliado") or "").strip()
    ego_commit = _extrair_sha_de_texto(ego_commit_bruto) or ego_commit_bruto
    if not ego_veredito or ego_veredito == "AUSENTE":
        ego_veredito_ok = False
        ego_commit_ok = False
        registrar_pendencia("parecer_ego_pendente")
    else:
        ego_veredito_ok = ego_veredito in VEREDITOS_EGO_APROVADOS
        if not ego_veredito_ok:
            reprovar_tecnico("ego_reprovado")
        if not ego_commit:
            ego_commit_ok = False
            reprovar_tecnico("ego_commit_ausente")
        elif not _shas_equivalentes(ego_commit, head_sha):
            ego_commit_ok = False
            reprovar_tecnico("ego_commit_divergente")
        else:
            ego_commit_ok = True

    # 4. Execução e integridade dos artefatos (nunca assume exit_code 0 quando ausente)
    exec_in = fontes.get("execucao") if isinstance(fontes.get("execucao"), dict) else {}
    exec_em_andamento = bool(exec_in.get("em_andamento"))
    exit_code_ausente = "exit_code" not in exec_in or exec_in.get("exit_code") is None
    exit_code: int | None
    if exit_code_ausente:
        exit_code = None
        if exec_em_andamento:
            registrar_pendencia("execucao_em_andamento")
        else:
            reprovar_tecnico("execucao_exit_code_ausente")
    else:
        exit_code_raw = exec_in.get("exit_code")
        if isinstance(exit_code_raw, int) and not isinstance(exit_code_raw, bool):
            exit_code = exit_code_raw
            if exit_code != 0:
                reprovar_tecnico("execucao_falhou")
        else:
            exit_code = None
            reprovar_tecnico("execucao_exit_code_invalido")

    fonte_esperados_raw = exec_in.get("fonte_esperados")
    esperados_norm, esperados_validos = _normalizar_esperados(
        exec_in.get("artefatos_esperados")
    )
    esperados_declarados = esperados_validos and len(esperados_norm) > 0

    if isinstance(fonte_esperados_raw, str) and fonte_esperados_raw.strip():
        fonte_esperados: str | None = fonte_esperados_raw.strip()
    elif esperados_declarados:
        fonte_esperados = "fontes"
    else:
        fonte_esperados = None

    produzidos_norm, produzidos_validos = _normalizar_produzidos(
        exec_in.get("artefatos_produzidos")
    )
    produzidos_map = {item["nome"]: item["sha"] for item in produzidos_norm}

    artefatos_ausentes: list[str] = []
    artefatos_sha_divergente: list[str] = []

    if not esperados_declarados:
        reprovar_tecnico("artefatos_esperados_nao_declarados")

    if not produzidos_validos:
        reprovar_tecnico("execucao_sem_artefato")

    for esp in esperados_norm:
        nome_esp = esp["nome"]
        sha_esp = esp["sha"]
        if not isinstance(nome_esp, str):
            continue
        if nome_esp not in produzidos_map:
            artefatos_ausentes.append(nome_esp)
        elif sha_esp is not None and produzidos_map[nome_esp] != sha_esp:
            artefatos_sha_divergente.append(nome_esp)

    sem_artefato_produzido = (
        not produzidos_validos
        or (esperados_declarados and len(produzidos_norm) == 0)
        or len(artefatos_ausentes) > 0
        or len(artefatos_sha_divergente) > 0
    )

    if sem_artefato_produzido:
        reprovar_tecnico("execucao_sem_artefato")
    if artefatos_sha_divergente:
        reprovar_tecnico("artefato_sha_divergente")

    exec_pendente = exit_code_ausente and exec_em_andamento
    exec_ok = (
        exit_code == 0
        and esperados_declarados
        and not sem_artefato_produzido
    )
    if exec_ok:
        exec_status = "OK"
        exec_detalhe = "artefatos verificados"
    elif exec_pendente and esperados_declarados and not sem_artefato_produzido:
        exec_status = "OK"
        exec_detalhe = "execução em andamento"
    elif not esperados_declarados:
        exec_status = "FALHA"
        exec_detalhe = "artefatos esperados não declarados"
    elif sem_artefato_produzido:
        exec_status = "FALHA"
        exec_detalhe = "execução sem artefato esperado ou com sha divergente"
    elif exit_code is None:
        exec_status = "FALHA"
        exec_detalhe = "exit_code ausente ou inválido"
    else:
        exec_status = "FALHA"
        exec_detalhe = f"exit_code={exit_code}"

    # 5. Pacote base do REVIEW.md
    diff_resumo_raw = fontes.get("diff_resumo")
    diff_resumo = diff_resumo_raw.strip() if isinstance(diff_resumo_raw, str) else ""
    if not diff_resumo:
        reprovar_tecnico("diff_resumo_ausente")

    custo_raw = fontes.get("custo_fixo_mensal_usd")
    custo_fixo: int | float | None
    if custo_raw is None or (isinstance(custo_raw, str) and not custo_raw.strip()):
        custo_fixo = None
        reprovar_tecnico("custo_fixo_ausente")
    elif (
        isinstance(custo_raw, (int, float))
        and not isinstance(custo_raw, bool)
        and custo_raw >= 0
    ):
        custo_fixo = custo_raw
    else:
        custo_fixo = None
        reprovar_tecnico("custo_fixo_invalido")

    precheck_linhas = _normalizar_precheck(fontes.get("precheck"))
    if not precheck_linhas:
        reprovar_tecnico("precheck_ausente")

    # 6. Ledger idempotente opcional
    chave_efetiva = (chave_operacao or f"evidencia:{head_sha or 'sem-sha'}").strip()
    if ledger_path is not None:
        status_op = registrar_operacao(mission_id, chave_efetiva, ledger_path=ledger_path)
        concluidas = operacoes_concluidas(mission_id, ledger_path=ledger_path)
    else:
        status_op = "sem_ledger"
        concluidas = []

    evidencia_tecnica_ok = len(motivos_tecnicos) == 0
    motivos_falha = list(motivos_tecnicos)
    if estado_aprovacao == "bloqueada" and "merge_sem_aprovacao_humana" not in motivos_falha:
        motivos_falha.append("aprovacao_humana_bloqueada")

    motivos_gerais = motivos_falha if motivos_falha else list(pendencias_tecnicas)

    aprovada = (
        evidencia_tecnica_ok
        and not pendencias_tecnicas
        and estado_aprovacao == "aprovada"
    )
    if aprovada:
        status_geral = "APROVADA"
    elif evidencia_tecnica_ok and (
        estado_aprovacao == "pendente"
        or (pendencias_tecnicas and estado_aprovacao != "bloqueada")
    ):
        status_geral = "PENDENTE_APROVACAO_HUMANA"
    else:
        status_geral = "REPROVADA"

    return {
        "schema_version": SCHEMA_VERSION,
        "mission_id": mission_id.strip(),
        "issue": issue,
        "tentativa": tentativa,
        "executor": executor_limpo,
        "aprovada": aprovada,
        "status": status_geral,
        "motivos_reprovacao": motivos_gerais,
        "evidencia_tecnica": {
            "ok": evidencia_tecnica_ok,
            "status": "ok" if evidencia_tecnica_ok else "falha",
            "motivos": motivos_tecnicos,
        },
        "github": {
            "pr": pr_num,
            "head_sha": head_sha,
            "reviews": reviews_norm,
            "merge": {
                "feito": merge_feito,
                "por": merge_por,
                "tipo_autor": merge_tipo,
            },
        },
        "aprovacao_humana": {
            "estado": estado_aprovacao,
            "aprovado": aprovacao_humana_ok,
            "fonte": fonte_aprovacao,
            "aprovadores": aprovadores_finais,
            "bloqueadores": bloqueios_review,
            "campos_ignorados": campos_ignorados,
        },
        "ci": {
            "run_id": run_id,
            "head_sha": ci_head_sha,
            "sha_compativel": sha_compativel,
            "obrigatorios_ok": obrigatorios_ok,
            "checks_obrigatorios_falhos": checks_obrigatorios_falhos,
            "checks": checks_norm,
        },
        "ego": {
            "veredito": ego_veredito,
            "commit_avaliado": ego_commit,
            "commit_compativel": ego_commit_ok,
            "aprovado": ego_veredito_ok and ego_commit_ok,
        },
        "execucao": {
            "exit_code": exit_code,
            "status": exec_status,
            "detalhe": exec_detalhe,
            "fonte_esperados": fonte_esperados,
            "artefatos_esperados": esperados_norm,
            "artefatos_produzidos": produzidos_norm,
            "artefatos_ausentes": artefatos_ausentes,
            "artefatos_sha_divergente": artefatos_sha_divergente,
        },
        "diff_resumo": diff_resumo,
        "custo_fixo_mensal_usd": custo_fixo,
        "precheck": precheck_linhas,
        "idempotencia": {
            "chave_operacao": chave_efetiva,
            "status_operacao": status_op,
            "operacoes_concluidas": concluidas,
        },
    }


def _gh_bin() -> str:
    env_bin = os.environ.get("GH_BIN")
    if env_bin:
        return env_bin
    local_gh = Path.home() / ".local" / "bin" / "gh"
    if local_gh.exists():
        return str(local_gh)
    return "gh"


def _gh_api_get(endpoint: str) -> Any:
    """Executa chamada estritamente de leitura (`--method GET`) via `gh api`."""
    cmd = [_gh_bin(), "api", "--method", "GET", endpoint]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=30)
    if proc.returncode != 0:
        detalhe = proc.stderr.strip() or proc.stdout.strip() or f"exit {proc.returncode}"
        raise RuntimeError(f"falha em gh api GET {endpoint}: {detalhe}")
    return json.loads(proc.stdout)


def _endpoint_paginado(endpoint: str, pagina: int, per_page: int = 100) -> str:
    base = endpoint.split("?", 1)[0]
    query = endpoint.split("?", 1)[1] if "?" in endpoint else ""
    partes = [
        p
        for p in query.split("&")
        if p and not p.startswith("per_page=") and not p.startswith("page=")
    ]
    partes.append(f"per_page={per_page}")
    partes.append(f"page={pagina}")
    return f"{base}?{'&'.join(partes)}"


def _gh_api_get_lista(endpoint: str, chave: str | None = None) -> list[Any]:
    """Lê todas as páginas de um endpoint de lista da API do GitHub."""
    itens: list[Any] = []
    pagina = 1
    while pagina <= 20:
        payload = _gh_api_get(_endpoint_paginado(endpoint, pagina))
        if chave:
            brutos = payload.get(chave, []) if isinstance(payload, dict) else []
        else:
            brutos = payload if isinstance(payload, list) else []
        if not isinstance(brutos, list) or not brutos:
            break
        itens.extend(brutos)
        if len(brutos) < 100:
            break
        pagina += 1
    return itens


def _descobrir_repo(repo: str | None) -> str:
    if repo and repo.strip():
        return repo.strip()
    env_repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    if env_repo:
        return env_repo
    proc = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        capture_output=True,
        text=True,
        check=False,
        timeout=5,
    )
    if proc.returncode == 0:
        m = re.search(r"github\.com[:/]([^/]+/[^/\s]+?)(?:\.git)?$", proc.stdout.strip())
        if m:
            return m.group(1)
    raise ValueError("informe --repo OWNER/REPO ou defina GITHUB_REPOSITORY")


def _extrair_ego_de_textos(textos: list[str]) -> dict[str, str]:
    veredito_re = re.compile(
        r"Avalia[çc][ãa]o(?:\s*\([^)]*\))?\s*:\s*(APROVADA COM RESSALVAS|APROVADA|REPROVADA)",
        re.IGNORECASE,
    )
    commit_re = re.compile(
        r"Commit avaliado\s*:\s*`?([0-9a-fA-F]{7,40})`?"
        r"|no commit\s+`?([0-9a-fA-F]{7,40})`?",
        re.IGNORECASE,
    )
    for texto in reversed(textos):
        if not texto:
            continue
        m_ver = veredito_re.search(texto)
        m_sha = commit_re.search(texto)
        if m_ver:
            commit_val = ""
            if m_sha:
                commit_val = (m_sha.group(1) or m_sha.group(2) or "").strip()
            return {
                "veredito": m_ver.group(1).strip().upper(),
                "commit_avaliado": commit_val,
            }
    return {"veredito": "AUSENTE", "commit_avaliado": ""}


def _extrair_custo_fixo(texto: str) -> float | None:
    m = re.search(r"US\$\s*([0-9]+(?:[.,][0-9]+)?)\s*/\s*m[êe]s", texto or "", re.IGNORECASE)
    if not m:
        return None
    return float(m.group(1).replace(",", "."))


def _extrair_precheck(texto: str) -> list[str]:
    """Lê as linhas da seção Markdown de pré-check.

    A busca ancora no título (`## Pré-check` e equivalentes), não na primeira
    menção da palavra no corpo. Sem essa seção, devolve lista vazia para o
    gate reprovar com `precheck_ausente`.
    """
    if not isinstance(texto, str) or not texto.strip():
        return []
    padrao = re.compile(
        r"^(#{1,6})\s*Pr[eé]-check\b.*$",
        re.IGNORECASE | re.MULTILINE,
    )
    match = padrao.search(texto)
    if not match:
        return []
    nivel = len(match.group(1))
    restante = texto[match.end() :]
    prox_titulo = re.search(rf"^#{{1,{nivel}}}\s+\S", restante, re.MULTILINE)
    corpo = restante[: prox_titulo.start()] if prox_titulo else restante
    linhas: list[str] = []
    for ln in corpo.splitlines():
        m_item = re.match(
            r"^\s*(?:[-*+]|[0-9]+[.)])\s+(?:\[[ xX]\]\s+)?(.+?)\s*$",
            ln,
        )
        if not m_item:
            continue
        conteudo = m_item.group(1).strip()
        if conteudo and not conteudo.startswith("<!--"):
            linhas.append(conteudo)
    return linhas


def _exit_code_de_execucao_ci(run_obj: dict[str, Any] | None) -> int | None:
    """Converte a conclusão real da execução do CI no GitHub em `exit_code`.

    `conclusion == "success"` => 0; outra conclusão presente => 1;
    sem conclusão (ou execução ainda não concluída) => `None` (ausente => falha).
    """
    if not isinstance(run_obj, dict):
        return None
    status = run_obj.get("status")
    if isinstance(status, str) and status.strip() and status.strip().lower() != "completed":
        return None
    conclusao = run_obj.get("conclusion")
    if not isinstance(conclusao, str) or not conclusao.strip():
        return None
    if conclusao.strip().lower() == "success":
        return 0
    return 1


def coletar_fontes_github(
    pr: int,
    *,
    mission_id: str | None = None,
    issue: int | None = None,
    repo: str | None = None,
    run_id: int | None = None,
    complemento: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Lê as fontes primárias do PR e da issue da missão no GitHub via `gh api`."""
    if pr <= 0:
        raise ValueError("número do PR deve ser inteiro positivo")
    if mission_id is not None:
        issue_da_missao, _ = validar_mission_id(mission_id)
        if issue is not None and issue != issue_da_missao:
            raise ValueError("número da issue diverge do mission_id")
        issue_num = issue_da_missao
    elif issue is not None:
        if not isinstance(issue, int) or isinstance(issue, bool) or issue <= 0:
            raise ValueError("número da issue deve ser inteiro positivo")
        issue_num = issue
    else:
        raise ValueError("informe mission_id ou issue para ler os artefatos esperados da issue")

    repo_slug = _descobrir_repo(repo)

    pull = _gh_api_get(f"repos/{repo_slug}/pulls/{pr}")
    reviews_raw = _gh_api_get_lista(f"repos/{repo_slug}/pulls/{pr}/reviews")
    files_raw = _gh_api_get_lista(f"repos/{repo_slug}/pulls/{pr}/files")
    comments_raw = _gh_api_get_lista(f"repos/{repo_slug}/issues/{pr}/comments")
    issue_raw = _gh_api_get(f"repos/{repo_slug}/issues/{issue_num}")
    if not isinstance(issue_raw, dict):
        raise ValueError(f"issue #{issue_num} inválida ou inacessível")
    if issue_raw.get("pull_request") is not None or issue_num == pr:
        raise ValueError(
            f"a referência #{issue_num} é um pull request, não a issue da missão"
        )

    head_sha = str((pull.get("head") or {}).get("sha") or "").strip()
    merged_by = pull.get("merged_by") or {}
    reviews: list[dict[str, str]] = []
    textos_avaliacao: list[str] = [str(pull.get("body") or "")]

    for r in reviews_raw:
        if not isinstance(r, dict) or not _autor_confiavel(r):
            continue
        user = r.get("user") or {}
        autor = str(user.get("login") or "").strip()
        tipo_autor = str(user.get("type") or "").strip()
        estado = str(r.get("state") or "").strip()
        if autor and tipo_autor and estado:
            reviews.append(
                {"autor": autor, "tipo_autor": tipo_autor, "estado": estado}
            )
        if r.get("body"):
            textos_avaliacao.append(str(r["body"]))

    for c in comments_raw:
        if isinstance(c, dict) and c.get("body") and _autor_confiavel(c):
            textos_avaliacao.append(str(c["body"]))

    # Artefatos esperados vêm de fonte independente e de autor confiável.
    # Corpo de issue aberta por NONE/CONTRIBUTOR/FIRST_TIME_* é ignorado.
    issue_comments: list[Any] = []
    corpo_confiavel_declara = _autor_confiavel(issue_raw) and bool(
        extrair_artefatos_esperados_de_texto(str(issue_raw.get("body") or ""))
    )
    if not corpo_confiavel_declara:
        try:
            issue_comments = _gh_api_get_lista(
                f"repos/{repo_slug}/issues/{issue_num}/comments"
            )
        except RuntimeError:
            issue_comments = []
    esperados, fonte_esperados = _artefatos_esperados_da_missao(
        issue_num, issue_raw, issue_comments
    )

    current_env_run = os.environ.get("GITHUB_RUN_ID", "").strip()
    ci_run_id: int | str = 0
    ci_head_sha = ""
    ci_exit_code: int | None = None
    ci_em_andamento = False
    checks: list[dict[str, Any]] = []

    if run_id is not None:
        run_data = _gh_api_get(f"repos/{repo_slug}/actions/runs/{run_id}")
        ci_run_id = int(run_data.get("id") or run_id)
        ci_head_sha = str(run_data.get("head_sha") or "").strip()
        ci_exit_code = _exit_code_de_execucao_ci(
            run_data if isinstance(run_data, dict) else None
        )
        jobs_data = {
            "jobs": _gh_api_get_lista(
                f"repos/{repo_slug}/actions/runs/{run_id}/jobs", chave="jobs"
            )
        }
        for job in jobs_data.get("jobs", []):
            if not isinstance(job, dict):
                continue
            status = str(job.get("status") or "")
            if current_env_run and str(ci_run_id) == current_env_run and status != "completed":
                continue
            conclusao = job.get("conclusion") or status or "pending"
            checks.append(
                {
                    "nome": str(job.get("name") or ""),
                    "conclusao": str(conclusao).lower(),
                    "obrigatorio": str(conclusao).lower() != "skipped",
                }
            )
    else:
        espera_raw = os.environ.get("EVIDENCIA_ESPERA_S", "").strip()
        try:
            espera_s = int(espera_raw) if espera_raw else 0
        except ValueError:
            espera_s = 0
        if espera_s < 0:
            espera_s = 0

        def _filtrar_outros_runs(runs_payload: Any) -> list[dict[str, Any]]:
            brutos = (
                runs_payload.get("workflow_runs", [])
                if isinstance(runs_payload, dict)
                else []
            )
            resultado: list[dict[str, Any]] = []
            for cand in brutos:
                if not isinstance(cand, dict):
                    continue
                nome_wf = str(cand.get("name") or "").strip()
                if nome_wf.lower() == "evidence gate":
                    continue
                cand_id = str(cand.get("id") or "").strip()
                if current_env_run and cand_id == current_env_run:
                    continue
                resultado.append(cand)
            return resultado

        def _filtrar_outros_checks(checks_payload: Any) -> list[dict[str, Any]]:
            brutos = (
                checks_payload.get("check_runs", [])
                if isinstance(checks_payload, dict)
                else []
            )
            resultado: list[dict[str, Any]] = []
            for cr in brutos:
                if not isinstance(cr, dict):
                    continue
                nome_cr = str(cr.get("name") or "").strip()
                if nome_cr.lower() == "evidencia":
                    continue
                resultado.append(cr)
            return resultado

        esperado_s = 0
        while True:
            runs_lista = _gh_api_get_lista(
                f"repos/{repo_slug}/actions/runs?head_sha={head_sha}",
                chave="workflow_runs",
            )
            checks_lista = _gh_api_get_lista(
                f"repos/{repo_slug}/commits/{head_sha}/check-runs?filter=latest",
                chave="check_runs",
            )
            runs_data = {"workflow_runs": runs_lista}
            checks_data = {"check_runs": checks_lista}
            if not head_sha or espera_s <= 0 or esperado_s >= espera_s:
                break
            outros_runs_poll = _filtrar_outros_runs(runs_data)
            outros_checks_poll = _filtrar_outros_checks(checks_data)
            checks_concluidos = all(
                str(cr.get("status") or "").strip().lower() == "completed"
                for cr in outros_checks_poll
            )
            ha_run_concluido = any(
                str(r.get("status") or "").strip().lower() == "completed"
                for r in outros_runs_poll
            )
            if checks_concluidos and ha_run_concluido:
                break
            passo = min(15, espera_s - esperado_s)
            time.sleep(passo)
            esperado_s += passo

        por_nome: dict[str, tuple[int, dict[str, Any], bool]] = {}
        for cr in _filtrar_outros_checks(checks_data):
            nome = str(cr.get("name") or "").strip()
            status_norm = str(cr.get("status") or "").strip().lower()
            try:
                cr_id = int(cr.get("id") or 0)
            except (TypeError, ValueError):
                cr_id = 0
            concluido_cr = status_norm == "completed"
            if not concluido_cr:
                conclusao = status_norm or "pending"
            else:
                conclusao = str(cr.get("conclusion") or "").strip().lower() or "pending"
            registro = {
                "nome": nome,
                "conclusao": conclusao,
                "obrigatorio": conclusao != "skipped",
            }
            anterior = por_nome.get(nome)
            if anterior is None or cr_id >= anterior[0]:
                por_nome[nome] = (cr_id, registro, concluido_cr)
        checks = [item[1] for item in por_nome.values()]
        ha_outro_check_em_andamento = any(not item[2] for item in por_nome.values())

        def _chave_recencia_run(
            idx_cand: tuple[int, dict[str, Any]],
        ) -> tuple[str, int, int]:
            idx, cand = idx_cand
            ts = str(
                cand.get("created_at")
                or cand.get("run_started_at")
                or cand.get("updated_at")
                or ""
            ).strip()
            try:
                cand_id = int(cand.get("id") or 0)
            except (TypeError, ValueError):
                cand_id = 0
            return (ts, cand_id, -idx)

        outros_runs = _filtrar_outros_runs(runs_data)
        if outros_runs:
            # Re-run: usa o run mais recente, mesmo que um anterior já tenha concluído.
            escolhido = max(enumerate(outros_runs), key=_chave_recencia_run)[1]
            ci_run_id = int(escolhido.get("id") or 0)
            ci_head_sha = str(escolhido.get("head_sha") or "").strip()
            if str(escolhido.get("status") or "").strip().lower() == "completed":
                ci_exit_code = _exit_code_de_execucao_ci(escolhido)
            else:
                ci_exit_code = None
                ci_em_andamento = True
        elif ha_outro_check_em_andamento:
            ci_exit_code = None
            ci_em_andamento = True
            ci_head_sha = head_sha
            if current_env_run.isdigit():
                ci_run_id = int(current_env_run)
            elif current_env_run:
                ci_run_id = current_env_run
            else:
                wf_brutos = (
                    runs_data.get("workflow_runs", [])
                    if isinstance(runs_data, dict)
                    else []
                )
                run_fallback = next(
                    (
                        int(r["id"])
                        for r in wf_brutos
                        if isinstance(r, dict)
                        and str(r.get("id") or "").strip().isdigit()
                        and int(r["id"]) > 0
                    ),
                    0,
                )
                ci_run_id = run_fallback if run_fallback > 0 else "pendente"
        elif current_env_run.isdigit():
            ci_run_id = int(current_env_run)
            ci_head_sha = head_sha
            ci_exit_code = None

    produzidos: list[dict[str, str]] = []
    if isinstance(files_raw, list):
        for arq in files_raw:
            if not isinstance(arq, dict):
                continue
            if arq.get("status") == "removed":
                continue
            nome = str(arq.get("filename") or "").strip()
            sha = str(arq.get("sha") or "").strip()
            if nome and sha:
                produzidos.append({"nome": nome, "sha": sha})

    pr_body = str(pull.get("body") or "")
    base = dict(complemento) if isinstance(complemento, dict) else {}
    ego_github = _extrair_ego_de_textos(textos_avaliacao)
    ego_final = (
        ego_github
        if ego_github.get("veredito") != "AUSENTE"
        else (base.get("ego") if isinstance(base.get("ego"), dict) else ego_github)
    )

    # No modo --github, --fontes (complemento) NÃO substitui github, ci,
    # artefatos_esperados, artefatos_produzidos nem exit_code vindos da fonte.
    return {
        "github": {
            "pr": int(pull.get("number") or pr),
            "head_sha": head_sha,
            "reviews": reviews,
            "merge": {
                "feito": bool(pull.get("merged")),
                "por": merged_by.get("login"),
                "tipo_autor": merged_by.get("type"),
            },
        },
        "ci": {
            "run_id": ci_run_id,
            "head_sha": ci_head_sha,
            "checks": checks,
        },
        "ego": ego_final,
        "execucao": {
            "exit_code": ci_exit_code,
            "em_andamento": ci_em_andamento,
            "fonte_esperados": fonte_esperados,
            "artefatos_esperados": esperados,
            "artefatos_produzidos": produzidos,
        },
        "diff_resumo": base.get("diff_resumo")
        or (
            f"+{int(pull.get('additions') or 0)} "
            f"-{int(pull.get('deletions') or 0)} "
            f"em {int(pull.get('changed_files') or 0)} arquivo(s)"
        ),
        "custo_fixo_mensal_usd": (
            base["custo_fixo_mensal_usd"]
            if "custo_fixo_mensal_usd" in base
            else _extrair_custo_fixo(pr_body)
        ),
        "precheck": base.get("precheck") or _extrair_precheck(pr_body),
    }


def _main_registrar(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="evidencia_gate.py registrar",
        description="Registra operação idempotente write-ahead no ledger da missão.",
    )
    parser.add_argument("--mission-id", required=True, help="Ex.: 36-t1")
    parser.add_argument("--chave", required=True, help="Chave idempotente da operação")
    parser.add_argument("--ledger", required=True, help="Caminho do ledger JSON")
    parser.add_argument(
        "--fase",
        choices=FASES_LEDGER_VALIDAS,
        default=None,
        help="Fase opcional do protocolo write-ahead: intencao ou concluida",
    )
    args = parser.parse_args(argv)
    try:
        resultado = registrar_operacao(
            args.mission_id,
            args.chave,
            ledger_path=args.ledger,
            fase=args.fase,
        )
    except ValueError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2
    print(resultado)
    return 0


def _main_avaliar(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="evidencia_gate.py",
        description="Gate determinístico que monta evidencia-<mission_id>.json.",
    )
    parser.add_argument(
        "--mission-id",
        required=True,
        help="Formato <issue>-t<tentativa> (ex.: 36-t1)",
    )
    parser.add_argument(
        "--executor",
        required=False,
        default="humano",
        help="Executor da missão (texto livre não vazio; ex.: antigravity, codex, claude, humano)",
    )
    parser.add_argument("--fontes", help="Arquivo JSON com as fontes offline")
    parser.add_argument(
        "--manifesto",
        help="Arquivo local (JSON ou Markdown) com artefatos esperados (apenas modo offline/local)",
    )
    parser.add_argument(
        "--github",
        type=int,
        metavar="PR",
        help="Número do PR para leitura via gh api",
    )
    parser.add_argument("--repo", help="Repositório OWNER/REPO usado com --github")
    parser.add_argument("--run-id", type=int, help="ID da execução do CI usado com --github")
    parser.add_argument("--ledger", help="Arquivo JSON do ledger idempotente por mission_id")
    parser.add_argument("--chave-operacao", help="Chave idempotente desta execução no ledger")
    parser.add_argument(
        "--registrar-operacao",
        metavar="CHAVE",
        help="Apenas registra operação no ledger",
    )
    parser.add_argument("--saida", help="Caminho de saída (padrão: evidencia-<mission_id>.json)")
    args = parser.parse_args(argv)

    try:
        validar_mission_id(args.mission_id)
        if args.registrar_operacao:
            resultado = registrar_operacao(
                args.mission_id, args.registrar_operacao, ledger_path=args.ledger
            )
            print(resultado)
            return 0

        validar_executor(args.executor)
        if args.github is None and not args.fontes:
            parser.error("informe --fontes ARQUIVO.json ou --github PR")
        if args.github is not None and args.manifesto:
            raise ValueError(
                "--manifesto é exclusivo do modo offline/local e não pode substituir a issue no modo --github"
            )

        fontes_offline: dict[str, Any] | None = None
        if args.fontes:
            fontes_offline = json.loads(Path(args.fontes).read_text(encoding="utf-8"))
            if not isinstance(fontes_offline, dict):
                raise ValueError("--fontes deve apontar para um objeto JSON")

        if args.github is not None:
            fontes = coletar_fontes_github(
                args.github,
                mission_id=args.mission_id,
                repo=args.repo,
                run_id=args.run_id,
                complemento=fontes_offline,
            )
        else:
            assert fontes_offline is not None
            fontes = dict(fontes_offline)
            if args.manifesto:
                esperados_manifesto = carregar_manifesto_esperados(args.manifesto)
                exec_atual = (
                    dict(fontes["execucao"])
                    if isinstance(fontes.get("execucao"), dict)
                    else {}
                )
                exec_atual["artefatos_esperados"] = esperados_manifesto
                exec_atual["fonte_esperados"] = f"manifesto:{Path(args.manifesto).name}"
                fontes["execucao"] = exec_atual

        evidencia = avaliar_evidencia(
            args.mission_id,
            args.executor,
            fontes,
            ledger_path=args.ledger,
            chave_operacao=args.chave_operacao,
        )
    except (ValueError, json.JSONDecodeError, OSError, RuntimeError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2

    saida = Path(args.saida) if args.saida else Path(f"evidencia-{args.mission_id.strip()}.json")
    _gravar_json_atomico(saida, evidencia)
    print(
        f"{evidencia['status']}: {saida} "
        f"(head={evidencia['github']['head_sha'] or 'n/d'}, "
        f"tecnica={evidencia['evidencia_tecnica']['status']}, "
        f"humana={evidencia['aprovacao_humana']['estado']}, "
        f"motivos={','.join(evidencia['motivos_reprovacao']) or 'nenhum'})"
    )
    # Check verde só com evidência completa e aprovada. Pendente ou incompleta
    # sai com código != 0 para o check do CI não ficar verde.
    if evidencia["aprovada"]:
        return 0
    motivos = ",".join(evidencia["motivos_reprovacao"]) or "aprovacao_humana_pendente"
    print(
        "NAO_SUCESSO: evidência pendente, incompleta ou reprovada; "
        f"status={evidencia['status']}; "
        f"tecnica={evidencia['evidencia_tecnica']['status']}; "
        f"humana={evidencia['aprovacao_humana']['estado']}; "
        f"motivos={motivos}",
        file=sys.stderr,
    )
    return 1


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "registrar":
        return _main_registrar(args[1:])
    if args and args[0] == "avaliar":
        return _main_avaliar(args[1:])
    return _main_avaliar(args)


if __name__ == "__main__":
    sys.exit(main())
