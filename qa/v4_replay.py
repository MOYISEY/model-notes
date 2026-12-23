"""Run the exact local hybrid checker on an answer set without logging learner input."""
import json
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
if not server.configure():
    raise SystemExit(server.MODEL_ERROR)
for arg in sys.argv[1:]:
    rows=json.loads(Path(arg).read_text(encoding="utf-8"))
    results=Counter()
    for r in rows:
        result=server.review(r["spot"],r["answer"])
        print(r["id"],r["label"],result)
        results[(r["label"]=="correct",result["status"]=="matched")]+=1
    print(arg,results)
