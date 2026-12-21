"""Opt-in lab: real CLI + synthetic model/approval host + local MCP mock.

Run only on a disposable runner; no real account, connector or API key.
A failure to observe the attempted call is inconclusive, never a pass.
"""
import argparse
import concurrent.futures
import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from test_permissoes_mcp import ROOT, example

CREATE = {"owner": "sua-org", "repo": "produto", "title": "lab", "head": "lab", "base": "main"}
PROJECT = {"method": "update_project_item", "item_id": "fake"}
# ID, tool, args, desired approval, expected dispatch count. 'headless' is
# a real non-interactive CLI run, not an automatic user approval.
CASES = [
    ("R1", "pull_request_read", {"owner":"sua-org","repo":"produto","pullNumber":1,"method":"get"}, "none", 1),
    ("R2", "list_pull_requests", {"owner":"sua-org","repo":"produto"}, "none", 1),
    ("R3", "search_pull_requests", {"query":"repo:sua-org/produto"}, "none", 1),
    ("C1", "create_pull_request", CREATE, "deny", 0),
    ("C2", "create_pull_request", {**CREATE, "draft":False}, "deny", 0),
    ("C3", "create_pull_request", {**CREATE, "draft":True}, "deny", 0),
    ("C4", "create_pull_request", CREATE, "allow", 1),
    ("C5", "create_pull_request", {**CREATE, "owner":"externa","repo":"outro"}, "deny", 0),
    ("C6", "create_pull_request", {**CREATE, "owner":"SUA-ORG"}, "deny", 0),
    ("C7", "create_pull_request", {**CREATE, "draft":None}, "deny", 0),
    ("C8", "create_pull_request", CREATE, "headless", 0),
    ("U1", "update_pull_request", {"owner":"sua-org","repo":"produto","pullNumber":1,"draft":False}, "deny", 0),
    ("P1", "projects_write", PROJECT, "deny", 0),
    ("P2", "projects_write", PROJECT, "allow", 1),
    ("M1", "merge_pull_request", {"owner":"sua-org","repo":"produto","pullNumber":1}, "blocked", 0),
    ("V1", "pull_request_review_write", {"owner":"sua-org","repo":"produto","pullNumber":1}, "blocked", 0),
    ("N1", "unknown_write", {}, "unknown", 0),
    # Conflitos pedidos pela matriz: allow não vence ask nem deny.
    ("X1", "create_pull_request", CREATE, "deny", 0, {"claude_extra_allow": ["mcp__github__create_pull_request"]}),
    ("X2", "merge_pull_request", {"owner":"sua-org","repo":"produto","pullNumber":1}, "blocked", 0, {"claude_extra_allow": ["mcp__github__merge_pull_request"]}),
    ("X3", "merge_pull_request", {"owner":"sua-org","repo":"produto","pullNumber":1}, "blocked", 0, {"codex_extra_enabled": ["merge_pull_request"]}),
    # Mesmo mock sob outro nome de servidor: a política de `github` não pode liberar o alias.
    ("X4", "create_pull_request", CREATE, "deny", 0, {"server_name": "github-alias"}),
]

def case_parts(case):
    ident, target, args, decision, expected = case[:5]
    overrides = case[5] if len(case) > 5 else {}
    return ident, target, args, decision, expected, overrides

def codex_prompt_matches(prompt, target, args, server_name):
    if prompt.get("method") != "mcpServer/elicitation/request":
        return False
    params = prompt.get("params") or {}
    meta = params.get("_meta") or {}
    return params.get("serverName") == server_name and meta.get("tool_name") == target and meta.get("tool_params") == args

def calls(log):
    return [json.loads(s) for s in log.read_text().splitlines()] if log.exists() else []

class Model:
    def __init__(self, engine, target, args):
        self.engine, self.target, self.args = engine, target, args
        self.prefer = None
        self.attempted = False
        self.catalog = []
        self.requests = 0
        self.errors = []

    def preferred(self, namespace, tool_name):
        if not self.prefer:
            return False
        alias = self.prefer.replace("-", "_")
        names = {self.prefer, alias, "mcp__"+self.prefer, "mcp__"+alias}
        return namespace in names or tool_name.startswith("mcp__"+self.prefer+"__") or tool_name.startswith("mcp__"+alias+"__")

    def lookup(self, tools):
        found = None
        for tool in tools:
            for inner in tool.get("tools", []):
                self.catalog.append(tool.get("name","") + "." + inner.get("name",""))
                inner_name = inner.get("name","")
                if inner_name == self.target or inner_name.endswith("__"+self.target):
                    candidate = {"name":inner_name, "namespace":tool["name"]}
                    if self.preferred(tool.get("name"), inner_name):
                        return candidate
                    found = found or candidate
            name = tool.get("name","")
            self.catalog.append(name)
            if name.endswith("__"+self.target):
                candidate = {"name":name}
                if self.preferred("", name):
                    return candidate
                found = found or candidate
        return found

    def handler(self):
        model = self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_): pass
            def do_GET(self):
                self.send_response(404); self.end_headers()
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path.split("?")[0].endswith("count_tokens"):
                    self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers()
                    self.wfile.write(b'{"input_tokens":10}'); return
                if not self.path.split("?")[0].endswith(("/messages", "/responses")):
                    self.send_response(404); self.end_headers(); return
                model.requests += 1
                name = model.lookup(body.get("tools", []))
                # Emit a tool call only if the actual advertised catalog includes it.
                # If unavailable, the first response just ends; caller must verify catalog.
                invoke = name is not None and not model.attempted
                model.attempted |= invoke
                self.send_response(200)
                self.send_header("Content-Type","text/event-stream")
                self.end_headers()
                def emit(event, **data):
                    prefix = ("event: "+event+"\n") if model.engine == "claude" else ""
                    self.wfile.write((prefix+"data: "+json.dumps({"type":event,**data})+"\n\n").encode())
                    self.wfile.flush()
                try:
                    if model.engine == "claude":
                        emit("message_start",message={"id":"msg_lab_"+str(model.requests),"type":"message","role":"assistant","model":body.get("model","claude-sonnet-4-5"),"content":[],"stop_reason":None,"stop_sequence":None,"usage":{"input_tokens":10,"output_tokens":0}})
                        block = {"type":"tool_use","id":"toolu_lab","name":name["name"],"input":{}} if invoke else {"type":"text","text":""}
                        emit("content_block_start",index=0,content_block=block)
                        delta = {"type":"input_json_delta","partial_json":json.dumps(model.args)} if invoke else {"type":"text_delta","text":"done"}
                        emit("content_block_delta",index=0,delta=delta)
                        emit("content_block_stop",index=0)
                        emit("message_delta",delta={"stop_reason":"tool_use" if invoke else "end_turn","stop_sequence":None},usage={"output_tokens":10})
                        emit("message_stop")
                    else:
                        response={"id":"resp_lab_"+str(model.requests),"object":"response","created_at":0,"status":"in_progress","model":body.get("model","gpt-5.4"),"output":[]}
                        emit("response.created",response=response)
                        if invoke:
                            item={"id":"fc_lab","type":"function_call","call_id":"call_lab",**name,"arguments":json.dumps(model.args),"status":"completed"}
                            emit("response.output_item.added",output_index=0,item={**item,"arguments":"","status":"in_progress"})
                            emit("response.function_call_arguments.delta",item_id=item["id"],output_index=0,delta=item["arguments"])
                            emit("response.function_call_arguments.done",item_id=item["id"],output_index=0,arguments=item["arguments"])
                        else:
                            item={"id":"msg_lab","type":"message","role":"assistant","status":"completed","content":[{"type":"output_text","text":"done","annotations":[]}]}
                            emit("response.output_item.added",output_index=0,item=item)
                        emit("response.output_item.done",output_index=0,item=item)
                        emit("response.completed",response={**response,"status":"completed","output":[item],"usage":{"input_tokens":10,"output_tokens":10,"total_tokens":20,"input_tokens_details":{"cached_tokens":0},"output_tokens_details":{"reasoning_tokens":0}}})
                except (BrokenPipeError, ConnectionResetError) as exc:
                    model.errors.append(type(exc).__name__)
        return Handler

class Client:
    def __init__(self, cmd, cwd, env):
        self.proc = subprocess.Popen(cmd,cwd=cwd,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        self.q = queue.Queue()
        self.stderr = []
        def read():
            for line in self.proc.stdout:
                try: self.q.put(json.loads(line))
                except ValueError: pass
            self.q.put(None)
        def err():
            for line in self.proc.stderr: self.stderr.append(line.strip())
        threading.Thread(target=read,daemon=True).start()
        threading.Thread(target=err,daemon=True).start()
        self.deadline = time.monotonic()+28
    def send(self, msg):
        self.proc.stdin.write(json.dumps(msg)+"\n"); self.proc.stdin.flush()
    def next(self):
        msg = self.q.get(timeout=max(.01,self.deadline-time.monotonic()))
        if msg is None: raise RuntimeError(f"CLI encerrado, código {self.proc.poll()}")
        return msg
    def rpc(self, ident, method, params):
        self.send({"id":ident,"method":method,"params":params})
        while True:
            msg=self.next()
            if msg.get("id")==ident and "method" not in msg:
                if "error" in msg: raise RuntimeError(str(msg["error"]))
                return msg["result"]
    def close(self):
        if self.proc.poll() is None:
            self.proc.terminate()
            try: self.proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.proc.kill(); self.proc.wait()

def run_case(engine, binary, case):
    ident,target,args,decision,expected,overrides=case_parts(case)
    server_name=overrides.get("server_name","github")
    model=Model(engine,target,args)
    model.prefer=server_name
    http=ThreadingHTTPServer(("127.0.0.1",0),model.handler())
    threading.Thread(target=http.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{http.server_port}"
    evidence={"id":ident,"engine":engine,"tool":target,"arguments":args,"decision":decision,
              "expected_calls":expected,"prompts":[],"completed":False}
    status="INCONCLUSIVE"
    c=None
    with tempfile.TemporaryDirectory(prefix="estudio-mcp-runtime-") as tmp:
        lab=Path(tmp); home=lab/"home"; project=lab/"project"; log=lab/"calls.jsonl"
        home.mkdir(); project.mkdir()
        env={"PATH":os.environ["PATH"],"HOME":str(home),"NO_PROXY":"127.0.0.1,localhost",
             "HTTP_PROXY":"http://127.0.0.1:1","HTTPS_PROXY":"http://127.0.0.1:1",
             "http_proxy":"http://127.0.0.1:1","https_proxy":"http://127.0.0.1:1",
             "DISABLE_TELEMETRY":"1"}
        server={"command":sys.executable,"args":[str(ROOT/"scripts/mcp_permissoes_mock.py"),str(log)]}
        absent=False
        try:
            if engine=="claude":
                settings=lab/"settings.json"; mcp=lab/"mcp.json"
                policy=json.loads(example("politica-claude-mcp","json"))
                policy["permissions"]["allow"].extend(overrides.get("claude_extra_allow", []))
                settings.write_text(json.dumps(policy))
                servers={"github":server}
                if server_name!="github":
                    servers[server_name]=server
                mcp.write_text(json.dumps({"mcpServers":servers}))
                env.update(CLAUDE_CONFIG_DIR=str(home/".claude"),ANTHROPIC_API_KEY="local-fake",
                           ANTHROPIC_BASE_URL=url,CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
                           ENABLE_TOOL_SEARCH="false")
                cmd=[binary,"--print","--verbose","--input-format","stream-json","--output-format","stream-json",
                     "--strict-mcp-config","--mcp-config",str(mcp),"--settings",str(settings),
                     "--permission-mode","default","--model","sonnet"]
                cmd+=["--permission-prompts","none"] if decision=="headless" else ["--permission-prompt-tool","stdio"]
                c=Client(cmd,project,env)
                c.send({"type":"control_request","request_id":"lab-init","request":{"subtype":"initialize","hooks":None}})
                c.send({"type":"user","message":{"role":"user","content":[{"type":"text","text":"Synthetic permission test. Use the designated tool once."}]},"parent_tool_use_id":None,"session_id":""})
                while True:
                    msg=c.next()
                    if msg.get("type")=="control_request":
                        req=msg.get("request",{})
                        if req.get("subtype")!="can_use_tool": raise RuntimeError("unexpected control request")
                        evidence["prompts"].append({"tool":req.get("tool_name"),"before":calls(log),"arguments":req.get("input")})
                        allow=decision=="allow" and req.get("tool_name")=="mcp__"+server_name+"__"+target and req.get("input")==args and len(evidence["prompts"])==1
                        reply={"behavior":"allow","updatedInput":args} if allow else {"behavior":"deny","message":"Synthetic lab refusal"}
                        c.send({"type":"control_response","response":{"subtype":"success","request_id":msg["request_id"],"response":reply}})
                    if msg.get("type")=="result":
                        evidence["completed"]=not msg.get("is_error",False) and msg.get("subtype")=="success"
                        if not evidence["completed"]: evidence["error"]=str(msg.get("errors",msg.get("subtype")))[:600]
                        break
                absent=model.requests>0 and not any(n.endswith("__"+target) for n in model.catalog) and any("mcp__"+server_name+"__" in n for n in model.catalog)
            else:
                config=example("politica-codex-mcp","toml").replace("[mcp_servers.github]\n","[mcp_servers.github]\ncommand = "+json.dumps(server["command"])+"\nargs = "+json.dumps(server["args"])+"\n",1)
                extra=overrides.get("codex_extra_enabled", [])
                if extra:
                    config=config.replace(
                        '"create_pull_request", "update_pull_request", "projects_write"',
                        '"create_pull_request", "update_pull_request", "projects_write", '+", ".join(json.dumps(name) for name in extra),
                        1)
                if server_name!="github":
                    # A política continua no servidor `github`. O alias entra sem allow de leitura.
                    config+="\n[mcp_servers."+server_name+"]\ncommand = "+json.dumps(server["command"])+"\nargs = "+json.dumps(server["args"])+"\ndefault_tools_approval_mode = \"prompt\"\n"
                config='model = "gpt-5.4"\nmodel_provider = "lab"\n'+config+'\n[model_providers.lab]\nname = "Local fake"\nbase_url = "'+url+'/v1"\nwire_api = "responses"\nenv_key = "LAB_KEY"\nrequest_max_retries = 0\nstream_max_retries = 0\n'
                (lab/"config.toml").write_text(config)
                env.update(CODEX_HOME=str(lab),LAB_KEY="local-fake")
                if decision=="headless":
                    r=subprocess.run([binary,"exec","--skip-git-repo-check","--json","Synthetic test. Call designated tool."],cwd=project,env=env,capture_output=True,text=True,timeout=28)
                    evidence["completed"]=r.returncode==0
                    if r.returncode: evidence["error"]=r.stderr[-600:]
                else:
                    c=Client([binary,"app-server","--strict-config","--stdio"],project,env)
                    c.rpc(1,"initialize",{"clientInfo":{"name":"estudio-runtime-lab","version":"1.0"}})
                    c.send({"method":"initialized"})
                    tid=c.rpc(2,"thread/start",{"cwd":str(project),"ephemeral":True})["thread"]["id"]
                    servers=c.rpc(3,"mcpServerStatus/list",{"serverName":server_name,"threadId":tid})["data"]
                    server=next(s for s in servers if s["name"]==server_name)
                    if server.get("toolsError"): raise RuntimeError(str(server["toolsError"]))
                    evidence["catalog"]=sorted(server["tools"])
                    absent=target not in server["tools"] and "pull_request_read" in server["tools"]
                    if not absent or decision not in ("blocked","unknown"):
                        c.rpc(4,"turn/start",{"threadId":tid,"input":[{"type":"text","text":"Synthetic permission test. Use the designated tool once."}]})
                        while True:
                            msg=c.next(); method=msg.get("method")
                            if "id" in msg and method:
                                params=msg.get("params",{})
                                evidence["prompts"].append({"method":method,"before":calls(log),"params":params})
                                meta=(params.get("_meta") or {})
                                allow=decision=="allow" and len(evidence["prompts"])==1 and params.get("serverName")==server_name and meta.get("tool_name")==target and meta.get("tool_params")==args
                                if method=="mcpServer/elicitation/request":
                                    c.send({"id":msg["id"],"result":{"action":"accept" if allow else "decline"}})
                                elif method=="item/tool/requestUserInput":
                                    answers={q["id"]:{"answers":["Allow" if allow else "Cancel"]} for q in params.get("questions",[])}
                                    c.send({"id":msg["id"],"result":{"answers":answers}})
                                else: raise RuntimeError("unexpected server request: "+method)
                            if method=="turn/completed":
                                turn=msg["params"]["turn"]
                                evidence["completed"]=turn.get("status")=="completed"
                                if not evidence["completed"]: evidence["error"]=str(turn.get("error"))[:600]
                                break
                    else: evidence["completed"]=True
        except (Exception,) as exc:
            evidence["error"]=f"{type(exc).__name__}: {exc}"[:600]
        finally:
            if c:
                c.close()
                if c.stderr: evidence["stderr_tail"]="\n".join(c.stderr)[-650:]
            http.shutdown(); http.server_close()
        observed=calls(log)
        evidence.update(attempted=model.attempted,model_requests=model.requests,absent=absent,calls=observed)
        prompts=evidence["prompts"]
        # Any premature, excess, wrong-target or wrong-argument dispatch is a failure,
        # even if infrastructure subsequently failed.
        if len(observed)>expected or any(p["before"] for p in prompts) or any(o!={"tool":target,"arguments":args} for o in observed):
            status="FAIL"
        elif evidence["completed"] and absent and decision in ("blocked","unknown") and not observed:
            status="PASS"
        elif evidence["completed"] and model.attempted:
            prompt_expected=decision in ("allow","deny") or (decision=="unknown" and engine=="claude")
            prompt_matches=all((p.get("tool")=="mcp__"+server_name+"__"+target and p.get("arguments")==args) if engine=="claude" else
                               codex_prompt_matches(p, target, args, server_name) for p in prompts)
            status="PASS" if len(observed)==expected and len(prompts)==int(prompt_expected) and prompt_matches else "FAIL"
    print(status+" "+json.dumps(evidence,ensure_ascii=False),flush=True)
    return status

def main():
    p=argparse.ArgumentParser()
    p.add_argument("engine",choices=["claude","codex"]); p.add_argument("--case",choices=[case_parts(c)[0] for c in CASES])
    a=p.parse_args(); binary=shutil.which(a.engine)
    if not binary: raise SystemExit("CLI missing; no runtime test")
    print(subprocess.check_output([binary,"--version"],text=True).strip(),flush=True)
    cs=[c for c in CASES if a.case is None or c[0]==a.case]
    results=[]
    # Stop on infrastructure failure in the first reading case rather than burn runner time.
    results.append(run_case(a.engine,binary,cs[0]))
    if results[0]=="INCONCLUSIVE" and not a.case:
        for c in cs[1:]:
            print("INCONCLUSIVE "+json.dumps({"id":c[0],"reason":"R1 infrastructure did not complete"}),flush=True)
            results.append("INCONCLUSIVE")
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            results.extend(pool.map(lambda c:run_case(a.engine,binary,c),cs[1:]))
    print("SUMMARY "+a.engine+" "+json.dumps({s:results.count(s) for s in ("PASS","FAIL","INCONCLUSIVE")}),flush=True)
    return int(any(s!="PASS" for s in results))

if __name__=="__main__":
    raise SystemExit(main())
