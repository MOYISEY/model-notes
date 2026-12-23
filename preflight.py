"""Model Notes v2c loopback preflight. Python 3.10+; no package/install/network steps."""
import argparse
import json
import os
from pathlib import Path
import sys
from threading import Thread
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, ProxyHandler, build_opener

ROOT = Path(__file__).resolve().parent

def assert_eq(actual, expected, step):
    if actual != expected:
        raise RuntimeError(f"{step}: ожидалось {expected!r}, получено {actual!r}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-model", action="store_true", help="проверить уже установленную локальную модель; ничего не скачивает")
    cfg = parser.parse_args()
    # Import refuses to fetch anything and reads only project's notes.json.
    import server
    local_model = None
    if cfg.with_model:
        local_model = Path(os.environ.get("MODEL_DIR", ROOT / ".local" / "nli-v4")).resolve()
        missing = [f for f in ("config.json", "tokenizer.json", "model.onnx") if not (local_model / f).is_file()]
        if missing:
            raise RuntimeError("нет локальных файлов модели: " + ", ".join(missing))
        if not server.configure():
            raise RuntimeError("локальная модель не загрузилась: " + server.MODEL_ERROR)
    else:
        # Intentionally check fallback without loading weights, even if installed.
        server.MODEL = None

    # Ephemeral loopback port, no proxies or redirects to permit outbound access.
    class NoRedirects(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, hdrs, url):
            return None
    opener = build_opener(ProxyHandler({}), NoRedirects())
    httpd = server.ThreadingHTTPServer(("127.0.0.1",0), server.Handler)
    runner = Thread(target=httpd.serve_forever, daemon=True)
    runner.start()
    url = f"http://127.0.0.1:{httpd.server_address[1]}"
    checks = 0
    def call(path, expected=200, payload=None):
        nonlocal checks
        headers = {"Content-Type":"application/json"} if payload is not None else {}
        data = json.dumps(payload,ensure_ascii=False).encode("utf8") if payload is not None else None
        req = Request(url + path,data,headers)
        try:
            response = opener.open(req,timeout=5)
        except HTTPError as err:
            response = err
        with response:
            assert_eq(response.code, expected, path)
            raw = response.read().decode("utf8")
        checks += 1
        return raw
    def review(spot, answer):
        return json.loads(call("/review",payload={"spot":spot,"answer":answer}))
    try:
        page = call("/")
        for literal in ("Разбери каркас", 'data-spot="A"', 'data-spot="B"', 'data-spot="C"', "Открыть 3D-вид"):
            if literal not in page:
                raise RuntimeError(f"на стартовой странице нет {literal}")
        for path in ("/style.css","/app.js","/feedback.mjs","/view.js","/mesh.js","/framework.js","/favicon.svg"):
            if not call(path).strip():
                raise RuntimeError(f"пустой ресурс {path}")
        with opener.open(url + "/model-notes-framework.glb", timeout=5) as response:
            assert_eq(response.headers.get_content_type(), "model/gltf-binary", "тип GLB")
            glb = response.read()
            assert_eq(glb[:8], b"glTF\x02\x00\x00\x00", "формат GLB 2")
            assert_eq(int.from_bytes(glb[8:12], "little"), len(glb), "длина GLB")
            scene = json.loads(glb[20:20 + int.from_bytes(glb[12:16], "little")])
            names = {node["name"] for node in scene["nodes"]}
            for name in ("part_A_major_connector", "part_B_minor_connector", "part_C_occlusal_rest",
                         "clasp_assemblies", "retention_grids", "removable_bases", "replacement_teeth", "anchor_A"):
                assert_eq(name in names, True, name)
            for side in ("left", "right"):
                for tooth in (5,7):
                    for prefix in ("B","C","anchor_B","anchor_C","clasp"):
                        name = f"{prefix}_{tooth}_{side}"
                        assert_eq(name in names, True, name)
            for quadrant in (3,4):
                for number in range(1,8):
                    name = f"tooth_{quadrant}{number}"
                    assert_eq(name in names, number != 6, name)
                for prefix in ("replacement","grid","saddle"):
                    name = f"{prefix}_{quadrant}6"
                    assert_eq(name in names, True, name)
        checks += 1
        assert_eq(call("/?lang=en"), page, "начальная страница с параметром языка")
        assert_eq(call("/app.js?v=1"), call("/app.js"), "ресурс с параметром версии")
        with opener.open(Request(url + "/app.js", method="HEAD"), timeout=5) as head:
            assert_eq(head.status, 200, "статус HEAD")
            assert_eq(head.headers.get_content_type(), "text/javascript", "тип JS")
            assert_eq(head.read(), b"", "пустое тело HEAD")
        checks += 1
        notes = json.loads(call("/notes.json"))
        assert_eq({k:v["id"] for k,v in notes.items()},
                  {"A":"RPD-MAJOR-01","B":"RPD-MINOR-01","C":"RPD-REST-01"}, "ID учебных заметок")
        from urllib.parse import urlparse
        for note in notes.values():
            u=urlparse(note["source"])
            if u.scheme!="https" or u.netloc not in {"codental.uobaghdad.edu.iq","uomustansiriyah.edu.iq"}:
                raise RuntimeError("источник указывает на неожиданный домен")
        call("/server.py",expected=404)
        call("/.local/model/model.onnx",expected=404)
        call("/review",expected=400,payload={"spot":"C","answer":" "})
        assert_eq(review("C","Сколько миллиметров сделать накладку?"),
                  {"status":"unsupported","noteId":None}, "запрос вне упражнения")
        if cfg.with_model:
            assert_eq(review("C","Упирается в жевательную поверхность зуба и удерживает протез по высоте."),
                      {"status":"matched","noteId":"RPD-REST-01"}, "проверенный полный ответ C")
            for spot, answer, expected_id in (
                ("A", "Connects the left and right sides of the denture framework", "RPD-MAJOR-01"),
                ("B", "Connects the occlusal rest to the major connector", "RPD-MINOR-01"),
                ("C", "Rests on the occlusal surface of the tooth and provides vertical support", "RPD-REST-01"),
            ):
                assert_eq(review(spot, answer), {"status": "matched", "noteId": expected_id}, "полный английский ответ")
            assert_eq(review("C", "It rests on the chewing surface."), {"status": "not_enough", "noteId": "RPD-REST-01", "missing": ["function"], "feedbackCode":"c_support"}, "подсказка о функции")
            assert_eq(review("C","На жевательной площадке зуба служит опорой."),
                      {"status":"not_enough","noteId":"RPD-REST-01","feedbackCode":"c_support"}, "неполный ответ C")
            assert_eq(review("B","Перемычка связывает две накладки друг с другом, а большой дуги не касается."),
                      {"status":"not_enough","noteId":"RPD-MINOR-01","feedbackCode":"compare_criterion"}, "регрессия B")
        else:
            assert_eq(review("C","Упирается в жевательную поверхность зуба и удерживает протез по высоте."),
                      {"status":"unavailable","noteId":None}, "честный режим без модели")
    finally:
        httpd.shutdown()
        httpd.server_close()
        runner.join(timeout=5)
    print(f"OK: {checks} локальных HTTP-проверок; " + ("проверена установленная модель." if cfg.with_model else "проверен режим без модели."))
    print("Источники проверены как ссылки. Навигация, вращение и качество ответов проверяются отдельно.")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, ValueError, ImportError) as err:
        print("ПРОВЕРКА НЕ ПРОШЛА:",err,file=sys.stderr)
        sys.exit(1)
