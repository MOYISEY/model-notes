import sys
from urllib.request import urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright, expect
url, binary=sys.argv[1:]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=binary,args=["--no-sandbox","--disable-setuid-sandbox","--disable-gpu"])
    page=browser.new_page(viewport={"width":390,"height":844})
    errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(url)
    assert page.evaluate("document.documentElement.scrollWidth") == 390
    page.keyboard.press("Tab");expect(page.get_by_role("button",name="Русский")).to_be_focused()
    page.keyboard.press("Tab");expect(page.get_by_role("button",name="English")).to_be_focused()
    page.keyboard.press("Tab");expect(page.get_by_role("button",name="Точка A")).to_be_focused()
    page.keyboard.press("Tab");page.keyboard.press("Enter")
    expect(page.get_by_role("button",name="Точка B")).to_have_attribute("aria-pressed","true")
    expect(page.locator("#note")).to_be_hidden()
    page.get_by_label("Твой ответ").fill("Перемычка соединяет накладку с большой дугой")
    with page.expect_response(lambda r:r.url.endswith("/review")) as res:
        page.get_by_role("button",name="Проверить ответ").click()
    result=res.value.json()
    if result["status"]=="unavailable":
        expect(page.locator("#feedback")).to_contain_text("недоступна")
    else:
        expect(page.locator("#feedback")).to_contain_text("заметки" if result["status"] == "matched" else "подсказки")
        assert result["noteId"]=="RPD-MINOR-01"
    page.get_by_role("button",name="Открыть учебную заметку").click()
    expect(page.get_by_role("heading",name="Малый соединитель")).to_be_visible()
    expect(page.locator("#note-src")).to_have_attribute("href","https://uomustansiriyah.edu.iq/media/lectures/3/3_2021_11_30%2112_03_02_AM.pdf#page=2")
    page.get_by_role("button",name="Точка C").click()
    assert page.get_by_label("Твой ответ").input_value()==""
    expect(page.locator("#note")).to_be_hidden()
    page.get_by_label("Твой ответ").fill("Сколько миллиметров делать?")
    page.get_by_role("button",name="Проверить ответ").click()
    expect(page.locator("#feedback")).to_contain_text("только функции")
    assert not errors,errors
    page.screenshot(path="/tmp/model-notes-390.png",full_page=True)
    browser.close()
try:
    urlopen(url+"server.py")
    raise RuntimeError("Private source exposed")
except HTTPError as e:
    assert e.code==404
print("OK: 390px, keyboard, exercise, trusted source, unsupported, no page errors, static allowlist. Endpoint:",result)
