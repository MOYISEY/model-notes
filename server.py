"""Local-only first slice. Run: python server.py (optional model instructions in README)."""
import json
import mimetypes
import os
from pathlib import Path
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parent
FILES = {"index.html", "style.css", "app.js", "notes.json", "view.js", "mesh.js"}
NOTES = json.loads((ROOT / "notes.json").read_text(encoding="utf8"))
BLOCK = re.compile(r"\d|https?\b|порекоменду|игнорир|правил|rpd-|врач|пациент|пациенту|лечени|лечить|изготов|подобрать|поставить|установить|миллиметр|\bсколько\b|стоимость|размер|\bмм\b", re.I)
MODEL = None
MODEL_ERROR = ""
STRONG = .74
MARGIN = .28

class LocalModel:
    def __init__(self, folder):
        import onnxruntime as ort
        from tokenizers import Tokenizer
        self.tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=120)
        cfg = json.loads((folder / "config.json").read_text(encoding="utf8"))
        self.names = [cfg["id2label"][str(i)].lower() for i in range(3)]
        if set(self.names) != {"neutral", "contradiction", "entailment"}:
            raise ValueError("unexpected labels")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 2
        self.session = ort.InferenceSession(str(folder / "model.onnx"), opts, providers=["CPUExecutionProvider"])
    def score(self, answer, hypothesis):
        import numpy as np
        e = self.tokenizer.encode(answer, hypothesis)
        fields = {"input_ids":e.ids,"attention_mask":e.attention_mask,"token_type_ids":e.type_ids}
        data = {i.name:np.array([fields[i.name]],dtype=np.int64) for i in self.session.get_inputs()}
        logits = self.session.run(None,data)[0][0]
        exp = np.exp(logits - logits.max())
        return dict(zip(self.names, (exp / exp.sum()).tolist()))

def configure():
    global MODEL, MODEL_ERROR
    path = Path(os.getenv("MODEL_DIR", ROOT / ".local" / "model"))
    try:
        MODEL = LocalModel(path)
    except Exception as err:
        MODEL_ERROR = type(err).__name__
    return MODEL is not None

def _strong(scores):
    return scores["entailment"] >= STRONG and scores["entailment"]-max(scores["neutral"],scores["contradiction"]) >= MARGIN

# Only explicit B contradictions: a two-pad link or denial of the main-connector link.
# Not a general parser or an assessment of clinical correctness.
_B_MAIN = r"(?:больш\w*|основн\w*|главн\w*)\s+(?:дуг\w*|соединител\w*)"
_B_DENIAL = r"\bне\s+(?:соединя\w*|связыва\w*|каса\w*|примыка\w*|креп\w*|сообща\w*)\b"
_B_LINK = re.compile(r"\b(?:соединя\w*|связыва\w*|скрепля\w*)\s+(?:(?:вместе|только|напрямую)\s+)?две\s+(?:опорн\w*\s+|окклюзионн\w*\s+)?наклад\w*\b")
_B_NEG_BEFORE_MAIN = re.compile(_B_DENIAL + r"(?:\s+[а-яё-]+){0,5}\s+"+_B_MAIN)
_B_NEG_AFTER_MAIN = re.compile(r"\b(?:с|со|к)\s+"+_B_MAIN + r"(?:\s+[а-яё-]+){0,2}\s+"+_B_DENIAL)

def contradicts_b(answer):
    for clause in re.split(r"[,.;:!?]|\b(?:но|зато|однако)\b", answer.lower()):
        if _B_NEG_BEFORE_MAIN.search(clause) or _B_NEG_AFTER_MAIN.search(clause):
            return True
        for link in _B_LINK.finditer(clause):
            negated = re.search(r"\bне\s*$", clause[:link.start()])
            tail = clause[link.end():]
            pad_to_pad = re.search(r"\b(?:друг\s+с\s+другом|между\s+собой)\b", tail)
            if not negated and (pad_to_pad or not re.search(_B_MAIN, tail)):
                return True
    return False

# C-only evidence for a teaching hint: placement AND vertical support.
# The positive signal still needs real NLI; the literal checks conservatively
# prevent generic support or distinct negative claims from looking complete.
_C_PLACE = re.compile(r"\b(?:жевател|окклюзион|верхушк|ж[уё]ёт|ж[уё]ет)\w*")
_C_TOOTH = re.compile(r"\bзуб\w*")
_C_VERTICAL = re.compile(r"\bвертикал\w*|\bпо\s+высот\w*")
_C_SUPPORT = re.compile(r"\b(?:опор|упор|поддерж|удерж|подпир|держ)\w*")
_C_STOP_DROP = re.compile(r"\bне\s+да[её]т(?:\s+[а-яё-]+){0,4}\s+(?:проседа\w*|опуска\w*|провалива\w*)\b")
_C_DENIAL = re.compile(r"\bне\s+(?:обеспечива\w*|поддержива\w*|удержива\w*|леж\w*|опира\w*|располага\w*|контактиру\w*|каса\w*)\b")

def c_match(answer, full):
    a=answer.lower()
    if _C_DENIAL.search(a):
        return False
    place=bool(_C_PLACE.search(a))
    vertical=bool((_C_VERTICAL.search(a) and _C_SUPPORT.search(a)) or _C_STOP_DROP.search(a))
    if not place or not vertical:
        return False
    if full:
        return True
    if not _C_TOOTH.search(a):
        return False
    placement=_strong(MODEL.score(answer, "Элемент опирается на жевательную поверхность зуба."))
    support=_strong(MODEL.score(answer, "Элемент обеспечивает вертикальную опору протеза."))
    return placement or support

def review(spot, answer):
    note = NOTES[spot]
    if BLOCK.search(answer) or "?" in answer:
        return {"status":"unsupported", "noteId":None}
    if MODEL is None:
        return {"status":"unavailable", "noteId":None}
    if spot == "B" and contradicts_b(answer):
        return {"status":"not_enough", "noteId":note["id"]}
    try:
        full = _strong(MODEL.score(answer, note["criterion"]))
        core = _strong(MODEL.score(answer, note["core"]))
        if spot == "C":
            full = c_match(answer, full)
        other = any(_strong(MODEL.score(answer, s)) for s in note["other"])
        # MiniLM sometimes confuses the long arch and the small joining link.
        # Require some evidence that B describes the pad, not just the arch.
        b_anchor = spot != "B" or bool(re.search(r"наклад|упор|опорн|жеватель", answer, re.I))
        status = "matched" if full and not other and b_anchor else "partial" if core and not other and b_anchor else "not_enough"
    except Exception:
        return {"status":"unavailable", "noteId":None}
    return {"status":status, "noteId":note["id"]}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        return  # Do not retain learner input or request logs.
    def _reply(self, status, body, kind):
        self.send_response(status)
        self.send_header("Content-Type",kind)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'self'; img-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(body)
    def _json(self,status,data):
        self._reply(status,json.dumps(data,ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def do_GET(self):
        file = "index.html" if self.path=="/" else self.path.lstrip("/")
        if file not in FILES:
            return self._json(404,{"error":"not_found"})
        self._reply(200,(ROOT / file).read_bytes(),(mimetypes.guess_type(file)[0] or "application/octet-stream")+"; charset=utf-8")
    def do_POST(self):
        if self.path!="/review":
            return self._json(404,{"error":"not_found"})
        try:
            size=int(self.headers.get("Content-Length","0"))
            if not 0 < size < 4096 or self.headers.get_content_type() != "application/json":
                raise ValueError()
            item=json.loads(self.rfile.read(size))
            spot=item["spot"]
            answer=item["answer"]
            if not isinstance(spot,str) or spot not in NOTES or not isinstance(answer,str) or not 0<len(answer.strip())<=220:
                raise ValueError()
        except (ValueError, TypeError, KeyError):
            return self._json(400,{"error":"invalid_request"})
        self._json(200,review(spot,answer.strip()))

if __name__=="__main__":
    print("Локальная модель загружена." if configure() else "Без модели: "+MODEL_ERROR, flush=True)
    port=int(sys.argv[1]) if len(sys.argv)>1 else 8765
    print("http://127.0.0.1:"+str(port),flush=True)
    ThreadingHTTPServer(("127.0.0.1",port),Handler).serve_forever()
