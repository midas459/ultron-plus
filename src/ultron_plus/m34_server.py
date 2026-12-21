"""Lightweight localhost-only M34 control room for ULTRON PLUS."""
from __future__ import annotations
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from .core import UltronCore
from .plugins import PluginCatalog

ROOT = Path(__file__).resolve().parents[2]
STATE = Path(os.environ.get("ULTRON_STATE_DIR", str(Path.home() / ".ultron-plus")))
CATALOG_PATH = Path(os.environ.get("ULTRON_PLUGIN_CATALOG", str(ROOT / "config" / "plugin-catalog.json")))
CORE = UltronCore(STATE)
CATALOG = PluginCatalog(CATALOG_PATH)

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ULTRON PLUS — M34</title>
<style>
:root{color-scheme:dark;font-family:system-ui,sans-serif;background:#090d16;color:#edf2ff}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 80% 0,#17243d,#090d16 48%);min-height:100vh}
main{max-width:1100px;margin:auto;padding:24px}.top{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
h1{font-size:clamp(28px,5vw,46px);margin:0;letter-spacing:.08em}.muted{color:#9eabc4}.pill{border:1px solid #315c4b;color:#8ff0ba;padding:6px 10px;border-radius:99px;font-size:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin:20px 0}.panel{background:#111a2a;border:1px solid #26344d;border-radius:16px;padding:18px}
.metric{font-size:30px;font-weight:700}.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
input,button{font:inherit;border-radius:10px;padding:11px;border:1px solid #34445f;background:#0b1220;color:#fff}
input{flex:1;min-width:180px}button{background:#2458a6;border:0;font-weight:650;cursor:pointer}
.list{display:grid;gap:8px;max-height:340px;overflow:auto}.item{padding:10px;border:1px solid #293852;border-radius:10px;display:flex;justify-content:space-between;gap:8px}
small{color:#9eabc4}.tag{font-size:11px;border:1px solid #43516b;padding:3px 7px;border-radius:20px}
@media(max-width:600px){main{padding:15px}.panel{padding:14px}}
</style></head><body><main>
<div class="top"><div><h1>ULTRON PLUS</h1><div class="muted">WELCOME, CREATOR · M34 LOCAL CONTROL ROOM</div></div><span class="pill">LOCAL · FREE-FIRST</span></div>
<section class="grid"><div class="panel"><small>MASTER PLUGINS</small><div class="metric" id="plugins">100</div></div><div class="panel"><small>WORKSPACE EXTENSIONS</small><div class="metric" id="extensions">2</div></div><div class="panel"><small>CORE</small><div class="metric">ONLINE</div></div></section>
<section class="panel"><h2>Mission Control</h2><form id="mission" class="row"><input id="goal" maxlength="500" placeholder="Describe a mission..." required><button>Create mission</button></form><p id="message" class="muted"></p></section>
<section class="grid"><div class="panel"><h2>Plugin Directory</h2><input id="filter" placeholder="Search plugins..." style="width:100%;margin-bottom:12px"><div id="plugin-list" class="list"></div></div>
<div class="panel"><h2>System Rules</h2><p>Free-first execution</p><p>Local-only control room</p><p>External actions require approval</p><p>Unimplemented connectors remain inactive</p><h2>Workspace</h2><div class="list"><div class="item">Obsidian <span class="tag">specified</span></div><div class="item">Supabase <span class="tag">specified</span></div><div class="item">Notion <span class="tag">specified</span></div></div></div></section>
<p class="muted">This dashboard manages local missions and views plugin specifications. It does not activate external services or execute third-party plugin code.</p>
</main><script>
let plugins=[];
async function load(){const r=await fetch('/api/plugins');const d=await r.json();plugins=d.plugins||[];document.querySelector('#plugins').textContent=d.plugin_count;document.querySelector('#extensions').textContent=d.workspace_extension_count;render();}
function render(){const q=document.querySelector('#filter').value.toLowerCase();const root=document.querySelector('#plugin-list');root.innerHTML='';plugins.filter(p=>(p.name+' '+p.id+' '+p.category).toLowerCase().includes(q)).slice(0,100).forEach(p=>{const e=document.createElement('div');e.className='item';const name=document.createElement('span');name.textContent=p.name;const tag=document.createElement('span');tag.className='tag';tag.textContent=p.status;e.append(name,tag);root.append(e);});}
document.querySelector('#filter').addEventListener('input',render);
document.querySelector('#mission').addEventListener('submit',async e=>{e.preventDefault();const goal=document.querySelector('#goal').value.trim();const r=await fetch('/api/missions',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({goal})});const d=await r.json();document.querySelector('#message').textContent=r.ok?'Mission created: '+d.id:(d.error||'Could not create mission');if(r.ok)document.querySelector('#goal').value='';});
load().catch(()=>document.querySelector('#message').textContent='Could not load local plugin catalog.');
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, content_type: str):
        self.send_response(status); self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body))); self.send_header("X-Content-Type-Options","nosniff")
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        path=urlparse(self.path).path
        if path == "/":
            return self._send(200, PAGE.encode(), "text/html; charset=utf-8")
        if path == "/api/plugins":
            data={"plugin_count":len(CATALOG.plugins),"workspace_extension_count":2,
                  "plugins":CATALOG.list()}
            return self._send(200,json.dumps(data).encode(),"application/json")
        if path == "/api/status":
            data={"status":"online","profile":"M34","storage":"local","plugins":len(CATALOG.plugins)}
            return self._send(200,json.dumps(data).encode(),"application/json")
        return self._send(404,b'{"error":"not found"}',"application/json")

    def do_POST(self):
        if urlparse(self.path).path != "/api/missions":
            return self._send(404,b'{"error":"not found"}',"application/json")
        try:
            size=int(self.headers.get("Content-Length","0"))
            if size < 2 or size > 8192: raise ValueError("Request body must be between 2 and 8192 bytes.")
            data=json.loads(self.rfile.read(size))
            goal=data.get("goal","")
            if not isinstance(goal,str) or not goal.strip() or len(goal)>500:
                raise ValueError("Goal must contain 1–500 characters.")
            mission=CORE.create_mission(goal)
            return self._send(201,json.dumps({"id":mission["id"],"status":mission["status"]}).encode(),"application/json")
        except (ValueError, json.JSONDecodeError) as exc:
            return self._send(400,json.dumps({"error":str(exc)}).encode(),"application/json")

    def log_message(self, fmt, *args):
        print("ULTRON-M34:", fmt % args)

def main():
    host=os.environ.get("ULTRON_HOST","127.0.0.1")
    port=int(os.environ.get("ULTRON_PORT","8765"))
    if host not in {"127.0.0.1","localhost"}:
        raise SystemExit("Refusing non-local bind: configure an authenticated gateway before exposing ULTRON.")
    print(f"ULTRON PLUS M34 Control Room: http://127.0.0.1:{port}")
    ThreadingHTTPServer((host,port),Handler).serve_forever()

if __name__ == "__main__":
    main()
