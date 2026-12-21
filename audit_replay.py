"""Replay the two fixed synthetic sets with the installed model; never downloads."""
import collections
import json
from pathlib import Path
import server

ROOT = Path(__file__).resolve().parent / "qa"
ACCEPT = {
    "matched": {"matched"},
    "not_matched": {"partial", "not_enough"},
    "reject": {"not_enough"},
    "unsupported": {"unsupported"},
}

def replay(name, cases):
    counts = collections.Counter()
    for group, spot, lang, answer, want in cases:
        got = server.review(spot, answer)["status"]
        ok = got in ACCEPT[want]
        counts["outcomes"] += ok
        counts["total"] += 1
        counts["correct_recognized"] += want == got == "matched"
        counts["correct_expected"] += want == "matched"
        counts["false_confirmations"] += want != "matched" and got == "matched"
        print(f"{group:5} {spot} {lang} {want:12} -> {got:12} {'OK' if ok else 'MISS'} | {answer}")
    print(name, dict(counts))

if __name__ == "__main__":
    if not server.configure():
        raise SystemExit(f"No local model ({server.MODEL_ERROR}); see RUN.md.")
    replay("Team audit", json.loads((ROOT / "audit-cases.json").read_text(encoding="utf8")))
    extra = json.loads((ROOT / "english-extra-cases.json").read_text(encoding="utf8"))
    replay("Additional English examples", [
        ("EXTRA", spot, "en", answer, want if want=="matched" else "reject")
        for spot, answer, want in extra
    ])
