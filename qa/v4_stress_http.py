"""Replay category-labeled answer tests through the real local HTTP entry point."""
import collections,json,sys,time,threading
from pathlib import Path
from urllib.request import Request,ProxyHandler,build_opener
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
assert server.configure(),server.MODEL_ERROR
http=server.ThreadingHTTPServer(("127.0.0.1",0),server.Handler)
worker=threading.Thread(target=http.serve_forever,daemon=True);worker.start()
opener=build_opener(ProxyHandler({}))
rows=[]
try:
    for f in sys.argv[1:]:
        rows+=json.loads(Path(f).read_text(encoding="utf-8"))
    for r in rows:
        t=time.monotonic()
        req=Request(f"http://127.0.0.1:{http.server_port}/review",data=json.dumps({k:r[k] for k in ("spot","answer")},ensure_ascii=False).encode(),headers={"Content-Type":"application/json"})
        got=json.loads(opener.open(req,timeout=25).read());r["result"]=got
        print(r["id"],r["category"],r["label"],got["status"],got.get("feedbackCode",""),round((time.monotonic()-t)*1000),"ms",r["answer"],flush=True)
finally:
    http.shutdown();http.server_close();worker.join(timeout=5)
for cat in dict.fromkeys(r["category"] for r in rows):
    print(cat,collections.Counter((r["label"],r["result"]["status"]) for r in rows if r["category"]==cat))
