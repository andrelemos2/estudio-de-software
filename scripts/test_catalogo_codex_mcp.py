"""Integração opt-in com o Codex instalado; nenhum modelo ou GitHub real.
Prova o catálogo efetivo, NÃO a interface/prompt de aprovação."""
import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from test_permissoes_mcp import ROOT, READ, WRITE, example


def main():
    codex = shutil.which("codex")
    if not codex:
        raise SystemExit("Codex ausente; teste não executado")
    print(subprocess.check_output([codex, "--version"], text=True).strip())
    with tempfile.TemporaryDirectory(prefix="estudio-mcp-") as tmp:
        lab = Path(tmp)
        home, project, log = lab / "home", lab / "project", lab / "calls.jsonl"
        home.mkdir()
        project.mkdir()
        args = [str(ROOT / "scripts/mcp_permissoes_mock.py"), str(log)]
        config = example("politica-codex-mcp", "toml").replace(
            "[mcp_servers.github]\n",
            "[mcp_servers.github]\ncommand = " + json.dumps(sys.executable)
            + "\nargs = " + json.dumps(args) + "\n", 1
        )
        (lab / "config.toml").write_text(config + "\n", encoding="utf-8")
        env = {"PATH": os.environ["PATH"], "HOME": str(home), "CODEX_HOME": str(lab)}
        subprocess.run([codex, "app-server", "--strict-config", "--print-startup-config"],
                       cwd=project, env=env, stdout=subprocess.DEVNULL, check=True, timeout=15)
        print("PASS configuração aceita em --strict-config")
        with subprocess.Popen([codex, "app-server", "--strict-config", "--stdio"],
                              cwd=project, env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, text=True) as proc:
            messages = queue.Queue()

            def read():
                for line in proc.stdout:
                    messages.put(line)
                messages.put(None)

            threading.Thread(target=read, daemon=True).start()

            def send(message):
                proc.stdin.write(json.dumps(message) + "\n")
                proc.stdin.flush()

            def result(request_id):
                while True:
                    line = messages.get(timeout=15)
                    if line is None:
                        raise RuntimeError("App server encerrou")
                    msg = json.loads(line)
                    if msg.get("id") == request_id:
                        if "error" in msg:
                            raise RuntimeError(f"Erro de protocolo: {msg['error']}")
                        return msg["result"]

            try:
                send({"id": 1, "method": "initialize",
                      "params": {"clientInfo": {"name": "estudio-mcp-teste", "version": "1.0"}}})
                result(1)
                send({"method": "initialized"})
                send({"id": 2, "method": "mcpServerStatus/list", "params": {"serverName": "github"}})
                servers = result(2)["data"]
                server = next(s for s in servers if s["name"] == "github")
                assert not server.get("toolsError"), server.get("toolsError")
                tools = set(server["tools"])
                assert tools == READ | WRITE, tools
                print("PASS catálogo efetivo:", ", ".join(sorted(tools)))
                assert not log.exists(), "Não deveria chamar ferramenta na descoberta"
                print("PASS nenhuma tools/call recebida pelo mock")
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


if __name__ == "__main__":
    main()
