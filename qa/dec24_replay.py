"""Recreate both December 24 fixed-set comparisons over the real /review endpoint."""
import collections
import hashlib
import json
from pathlib import Path
import sys
import threading
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
import server

SETS = {
    "dec24-review-cases.json": "1d162e9c135ec1dd21eaee22f00d5c7c9ff80d4eceec3d53638cab5c37904092",
    "dec24-sealed-cases.json": "ea48e80502043041ce114da60084a2affc8a34859bd4efdafd2bbddd59e18fdf",
}

def load_cases(name, expected_hash):
    raw = (ROOT / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_hash:
        raise ValueError("Frozen cases have changed")
    return json.loads(raw)

def run():
    if not server.configure():
        raise SystemExit(f"Verified local model unavailable: {server.MODEL_ERROR}")
    endpoint = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    threading.Thread(target=endpoint.serve_forever, daemon=True).start()
    try:
        for name, digest in SETS.items():
            count = collections.Counter()
            print(f"Set {name}  sha256 {digest}")
            for row in load_cases(name, digest):
                spot = row.get("spot", row.get("letter"))
                label = row.get("label", row.get("expected"))
                data = json.dumps({"spot": spot, "answer": row["answer"]}).encode()
                req = Request(f"http://127.0.0.1:{endpoint.server_port}/review", data=data,
                              headers={"Content-Type": "application/json"})
                with urlopen(req, timeout=20) as res:
                    result = json.load(res)
                if result["status"] == "unavailable":
                    raise RuntimeError("Model became unavailable during replay")
                count[(label, result["status"])] += 1
                print(row["id"], label, result["status"], result.get("missing",""), result.get("uncheckedClaim", False))
            print("Counts:", dict(sorted(count.items())))
    finally:
        endpoint.shutdown()
        endpoint.server_close()

if __name__ == "__main__":
    run()
