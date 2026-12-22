"""Exercise actual installed model through application's HTTP entry point."""
from pathlib import Path
import urllib.request,json,sys,collections,time
root=Path(__file__).resolve().parent
dataset=sys.argv[1]; out=sys.argv[2]; port=int(sys.argv[3])
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
cases=json.loads((root/dataset).read_text())
results=[]
for case in cases:
    payload={k:case[k] for k in ('spot','answer')}
    started=time.monotonic()
    req=urllib.request.Request(f'http://127.0.0.1:{port}/review',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    got=json.loads(opener.open(req,timeout=20).read())
    duration=time.monotonic()-started
    result={**case,'result':got,'ms':round(duration*1000)}
    results.append(result)
    print(f'{case["id"]} {case["spot"]} {case["lang"]} {case["label"]:13} {got["status"]:12} {case["answer"]}',flush=True)
(root/out).write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
stats=collections.Counter((r['label'],r['result']['status']) for r in results)
def totals(rs):
    t=collections.Counter()
    for r in rs:
        label=r['label']; result=r['result']['status']
        if label=='correct':
            t['correct_total']+=1; t['correct_matched']+=result=='matched'
        elif label=='unsupported':
            t['scope_total']+=1; t['scope_rejected']+=result=='unsupported';t['scope_false_match']+=result=='matched'
        else:
            t['non_target_total']+=1;t['false_match']+=result=='matched'
        t['unavailable']+=result=='unavailable'
    return dict(t)
print('TOTAL',totals(results))
for s in ['A','B','C']:
 for l in ['ru','en']: print(s,l,totals([r for r in results if r['spot']==s and r['lang']==l]))
