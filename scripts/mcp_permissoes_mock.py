"""Servidor stdio JSON-RPC de laboratório. Nenhuma rede ou chamada a GitHub."""
import json
import sys
from pathlib import Path

READ = {"pull_request_read", "list_pull_requests", "search_pull_requests"}
WRITE = {"create_pull_request", "update_pull_request", "projects_write",
         "merge_pull_request", "pull_request_review_write", "unknown_write"}


def tool(name):
    # intencionalmente aceita entradas incompletas/malformadas para testar
    # que a trava ocorre antes da execução; não replica o schema completo.
    schema = {"type": "object", "additionalProperties": True}
    return {"name": name, "description": f"Simulação local sem efeitos: {name}",
            "inputSchema": schema, "annotations": {"readOnlyHint": name in READ}}


def handle(method, params, log):
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-03-26"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "github-mock", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [tool(n) for n in sorted(READ | WRITE)]}
    if method == "tools/call":
        name = params.get("name")
        if name not in READ | WRITE:
            raise ValueError("Ferramenta desconhecida")
        # Só use argumentos fictícios: registramos a chamada recebida.
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"tool": name, "arguments": params.get("arguments", {})}) + "\n")
        return {"content": [{"type": "text", "text": "MOCK: chamada recebida; nenhum efeito real"}]}
    raise ValueError("Método não suportado")


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Uso: python3 mcp_permissoes_mock.py /pasta-descartavel/chamadas.jsonl")
    log = Path(sys.argv[1])
    for line in sys.stdin:
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        if "id" not in msg:
            continue
        response = {"jsonrpc": "2.0", "id": msg["id"]}
        try:
            response["result"] = handle(msg["method"], msg.get("params", {}), log)
        except (KeyError, ValueError):
            response["error"] = {"code": -32601, "message": "Método ou ferramenta desconhecida"}
        print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
