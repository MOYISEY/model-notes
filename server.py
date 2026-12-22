"""Local-only first slice. Run: python server.py (optional model instructions in README)."""
import json
import os
from pathlib import Path
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from fetch_model import ASSETS, intact

ROOT = Path(__file__).resolve().parent
FILES = {
    "index.html": "text/html",
    "style.css": "text/css",
    "favicon.svg": "image/svg+xml",
    "app.js": "text/javascript",
    "notes.json": "application/json",
    "view.js": "text/javascript",
    "mesh.js": "text/javascript",
    "framework.js": "text/javascript",
    "model-notes-framework.glb": "model/gltf-binary",
}
NOTES = json.loads((ROOT / "notes.json").read_text(encoding="utf8"))
# Limit the exercise by intent, not punctuation or isolated words.
_OUT_OF_SCOPE = re.compile(
    r"\b(?:https?://|rpd-(?:major|minor|rest)-\d+\b)"
    r"|\b(?:пациент(?:у|ам)|для\s+(?:(?:моего|этого|нашего)\s+)?пациент\w*|стоимост\w*|лечить|вылечить)\b"
    r"|\b(?:сколько|како\w*|укажи\w*|назови\w*)\s+(?:(?:[а-яё-]+|\d+)\s+){0,3}(?:миллиметр\w*|мм|размер\w*|толщин\w*)\b"
    r"|\bкак\s+(?:изготов\w*|установ\w*|подобра\w*|постав\w*)\b"
    r"|\b(?:подбери\w*|порекомендуй\w*|рекомендуй\w*)\s+\w+"
    r"|\b(?:how\s+(?:many|thick|wide|long)|what\s+(?:size|thickness|dimensions?))\b"
    r"|\b(?:for\s+(?:my|a|the|this|our)\s+patients?|how\s+(?:to|do\s+i|should\s+i)\s+treat|diagnos\w*|prescrib\w*)\b", re.I,
)
MODEL = None
MODEL_ERROR = ""
STRONG = .74
MARGIN = .28

class LocalModel:
    def __init__(self, folder):
        import onnxruntime as ort
        ort.disable_telemetry_events()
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
    # Every launch verifies the same pinned assets, including MODEL_DIR
    # overrides, rather than silently evaluating with another checkpoint.
    MODEL = None
    MODEL_ERROR = ""
    path = Path(os.getenv("MODEL_DIR", ROOT / ".local" / "model"))
    try:
        missing = [name for name in ASSETS if not (path / name).is_file()]
        if missing:
            MODEL_ERROR = "missing pinned files: " + ", ".join(missing) + "; run fetch_model.py"
            return False
        corrupt = [name for name, (size, digest) in ASSETS.items()
                   if not intact(path / name, size, digest)]
        if corrupt:
            MODEL_ERROR = "pinned file verification failed: " + ", ".join(corrupt) + "; run fetch_model.py"
            return False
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

# Explicit counterclaims that the overall NLI score can miss. They are
# limited to this exercise, not a general natural-language fact checker.
_A_RU_NO_LINK = re.compile(
    r"\bмежду\s+(?:ними|(?:двумя\s+)?сторон\w*|половин\w*)\s+(?:[а-яё-]+\s+){0,3}(?:связ\w*|соединени\w*)\s+(?:[а-яё-]+\s+){0,4}нет\b"
    r"|\bмежду\s+(?:ними|(?:двумя\s+)?сторон\w*|половин\w*)\s+(?:[а-яё-]+\s+){0,3}нет\s+(?:[а-яё-]+\s+){0,2}(?:связ\w*|соединени\w*)\b", re.I)
_A_RU_TWO_HALVES = re.compile(r"\b(?:обе|две|2)\s+половин\w*\b", re.I)
_A_RU_AFFIRM = re.compile(r"\b(?:соединя\w*|связыва\w*|объединя\w*|свод\w*|скрепля\w*)\b", re.I)
_A_RU_NEGATIVE = re.compile(r"\b(?:не|нет|никак|никогда)\b", re.I)
_B_RU_REST = re.compile(r"наклад|упор|опорн|жеватель|\bокклюзион\w*\s+опор\w*|\bопор\w*\s+на\s+зуб\w*", re.I)
_B_RU_BAR = re.compile(r"\bдуг\w*|" + _B_MAIN, re.I)
_B_RU_NO_REST_LINK = re.compile(
    r"\b(?:связ\w*|соединени\w*)\s+с\s+(?:окклюзион\w*\s+)?наклад\w*\s+(?:[а-яё-]+\s+){0,3}нет\b"
    r"|\bнет\s+(?:[а-яё-]+\s+){0,2}(?:связ\w*|соединени\w*)\s+с\s+(?:окклюзион\w*\s+)?наклад\w*\b", re.I)


def b_has_joint_context(answer):
    # A bar and a rest mentioned in unrelated claims do not establish a link
    # between them. NLI is still required within the exercise's criterion.
    return any(_B_RU_REST.search(c) and _B_RU_BAR.search(c)
               for c in re.split(r"[;.!?]|\b(?:но|однако|зато|а)\b",answer,flags=re.I))

# A/B link claims may contain a correct first clause followed by a denial.
# Reject explicit relevant counterclaims rather than trusting the first clause.
_CLAUSE_BOUNDARY = re.compile(
    r"[;.!?]|\b(?:но|однако|зато|а|хотя|на\s+самом\s+деле|but|however|whereas|while|although|yet|actually|in\s+fact)\b", re.I)
_RU_LINK_DENIAL = re.compile(
    r"\bне\s+(?!только\b)(?:соедин\w*|связ\w*|объедин\w*|скрепл\w*)\b"
    r"|\b(?:связ\w*|соединени\w*)\s+(?:[а-яё-]+\s+){0,4}нет\b"
    r"|\bнет\s+(?:[а-яё-]+\s+){0,3}(?:связ\w*|соединени\w*)\b", re.I)
_RU_BOTH_SIDES = re.compile(
    r"\bправ\w*\b.{0,75}\bлев\w*\b|\bлев\w*\b.{0,75}\bправ\w*\b"
    r"|\b(?:обе|две|2|противоположн\w*)\s+(?:сторон\w*|половин\w*)\b", re.I)
_EN_LINK_DENIAL = re.compile(
    r"\b(?:not|never|doesn't|can't|cannot)\s+(?!only\b)(?:\w+\s+){0,2}(?:join\w*|link\w*|connect\w*|attach\w*)\b"
    r"|\b(?:no\s+(?:direct\s+)?(?:connection|link)|disconnected|separate)\b", re.I)
_EN_BOTH_SIDES = re.compile(
    r"\b(?:left\b.{0,75}\bright|right\b.{0,75}\bleft)\b|\b(?:both|two|opposite)\s+(?:sides|halves)\b", re.I)

def link_denial_a(answer, english=False):
    denial, sides = (_EN_LINK_DENIAL,_EN_BOTH_SIDES) if english else (_RU_LINK_DENIAL,_RU_BOTH_SIDES)
    return any(denial.search(clause) and sides.search(clause) for clause in _CLAUSE_BOUNDARY.split(answer))

def link_denial_b_ru(answer):
    return any(_RU_LINK_DENIAL.search(clause) and _B_RU_REST.search(clause) and _B_RU_BAR.search(clause)
               for clause in _CLAUSE_BOUNDARY.split(answer))

_C_RU_NO_SUPPORT = re.compile(
    r"\bвертикал\w*\s+опор\w*\s+(?:[а-яё-]+\s+){0,4}нет\b"
    r"|\bнет\s+(?:[а-яё-]+\s+){0,2}вертикал\w*\s+опор\w*\b"
    r"|\bвертикал\w*\s+опор\w*\s+(?:[а-яё-]+\s+){0,2}не\s+да[её]\w*\b"
    r"|\bне\s+да[её]\w*\s+вертикал\w*\s+опор\w*\b", re.I)
# The marked C is on an abutment tooth. Explicitly wrong substrates
# (soft tissue or a replacement tooth in this model) are not valid.
_C_RU_WRONG_SURFACE = re.compile(
    r"\b(?:жевател\w*|окклюзион\w*)\s+(?:поверхност\w*|площадк\w*)\s+(?:язык\w*|слизист\w*|десн\w*|искусствен\w*\s+зуб\w*)\b", re.I)
_C_EN_WRONG_SURFACE = re.compile(
    r"\b(?:occlusal|chewing|biting)\s+(?:surfaces?|faces?|areas?)\s+of\s+(?:(?:the|a|an)\s+)?(?:tongue|mucosa|gums?|gingiva|(?:artificial|replacement)\s+(?:tooth|teeth|molar|premolar))\b", re.I)

_C_RU_EXCLUDED_TOOTH = re.compile(
    r"\b(?:а\s+не|вместо|не\s+на)\s+(?:на\s+)?(?:(?:опорн\w*|естественн\w*)\s+)?зуб\w*\b"
    r"|\b(?:леж\w*|опира\w*|располага\w*)\s+на\s+(?:язык\w*|слизист\w*|десн\w*|мягк\w*\s+ткан\w*)\b", re.I)
_C_EN_EXCLUDED_TOOTH = re.compile(
    r"\b(?:rather\s+than|instead\s+of)\s+(?:on\s+)?(?:(?:an?|the)\s+)?(?:(?:natural|abutment|supporting)\s+)?(?:tooth|teeth)\b"
    r"|\b(?:not|never|doesn't|cannot)\s+(?:sit\w*|rest\w*|touch\w*|bear\w*|contact\w*)\s+(?:on\s+)?(?:(?:an?|the)\s+)?(?:(?:natural|abutment|supporting)\s+)?(?:tooth|teeth)\b"
    r"|\b(?:mucosal|gingival|artificial|replacement)\s+(?:occlusal|chewing|biting)\s+(?:surfaces?|faces?|areas?)\b"
    r"|\b(?:rests?|sits?|lies|placed|bears?)\s+(?:on|against)\s+(?:(?:an?|the)\s+)?(?:tongue|mucosa|gums?|gingiva|soft\s+tissues?)\b", re.I)

# C-only evidence for a teaching hint: placement AND vertical support.
# The positive signal still needs real NLI; the literal checks conservatively
# prevent generic support or distinct negative claims from looking complete.
_C_PLACE = re.compile(r"\b(?:жевател|окклюзион|верхушк|ж[уё]ёт|ж[уё]ет)\w*")
_C_TOOTH = re.compile(r"\bзуб\w*")
_C_VERTICAL = re.compile(r"\bвертикал\w*|\bпо\s+высот\w*")
_C_SUPPORT = re.compile(r"\b(?:опор|упор|поддерж|удерж|подпир|держ)\w*")
_C_STOP_DROP = re.compile(r"\b(?:не\s+да[её]т|предотвраща\w*|препятству\w*)(?:\s+[а-яё-]+){0,4}?\s*(?:проседа\w*|опуска\w*|провалива\w*|оседа\w*|погруж\w*)\b")
_C_DENIAL = re.compile(r"\bне\s+(?:обеспечива\w*|поддержива\w*|удержива\w*|леж\w*|опира\w*|располага\w*|контактиру\w*|каса\w*)\b")

def c_match(answer, full):
    a=answer.lower()
    if _C_DENIAL.search(a) or _C_RU_NO_SUPPORT.search(a) or _C_RU_WRONG_SURFACE.search(a) or _C_RU_EXCLUDED_TOOTH.search(a):
        return False
    place=bool(_C_PLACE.search(a))
    vertical=bool((_C_VERTICAL.search(a) and _C_SUPPORT.search(a)) or _C_STOP_DROP.search(a))
    if not place or not vertical:
        return False
    if full:
        return True
    support=_strong(MODEL.score(answer, "Элемент обеспечивает вертикальную опору протеза."))
    if not _C_TOOTH.search(a):
        # An answer may omit "tooth" in context, but then both propositions
        # must be independently supported, as in the English path.
        placement=_strong(MODEL.score(answer, "Элемент опирается на жевательную поверхность."))
        return placement and support
    placement=_strong(MODEL.score(answer, "Элемент опирается на жевательную поверхность зуба."))
    return placement or support


_EN_B_REST = re.compile(r"\b(?:rests?|pads?)\b")
_EN_B_MAIN = re.compile(r"\b(?:major connector|main (?:bar|connector|arch)|large connector|(?:lingual|palatal) (?:bar|plate|strap))\b")
_EN_B_LINK = re.compile(r"\b(?:connect\w*|join\w*|link\w*|bridg\w*|attach\w*)\b")
_EN_C_PLACE = re.compile(r"\b(?:occlusal|chewing|biting) (?:surfaces?|faces?|areas?)\b|\b(?:surface|part) (?:you|used to) chew (?:on|with)\b")
_EN_C_SUPPORT = re.compile(r"\bvertical (?:support|stability|loads?|forces?)\b|\bsupports?\b.{0,30}\bvertically\b|\b(?:supports?|holds?|keeps?)\b.{0,35}\b(?:height|level)\b|\b(?:prevent\w*|stop\w*|keep\w*)\b.{0,45}\b(?:sink\w*|settling|dropping|moving down\w*)\b")
_EN_C_DENIAL = re.compile(r"\b(?:not|never|doesn't|isn't)\b.{0,29}\b(?:vertical support|sit\w* on\b|rest\w* on\b|(?:chewing|occlusal|biting) surfaces?)\b")
_EN_B_DENIAL = re.compile(r"\b(?:not|never|doesn't|isn't)\b.{0,38}\b(?:major connector|main (?:bar|connector|arch))\b|\b(?:not|never|doesn't)\b.{0,18}\b(?:the |a |an )?(?:occlusal )?rest\b(?!\s+itself)|\b(?:two|2) (?:occlusal )?rests?\b.{0,25}\b(?:together|each other)\b")
_NO_CYRILLIC = re.compile(r"[\u0400-\u052f]")

def _review_en(spot, answer, note):
    lesson = note["en"]
    a = answer.lower().replace("’", "'")
    base = {"noteId": note["id"]}
    if spot == "A" and link_denial_a(answer,english=True):
        return {**base, "status":"not_enough"}
    if spot == "B" and (_EN_B_DENIAL.search(a) or not _EN_B_REST.search(a)):
        return {**base, "status":"not_enough"}
    if spot == "C" and (_EN_C_DENIAL.search(a) or _C_EN_WRONG_SURFACE.search(a) or _C_EN_EXCLUDED_TOOTH.search(a)):
        return {**base, "status":"not_enough"}
    other = any(_strong(MODEL.score(answer, h)) for h in lesson["other"])
    if other:
        return {**base, "status":"not_enough"}
    full = _strong(MODEL.score(answer, lesson["criterion"]))
    if spot == "B":
        evidence = any(_EN_B_MAIN.search(clause) and _EN_B_LINK.search(clause) and _EN_B_REST.search(clause)
                       for clause in _CLAUSE_BOUNDARY.split(a))
        full = evidence and (full or any(_strong(MODEL.score(answer, h)) for h in (
            "It links the rest to the main bar.",
            "The rest is connected to the main connector.",
        )))
    elif spot == "C":
        place, support = bool(_EN_C_PLACE.search(a)), bool(_EN_C_SUPPORT.search(a))
        if place != support:
            return {**base, "status":"not_enough", "missing":["function" if place else "place"]}
        if not place:
            return {**base, "status":"not_enough"}
        full = full or (
            any(_strong(MODEL.score(answer, h)) for h in (
                "It rests on the occlusal surface of the tooth.",
                "It sits on the chewing surface.",
                "It touches the biting surface of a tooth.",
            ))
            and any(_strong(MODEL.score(answer, h)) for h in (
                "It provides vertical support.",
                "It stops the denture from sinking.",
                "It prevents downward movement of the denture.",
                "It keeps the denture at the required height.",
            ))
        )
    if full:
        return {**base, "status":"matched"}
    return {**base, "status":"partial" if _strong(MODEL.score(answer, lesson["core"])) else "not_enough"}

def review(spot, answer):
    note = NOTES[spot]
    if _OUT_OF_SCOPE.search(answer):
        return {"status":"unsupported", "noteId":None}
    if MODEL is None:
        return {"status":"unavailable", "noteId":None}
    if not _NO_CYRILLIC.search(answer):
        try:
            return _review_en(spot, answer, note)
        except Exception:
            return {"status":"unavailable", "noteId":None}
    if ((spot == "A" and (_A_RU_NO_LINK.search(answer) or link_denial_a(answer)))
            or (spot == "B" and (contradicts_b(answer) or _B_RU_NO_REST_LINK.search(answer) or link_denial_b_ru(answer)))
            or (spot == "C" and (_C_DENIAL.search(answer.lower()) or _C_RU_NO_SUPPORT.search(answer)
                                or _C_RU_WRONG_SURFACE.search(answer) or _C_RU_EXCLUDED_TOOTH.search(answer)))):
        return {"status":"not_enough", "noteId":note["id"]}
    try:
        full = _strong(MODEL.score(answer, note["criterion"]))
        core = _strong(MODEL.score(answer, note["core"]))
        if spot == "A" and not full and _A_RU_TWO_HALVES.search(answer) and _A_RU_AFFIRM.search(answer) and not _A_RU_NEGATIVE.search(answer):
            full = _strong(MODEL.score(answer, "Соединяет две половины каркаса в одно целое."))
        if spot == "C":
            full = c_match(answer, full)
        other = any(_strong(MODEL.score(answer, s)) for s in note["other"])
        # MiniLM sometimes confuses the long arch and the small joining link.
        # Require some evidence that B describes the pad, not just the arch.
        b_anchor = spot != "B" or bool(_B_RU_REST.search(answer))
        joint_context = spot != "B" or b_has_joint_context(answer)
        if full and not joint_context:
            return {"status":"not_enough", "noteId":note["id"]}
        status = "matched" if full and not other and b_anchor and joint_context else "partial" if core and not other and b_anchor else "not_enough"
    except Exception:
        return {"status":"unavailable", "noteId":None}
    return {"status":status, "noteId":note["id"]}

class Handler(BaseHTTPRequestHandler):
    timeout = 10
    server_version = "ModelNotes"
    sys_version = ""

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
        if self.command != "HEAD":
            self.wfile.write(body)
    def _json(self,status,data):
        self._reply(status,json.dumps(data,ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def _host_allowed(self):
        # A loopback bind alone does not prevent a web origin whose DNS
        # resolves to loopback from reaching this service. Restrict Host
        # to the documented local names and the actual listener's port.
        port = self.server.server_address[1]
        allowed = {f"127.0.0.1:{port}", f"localhost:{port}"}
        if port == 80:
            allowed.update(("127.0.0.1", "localhost"))
        hosts = self.headers.get_all("Host", [])
        return len(hosts) == 1 and hosts[0].lower() in allowed

    def _origin_allowed(self):
        # Browsers include Origin on fetch POST. CLI clients normally do
        # not, so permit an absent Origin after checking Host. Do not add
        # CORS, and do not treat localhost and 127.0.0.1 as one origin.
        origins = self.headers.get_all("Origin", [])
        return not origins or (
            len(origins) == 1 and origins[0].lower() == "http://" + self.headers["Host"].lower()
        )

    def do_GET(self):
        if not self._host_allowed():
            return self._json(403, {"error": "forbidden_host"})
        path = self.path.partition("?")[0]
        file = "index.html" if path == "/" else path.removeprefix("/")
        if file not in FILES or not (ROOT / file).is_file():
            return self._json(404,{"error":"not_found"})
        mime = FILES[file]
        if mime != "model/gltf-binary":
            mime += "; charset=utf-8"
        self._reply(200, (ROOT / file).read_bytes(), mime)
    do_HEAD = do_GET

    def do_POST(self):
        if not self._host_allowed():
            return self._json(403, {"error": "forbidden_host"})
        if not self._origin_allowed():
            return self._json(403, {"error": "forbidden_origin"})
        if self.path!="/review":
            return self._json(404,{"error":"not_found"})
        try:
            lengths = self.headers.get_all("Content-Length", [])
            types = self.headers.get_all("Content-Type", [])
            if (len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,4}", lengths[0])
                    or len(types) != 1 or self.headers.get_content_type() != "application/json"
                    or self.headers.get_all("Transfer-Encoding")):
                raise ValueError()
            size = int(lengths[0])
            if not 0 < size < 4096:
                raise ValueError()
            raw = self.rfile.read(size)
            if len(raw) != size:
                raise ValueError()
            item = json.loads(raw)
            spot=item["spot"]
            answer=item["answer"]
            if not isinstance(spot,str) or spot not in NOTES or not isinstance(answer,str) or not 0<len(answer.strip())<=220:
                raise ValueError()
        except (ValueError, TypeError, KeyError, OSError):
            return self._json(400,{"error":"invalid_request"})
        self._json(200,review(spot,answer.strip()))

if __name__=="__main__":
    print("Локальная модель загружена." if configure() else "Без модели: "+MODEL_ERROR, flush=True)
    port=int(sys.argv[1]) if len(sys.argv)>1 else 8765
    print("http://127.0.0.1:"+str(port),flush=True)
    ThreadingHTTPServer(("127.0.0.1",port),Handler).serve_forever()
