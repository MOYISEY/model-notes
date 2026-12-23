"""Replay the learner-feedback checks against the pinned local checkpoint."""
import json
import sys
from collections import Counter
from pathlib import Path
import subprocess
import types

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server

if not server.configure():
    raise SystemExit(server.MODEL_ERROR)
# Baseline is the public v2 release, not a modified copy of its rules.
old=types.ModuleType("baseline")
old.__file__=str(Path(server.__file__))
source=subprocess.check_output(["git","show","6280bec3290444dd5e74332ba09568c62c3fa973:server.py"],cwd=server.ROOT,text=True)
exec(compile(source,"baseline server.py","exec"),old.__dict__)
old.MODEL=server.MODEL
for filename in sys.argv[1:]:
    records=json.loads(Path(filename).read_text(encoding="utf-8"))
    for row in records:
        row["before"]=old.review(row["spot"],row["answer"])
        row["after"]=server.review(row["spot"],row["answer"])
        print(row["id"],row["label"],row["before"]["status"],row["after"]["status"],row["after"].get("feedbackCode",""))
    for key in ("before","after"):
        print(filename,key,Counter((r["label"],r[key]["status"]) for r in records))
