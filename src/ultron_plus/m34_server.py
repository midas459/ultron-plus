"""Lightweight localhost-only M34 control room and plugin manager."""
from __future__ import annotations
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse
from .core import UltronCore
from .plugins import PluginCatalog
from .plugin_manager import PluginManager
from .adapters import ObsidianVaultAdapter, SQLiteCoreAdapter, LocalQwenAdapter
from .assistant import UltronAssistant
from .tool_runtime import ToolRuntime

ROOT = Path(__file__).resolve().parents[2]
STATE = Path(os.environ.get("ULTRON_STATE_DIR", str(Path.home() / ".ultron-plus")))
CATALOG_PATH = Path(os.environ.get("ULTRON_PLUGIN_CATALOG", str(ROOT / "config" / "plugin-catalog.json")))
CORE = UltronCore(STATE)
CATALOG = PluginCatalog(CATALOG_PATH)
RAW_CATALOG = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
MANIFESTS = CATALOG.plugins + RAW_CATALOG.get("workspace_extensions", [])
MANAGER = PluginManager(STATE, MANIFESTS, audit=CORE._audit)
OBSIDIAN = ObsidianVaultAdapter(lambda: MANAGER.get_plugin("obsidian")["runtime"]["config"])
MANAGER.register_adapter("sqlite", SQLiteCoreAdapter(CORE))
MANAGER.register_adapter("obsidian", OBSIDIAN)
LOCAL_QWEN = LocalQwenAdapter()
MANAGER.register_adapter("model-router", LOCAL_QWEN)
TOOLS = ToolRuntime(STATE, CORE)
ULTRON_AI = UltronAssistant(STATE, LOCAL_QWEN, TOOLS)

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ULTRON PLUS — M34</title>
<style>
:root{color-scheme:dark;font-family:system-ui,sans-serif;background:#090d16;color:#edf2ff}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 80% 0,#17243d,#090d16 48%);min-height:100vh}
main{max-width:1180px;margin:auto;padding:22px}.top{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
h1{font-size:clamp(28px,5vw,46px);margin:0;letter-spacing:.08em}.muted{color:#9eabc4}.pill{border:1px solid #315c4b;color:#8ff0ba;padding:6px 10px;border-radius:99px;font-size:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin:18px 0}.panel{background:#111a2a;border:1px solid #26344d;border-radius:16px;padding:17px}
.metric{font-size:30px;font-weight:700}.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
input,button{font:inherit;border-radius:10px;padding:10px;border:1px solid #34445f;background:#0b1220;color:#fff}
input{flex:1;min-width:170px}button{background:#2458a6;border:0;font-weight:650;cursor:pointer}button.secondary{background:#26364f}button:disabled{opacity:.5;cursor:not-allowed}
.list{display:grid;gap:8px;max-height:520px;overflow:auto}.item{padding:11px;border:1px solid #293852;border-radius:11px;display:grid;gap:8px}
.itemtop{display:flex;justify-content:space-between;gap:8px;align-items:center;flex-wrap:wrap}.tag{font-size:11px;border:1px solid #43516b;padding:3px 7px;border-radius:20px}
.actions{display:flex;gap:6px;flex-wrap:wrap}.actions button{font-size:12px;padding:7px 9px}.tiny{font-size:12px}.columns{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(240px,1fr);gap:14px}
@media(max-width:760px){main{padding:13px}.columns{grid-template-columns:1fr}.panel{padding:13px}}
</style></head><body><main>
<div class="top"><div><h1>ULTRON PLUS</h1><div class="muted">WELCOME, CREATOR · M34 LOCAL CONTROL ROOM</div></div><span class="pill">LOCAL · FREE-FIRST · 4GB PROFILE</span></div>
<section class="grid">
<div class="panel"><small>MASTER PLUGINS</small><div class="metric" id="plugins">100</div></div>
<div class="panel"><small>WORKSPACE EXTENSIONS</small><div class="metric">2</div></div>
<div class="panel"><small>ENABLED ADAPTERS</small><div class="metric" id="enabled">0</div></div>
<div class="panel"><small>CORE AUDIT</small><div class="metric" id="audit">CHECKING</div></div>
</section>
<section class="panel"><h2>Mission Control</h2><form id="mission" class="row"><input id="goal" maxlength="500" placeholder="Describe a mission..." required><button>Create mission</button></form><p id="message" class="muted"></p></section>
<section class="panel"><div class="itemtop"><h2>ULTRON AI · CENTRAL INTELLIGENCE</h2><span class="pill">LOCAL BRAIN · QWEN</span></div><div id="ai-history" class="list" style="max-height:360px;margin:10px 0"></div><form id="ai-chat" class="row"><input id="ai-message" maxlength="4000" placeholder="Speak to ULTRON..." required><button>Transmit</button><button type="button" class="secondary" id="ai-clear">Clear memory</button></form><p class="muted tiny">Persistent local conversation memory · strategic assistant persona · no cloud fallback. Mission execution and external actions still require connected tools and Creator approval.</p></section>
<section class="panel"><h2>Obsidian Knowledge Vault</h2><form id="vault-search" class="row"><input id="vault-query" maxlength="160" placeholder="Search your enabled local Markdown vault..."><button>Search vault</button><button type="button" class="secondary" id="vault-list">List notes</button></form><div id="vault-results" class="list"></div><p class="muted tiny">Read-only connector. Configure vault_path, grant local_files, run health check and enable Obsidian in Plugin Manager first.</p></section>
<section class="columns">
<div class="panel"><h2>Plugin Manager</h2><div class="row"><input id="filter" placeholder="Search 102 plugins and extensions..."><button class="secondary" id="refresh">Refresh</button></div><p class="muted tiny">Catalog entries are specifications until an adapter is registered and passes its health check.</p><div id="plugin-list" class="list"></div></div>
<div class="panel"><h2>Plugin Approval Inbox</h2><div id="approvals" class="list"><p class="muted">No pending approvals.</p></div><h2>ULTRON Tool Approval Inbox</h2><div id="tool-approvals" class="list"><p class="muted">No pending tool approvals.</p></div><h2>System Rules</h2><p>• Free-first; no paid fallback.</p><p>• Secrets never belong in plugin config.</p><p>• No adapter means no activation.</p><p>• Network and external actions require approval.</p><p>• Dashboard binds to localhost only.</p></div>
</section>
<p class="muted tiny">Local mission creation, plugin state, permission grants and health checks are managed here. Third-party integrations are not installed or executed by the catalogue.</p>
</main><script>
let plugins=[];
async function api(path,method='GET',body){const r=await fetch(path,{method,headers:body?{'Content-Type':'application/json'}:{},body:body?JSON.stringify(body):undefined});const d=await r.json();if(!r.ok)throw new Error(d.error||'Request failed');return d;}
function button(label,fn,secondary=true){const b=document.createElement('button');b.textContent=label;if(secondary)b.className='secondary';b.addEventListener('click',fn);return b;}
async function refresh(){const d=await api('/api/plugins');plugins=d.plugins;document.querySelector('#plugins').textContent=d.master_plugin_count;document.querySelector('#enabled').textContent=plugins.filter(p=>p.runtime.enabled).length;render();await loadApprovals();await loadToolApprovals();const s=await api('/api/status');document.querySelector('#audit').textContent=s.audit_valid?'VALID':'CHECK';}
function render(){const q=document.querySelector('#filter').value.toLowerCase();const root=document.querySelector('#plugin-list');root.replaceChildren();plugins.filter(p=>(p.name+' '+p.id+' '+p.category).toLowerCase().includes(q)).forEach(p=>{const e=document.createElement('div');e.className='item';const top=document.createElement('div');top.className='itemtop';const name=document.createElement('strong');name.textContent=p.name;const tag=document.createElement('span');tag.className='tag';tag.textContent=p.runtime.enabled?'ENABLED':(p.adapter_available?'ADAPTER READY':'SPECIFIED · NO ADAPTER');top.append(name,tag);const meta=document.createElement('div');meta.className='muted tiny';meta.textContent=p.category+' · '+p.id+' · health: '+p.runtime.health_status;e.append(top,meta);const actions=document.createElement('div');actions.className='actions';actions.append(button('Configure',async()=>{const raw=window.prompt('Plugin configuration JSON (secrets are rejected)',JSON.stringify(p.runtime.config||{}));if(raw===null)return;try{const config=JSON.parse(raw);await run('/api/plugins/'+p.id+'/configure',{config});}catch(err){document.querySelector('#message').textContent='Invalid JSON: '+err.message;}}));actions.append(button('Health check',async()=>{await run('/api/plugins/'+p.id+'/health');}));for(const perm of p.permissions||[]){const granted=(p.runtime.granted_permissions||[]).includes(perm);actions.append(button((granted?'Revoke ':'Grant ')+perm,async()=>{await run('/api/plugins/'+p.id+'/permissions/'+(granted?'revoke':'grant'),{permission:perm});}));}actions.append(button(p.runtime.enabled?'Disable':'Enable',async()=>{await run('/api/plugins/'+p.id+'/'+(p.runtime.enabled?'disable':'enable'));}));e.append(actions);root.append(e);});}
async function run(path,body){try{await api(path,'POST',body||{});await refresh();}catch(err){document.querySelector('#message').textContent=err.message;}}
async function loadApprovals(){const d=await api('/api/approvals');const root=document.querySelector('#approvals');root.replaceChildren();if(!d.approvals.length){root.textContent='No pending approvals.';return;}d.approvals.forEach(a=>{const e=document.createElement('div');e.className='item';const label=document.createElement('span');label.textContent=a.plugin_id+' · '+a.action+' · '+a.status;e.append(label);if(a.status==='pending'){const actions=document.createElement('div');actions.className='actions';actions.append(button('Approve',()=>run('/api/approvals/'+a.id+'/resolve',{approve:true})),button('Reject',()=>run('/api/approvals/'+a.id+'/resolve',{approve:false})));e.append(actions);}root.append(e);});}
async function loadToolApprovals(){const d=await api('/api/tool-approvals');const root=document.querySelector('#tool-approvals');root.replaceChildren();if(!d.approvals.length){root.textContent='No pending tool approvals.';return;}d.approvals.forEach(a=>{const e=document.createElement('div');e.className='item';const label=document.createElement('span');label.textContent=a.tool_id+' · '+a.arguments+' · '+a.status;e.append(label);const actions=document.createElement('div');actions.className='actions';actions.append(button('Approve exact action',async()=>{await run('/api/tool-approvals/'+a.id+'/resolve',{approve:true});await loadToolApprovals();}),button('Reject',async()=>{await run('/api/tool-approvals/'+a.id+'/resolve',{approve:false});await loadToolApprovals();}));e.append(actions);root.append(e);});}
document.querySelector('#filter').addEventListener('input',render);document.querySelector('#refresh').addEventListener('click',()=>refresh().catch(e=>document.querySelector('#message').textContent=e.message));
document.querySelector('#mission').addEventListener('submit',async e=>{e.preventDefault();const goal=document.querySelector('#goal').value.trim();try{const d=await api('/api/missions','POST',{goal});document.querySelector('#message').textContent='Mission created: '+d.id;document.querySelector('#goal').value='';}catch(err){document.querySelector('#message').textContent=err.message;}});
function renderAI(items){const root=document.querySelector('#ai-history');root.replaceChildren();items.forEach(m=>{const e=document.createElement('div');e.className='item';const who=document.createElement('strong');who.textContent=m.role==='assistant'?'ULTRON':'CREATOR';const body=document.createElement('div');body.style.whiteSpace='pre-wrap';body.style.overflowWrap='anywhere';body.textContent=m.content;e.append(who,body);root.append(e);});root.scrollTop=root.scrollHeight;}
async function loadAI(){const d=await api('/api/ai/history');renderAI(d.messages);}
document.querySelector('#ai-chat').addEventListener('submit',async e=>{e.preventDefault();const field=document.querySelector('#ai-message');const message=field.value.trim();if(!message)return;const root=document.querySelector('#ai-history');const pending=document.createElement('div');pending.className='item';pending.textContent='ULTRON is processing locally…';root.append(pending);try{await api('/api/ai/chat','POST',{message});field.value='';await loadAI();}catch(err){pending.textContent='Local intelligence unavailable: '+err.message;}});
document.querySelector('#ai-clear').addEventListener('click',async()=>{if(!window.confirm('Clear ULTRON AI conversation memory on this device?'))return;try{await api('/api/ai/clear','POST',{});await loadAI();}catch(err){document.querySelector('#message').textContent=err.message;}});
async function vaultList(){const d=await api('/api/obsidian/notes');const root=document.querySelector('#vault-results');root.replaceChildren();d.notes.forEach(n=>{const e=document.createElement('div');e.className='item';e.textContent=n.path+' · '+n.size+' bytes';root.append(e);});}
document.querySelector('#vault-list').addEventListener('click',()=>vaultList().catch(e=>document.querySelector('#message').textContent=e.message));
document.querySelector('#vault-search').addEventListener('submit',async e=>{e.preventDefault();try{const d=await api('/api/obsidian/search','POST',{query:document.querySelector('#vault-query').value});const root=document.querySelector('#vault-results');root.replaceChildren();d.results.forEach(n=>{const item=document.createElement('div');item.className='item';const path=document.createElement('strong');path.textContent=n.path;const snippet=document.createElement('small');snippet.textContent=n.snippet;item.append(path,snippet);root.append(item);});}catch(err){document.querySelector('#message').textContent=err.message;}});
refresh().catch(e=>document.querySelector('#message').textContent=e.message);
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, content_type: str = "application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, data: dict):
        return self._send(status, json.dumps(data, ensure_ascii=False).encode(), "application/json")

    def _body(self):
        size = int(self.headers.get("Content-Length", "0"))
        if size < 2 or size > 8192:
            raise ValueError("Request body must be between 2 and 8192 bytes.")
        return json.loads(self.rfile.read(size))

    def _origin_ok(self):
        origin = self.headers.get("Origin")
        return not origin or origin in {"http://127.0.0.1:8765", "http://localhost:8765"}

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            return self._send(200, PAGE.encode(), "text/html; charset=utf-8")
        if path == "/api/plugins":
            plugins = MANAGER.list_plugins()
            return self._json(200, {"master_plugin_count": len(CATALOG.plugins),
                                    "workspace_extension_count": len(RAW_CATALOG.get("workspace_extensions", [])),
                                    "plugins": plugins})
        if path == "/api/approvals":
            return self._json(200, {"approvals": MANAGER.list_approvals("pending")})
        if path == "/api/tools":
            return self._json(200, {"tools": TOOLS.list_tools()})
        if path == "/api/tool-approvals":
            return self._json(200, {"approvals": TOOLS.list_approvals()})
        if path == "/api/obsidian/notes":
            try:
                if not MANAGER.get_plugin("obsidian")["runtime"]["enabled"]:
                    return self._json(403, {"error": "Enable the Obsidian plugin first."})
                return self._json(200, {"notes": OBSIDIAN.list_notes()})
            except (KeyError, ValueError, PermissionError, OSError, RuntimeError) as exc:
                return self._json(400, {"error": str(exc)})
        if path == "/api/obsidian/note":
            try:
                if not MANAGER.get_plugin("obsidian")["runtime"]["enabled"]:
                    return self._json(403, {"error": "Enable the Obsidian plugin first."})
                query = parse_qs(urlparse(self.path).query)
                note_path = query.get("path", [""])[0]
                return self._json(200, OBSIDIAN.read_note(note_path))
            except (KeyError, ValueError, PermissionError, OSError, RuntimeError) as exc:
                return self._json(400, {"error": str(exc)})
        if path == "/api/ai/history":
            if not MANAGER.get_plugin("model-router")["runtime"]["enabled"]:
                return self._json(403, {"error": "Enable the Model Router plugin first."})
            return self._json(200, {"identity": "ULTRON AI", "messages": ULTRON_AI.history()})
        if path == "/api/status":
            return self._json(200, {"status": "online", "profile": "M34", "storage": "local",
                                    "assistant": "ULTRON AI", "plugins": len(MANIFESTS), "audit_valid": CORE.verify_audit()})
        if path.startswith("/api/plugins/"):
            plugin_id = unquote(path.split("/")[3])
            try:
                return self._json(200, MANAGER.get_plugin(plugin_id))
            except KeyError as exc:
                return self._json(404, {"error": str(exc)})
        return self._json(404, {"error": "not found"})

    def do_POST(self):
        if not self._origin_ok():
            return self._json(403, {"error": "Cross-origin request rejected."})
        path = urlparse(self.path).path
        try:
            if path == "/api/ai/chat":
                if not MANAGER.get_plugin("model-router")["runtime"]["enabled"]:
                    return self._json(403, {"error": "Enable the Model Router plugin first."})
                data = self._body()
                return self._json(200, ULTRON_AI.chat(data.get("message", "")))
            if path == "/api/ai/clear":
                ULTRON_AI.clear()
                return self._json(200, {"cleared": True})
            if path.startswith("/api/tools/") and path.endswith("/invoke"):
                tool_id = unquote(path[len("/api/tools/"):-len("/invoke")].strip("/"))
                data = self._body()
                return self._json(200, TOOLS.invoke(tool_id, data.get("arguments", {})))
            if path.startswith("/api/tool-approvals/") and path.endswith("/resolve"):
                approval_id = unquote(path[len("/api/tool-approvals/"):-len("/resolve")].strip("/"))
                data = self._body()
                return self._json(200, TOOLS.resolve(approval_id, data.get("approve")))
            if path == "/api/obsidian/search":
                if not MANAGER.get_plugin("obsidian")["runtime"]["enabled"]:
                    return self._json(403, {"error": "Enable the Obsidian plugin first."})
                data = self._body()
                return self._json(200, {"results": OBSIDIAN.search(data.get("query", ""))})
            if path == "/api/missions":
                data = self._body()
                goal = data.get("goal", "")
                if not isinstance(goal, str) or not goal.strip() or len(goal) > 500:
                    raise ValueError("Goal must contain 1–500 characters.")
                mission = CORE.create_mission(goal)
                return self._json(201, {"id": mission["id"], "status": mission["status"]})
            parts = [unquote(part) for part in path.split("/") if part]
            if len(parts) == 4 and parts[:2] == ["api", "plugins"]:
                plugin_id, action = parts[2], parts[3]
                if action == "health":
                    return self._json(200, MANAGER.health_check(plugin_id))
                if action == "enable":
                    return self._json(200, MANAGER.request_enable(plugin_id))
                if action == "disable":
                    return self._json(200, MANAGER.disable(plugin_id))
                if action == "configure":
                    data = self._body()
                    return self._json(200, MANAGER.configure(plugin_id, data.get("config", {})))
            if len(parts) == 5 and parts[:2] == ["api", "plugins"] and parts[3] == "permissions":
                data = self._body()
                if parts[4] == "grant":
                    return self._json(200, MANAGER.grant_permission(parts[2], data.get("permission", "")))
                if parts[4] == "revoke":
                    return self._json(200, MANAGER.revoke_permission(parts[2], data.get("permission", "")))
            if len(parts) == 4 and parts[:2] == ["api", "approvals"] and parts[3] == "resolve":
                data = self._body()
                if not isinstance(data.get("approve"), bool):
                    raise ValueError("approve must be a boolean.")
                return self._json(200, MANAGER.resolve_approval(parts[2], data["approve"]))
            return self._json(404, {"error": "not found"})
        except KeyError as exc:
            return self._json(404, {"error": str(exc)})
        except PermissionError as exc:
            return self._json(403, {"error": str(exc)})
        except RuntimeError as exc:
            return self._json(409, {"error": str(exc)})
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            return self._json(400, {"error": str(exc)})

    def log_message(self, fmt, *args):
        print("ULTRON-M34:", fmt % args)

def main():
    host = os.environ.get("ULTRON_HOST", "127.0.0.1")
    port = int(os.environ.get("ULTRON_PORT", "8765"))
    if host not in {"127.0.0.1", "localhost"}:
        raise SystemExit("Refusing non-local bind: configure an authenticated gateway before exposing ULTRON.")
    print(f"ULTRON PLUS M34 Control Room: http://127.0.0.1:{port}")
    ThreadingHTTPServer((host, port), Handler).serve_forever()

if __name__ == "__main__":
    main()
