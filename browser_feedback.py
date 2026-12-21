"""Browser regression: UI fixture responses only; does not measure model behavior."""
from playwright.sync_api import sync_playwright, expect
import json
import re
import sys

base, chromium_path=sys.argv[1:]
full="Упирается в жевательную поверхность зуба и удерживает протез по высоте."
new="На жевательной площадке зуба служит опорой."
third="Уточнённый учебный ответ."
source_url="https://uomustansiriyah.edu.iq/media/lectures/3/3_2021_11_30%2112_03_02_AM.pdf#page=2"
for width in (390,1024):
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=chromium_path,args=["--no-sandbox","--disable-webgl"])
        page=browser.new_page(viewport={"width":width,"height":844})
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        calls=[]
        def respond(route):
            # Retain the pending request; the test releases it when it chooses.
            calls.append(route)
        page.route(base+"review",respond)
        page.goto(base)
        text=page.get_by_label("Твой ответ")
        feedback=page.locator("#feedback")
        submit=page.get_by_role("button",name="Проверить ответ")
        point=lambda l: page.get_by_role("button",name="Точка "+l)
        def send(expected):
            n=len(calls)
            submit.click()
            expect(submit).to_be_disabled()
            for _ in range(40):
                if len(calls)==n+1: break
                page.wait_for_timeout(25)
            r=calls[-1]
            assert r.request.post_data_json=={"spot":"C","answer":expected},r.request.post_data_json
            return r
        def release(r,status):
            r.fulfill(status=200,content_type="application/json",body=json.dumps({"status":status,"noteId":"RPD-REST-01"}))
        def help_link():
            return page.get_by_role("link",name=re.compile(r"^Источник (?:подсказки|заметки)"))
        expect(text).to_have_attribute("placeholder","Опиши, что делает эта деталь.")
        point("C").focus();page.keyboard.press("Enter")
        text.fill(full)
        r=send(full);release(r,"matched")
        expect(feedback).to_contain_text("По смыслу похоже")
        expect(help_link()).to_have_attribute("href",source_url)
        point("C").click()
        expect(feedback).to_contain_text("По смыслу похоже")
        point("A").click();expect(text).to_have_value("")
        expect(help_link()).to_have_count(0)
        point("C").click();expect(text).to_have_value(full)
        expect(feedback).to_contain_text("По смыслу похоже")
        expect(help_link()).to_have_attribute("href",source_url)
        assert len(calls)==1
        page.get_by_role("button",name="Открыть 3D-вид").click()
        expect(feedback).to_contain_text("По смыслу похоже")
        page.get_by_role("button",name="Вернуть вид сверху").click()
        text.fill(new)
        expect(feedback).to_have_text("Ответ изменился. Проверь его ещё раз.")
        expect(help_link()).to_have_count(0)
        r=send(new)
        text.fill(third)
        expect(submit).to_be_enabled()
        release(r,"not_enough")
        expect(feedback).to_have_text("Ответ изменился. Проверь его ещё раз.")
        expect(help_link()).to_have_count(0)
        r=send(third);release(r,"not_enough")
        expect(feedback).to_contain_text("Пока не могу проверить ответ")
        point("A").click();point("C").click()
        expect(text).to_have_value(third)
        expect(feedback).to_contain_text("Пока не могу проверить ответ")
        assert len(calls)==3
        page.reload();point("C").click()
        expect(text).to_have_value("")
        expect(help_link()).to_have_count(0)
        assert not errors,errors
        browser.close()
        print(width,"px: per-point hint retention, no duplicate inference, edits clear, delayed response ignored, no survival across reload")
