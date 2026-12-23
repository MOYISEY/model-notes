"""Actual HTTP/model/UI regression for mixed claims; no mocked review."""
import sys
from playwright.sync_api import sync_playwright, expect

url,binary=sys.argv[1:]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=binary,args=["--no-sandbox","--disable-webgl","--disable-gpu"])
    for lang,width in [("en",320),("ru",390),("en",1280)]:
        page=b.new_page(viewport={"width":width,"height":844},reduced_motion="reduce")
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(url+("#en" if lang=="en" else ""))
        expect(page.locator("html")).to_have_attribute("lang",lang)
        assert page.evaluate("document.documentElement.scrollWidth")==width
        answer = page.locator("#answer")
        feedback = page.locator("#feedback")
        def check(text,status):
            answer.fill(text)
            with page.expect_response(lambda r:r.url==url+"review") as response:
                page.locator("#submit").click()
            got=response.value.json()
            assert got["status"]==status
            if status=="partial": assert got.get("uncheckedClaim") is True
            expect(page.locator("#submit")).to_be_enabled()
        mixed = ("It connects the left and right sides of the framework, but also holds teeth in place directly."
                 if lang=="en" else "Соединяет правую и левую половины каркаса, но ещё приклеивает зубы к металлу.")
        check(mixed,"partial")
        expect(feedback).to_contain_text("full answer is unconfirmed" if lang=="en" else "весь ответ не подтверждён")
        expect(feedback.locator(".match-status")).to_have_count(0)
        expect(feedback.locator("a")).to_have_count(1)
        expect(feedback.locator("a")).to_contain_text("Source for this note" if lang=="en" else "Источник заметки")
        expect(page.locator("#study-count")).to_contain_text("0")
        check("It joins the right and left sides of the framework." if lang=="en" else "Объединяет элементы протеза на правой и левой сторонах зубной дуги.","matched")
        expect(feedback).to_contain_text("Other claims are not verified" if lang=="en" else "Остальные утверждения не проверены")
        expect(feedback.locator(".match-status")).to_have_count(1)
        expect(page.locator("#study-count")).to_contain_text("1")
        answer.fill("Edited answer" if lang=="en" else "Изменённый ответ")
        expect(feedback.locator(".match-status")).to_have_count(0)
        page.locator("[data-spot=C]").first.click()
        check("It sits on the biting surface and keeps the denture from dropping." if lang=="en" else "Накладка опирается на жевательную поверхность зуба и не позволяет протезу опускаться вниз.","matched")
        expect(feedback.locator(".match-status")).to_have_count(1)
        assert not errors,errors
        page.close()
        print(lang,width,"real mixed, correct, edit, C paraphrase PASS",flush=True)
    b.close()
