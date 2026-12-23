import json,sys,time
from pathlib import Path
from urllib.request import Request,urlopen
source=Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).with_name("feedback-fresh.json")
rows=[]
for spot,lang,kind,answer,expected in json.loads(source.read_text()):
    begin=time.monotonic()
    req=Request(sys.argv[1]+"/review",data=json.dumps({"spot":spot,"answer":answer}).encode(),headers={"Content-Type":"application/json"})
    result=json.load(urlopen(req,timeout=65))
    ok=(result["status"]!="matched" if expected=="not_matched" else result["status"]==expected)
    row=dict(spot=spot,lang=lang,category=kind,answer=answer,expected=expected,result=result,ok=ok,ms=round((time.monotonic()-begin)*1000))
    rows.append(row)
    print(spot,lang,kind,result["status"],result.get("feedbackCode",""),"OK" if ok else "MISS",flush=True)
Path(sys.argv[2]).write_text(json.dumps(rows,ensure_ascii=False,indent=2))
print(sum(row["ok"] for row in rows),"/",len(rows),flush=True)
