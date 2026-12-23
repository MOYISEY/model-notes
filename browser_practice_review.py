"""Exercise the formative practice record against the real pinned model,
and separately prove stale HTTP responses never enter that record.
"""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

base, binary = sys.argv[1:3]
shots = Path(sys.argv[3]) if len(sys.argv)>3 else None
if shots: shots.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=binary,args=['--no-sandbox','--disable-webgl','--disable-gpu'])
    for lang,width in [('en',320),('ru',390),('en',1280)]:
        page=browser.new_page(viewport={'width':width,'height':844}, reduced_motion='reduce')
        errors=[]
        requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append((r.method,r.url)))
        page.goto(base+('#en' if lang=='en' else ''))
        row=lambda key: page.locator('#session-list li').filter(has=page.get_by_text(key,exact=True))
        answer=page.locator('#answer')
        def check(txt,status):
            answer.fill(txt)
            with page.expect_response(lambda r:r.url==base+'review') as rr:
                page.locator('#submit').click()
            got=rr.value.json()
            assert got['status']==status,got
            expect(page.locator('#submit')).to_be_enabled()
            return got
        expect(page.locator('#evidence')).to_be_hidden()
        expect(page.locator('#session-review')).to_be_hidden()
        page.locator('#walkthrough summary').focus();page.keyboard.press('Enter')
        expect(page.locator('#walkthrough')).to_have_attribute('open','')
        assert page.locator('#demo-cases li').count()==4
        assert not any(method=='POST' for method,url in requests),requests
        expect(page.locator('#answer')).to_have_value('')
        page.keyboard.press('Enter')
        assert page.locator('#walkthrough').get_attribute('open') is None
        mixed='It connects the left and right sides of the framework, but also holds teeth in place directly.' if lang=='en' else 'Соединяет правую и левую половины каркаса, но ещё приклеивает зубы к металлу.'
        good='It joins the parts of the denture framework on opposite sides of the dental arch.' if lang=='en' else 'Объединяет элементы протеза на правой и левой сторонах зубной дуги.'
        assert check(mixed,'partial').get('uncheckedClaim')
        expect(page.locator('#evidence')).to_be_visible()
        expect(row('A')).to_contain_text('Partly recognized' if lang=='en' else 'Частично распознано')
        expect(page.locator('#evidence-fact')).not_to_be_visible()
        page.locator('#evidence summary').focus();page.keyboard.press('Enter')
        expect(page.locator('#evidence-fact')).to_be_visible()
        expect(page.locator('#evidence-source')).to_have_attribute('rel','noopener noreferrer')
        retry=page.locator('[data-retry=A]')
        retry.focus();page.keyboard.press('Enter')
        expect(answer).to_be_focused(); expect(answer).to_have_value('')
        expect(page.locator('#evidence')).to_be_hidden()
        check(good,'matched')
        expect(row('A')).to_contain_text('First check: Partly recognized' if lang=='en' else 'Первая проверка: Частично распознано')
        expect(row('A')).to_contain_text('Last check: Key idea recognized' if lang=='en' else 'Последняя: Основная мысль распознана')
        expect(page.locator('[data-retry=A]')).to_have_count(0)
        page.locator('[data-spot=B]').first.click()
        page.locator('#manual').click()
        expect(row('B')).to_contain_text('Note opened' if lang=='en' else 'Заметка прочитана')
        expect(row('B')).not_to_contain_text('Checks:' if lang=='en' else 'Проверок:')
        page.locator('[data-spot=C]').first.click()
        check('It rests on the chewing surface.' if lang=='en' else 'Располагается на жевательной поверхности зуба.','not_enough')
        check('It rests on the occlusal surface of the tooth and provides vertical support.' if lang=='en' else 'Располагается на жевательной поверхности зуба и обеспечивает вертикальную опору протеза.','matched')
        expect(row('C')).to_contain_text('First check: Meaning unconfirmed' if lang=='en' else 'Первая проверка: Смысл не подтверждён')
        expect(page.locator('#recall-start')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth')==width
        if shots:
            page.locator('#session-review').screenshot(path=str(shots/f'practice-review-{lang}-{width}.png'))
        page.locator('#recall-start').focus();page.keyboard.press('Enter')
        expect(page.locator('#recall-notice')).to_be_visible()
        expect(page.locator('#walkthrough')).to_be_hidden()
        expect(page.locator('#evidence')).to_be_hidden()
        expect(page.locator('#note')).to_be_hidden()
        expect(answer).to_have_value('')
        expect(page.locator('.atlas-key [data-named]')).to_have_count(0)
        expect(row('A')).to_contain_text('Previous pass: Key idea recognized' if lang=='en' else 'Предыдущий проход: Основная мысль распознана')
        expect(row('A')).to_contain_text('No check' if lang=='en' else 'Нет проверки')
        check(good,'matched')
        expect(row('A')).to_contain_text('First check: Key idea recognized' if lang=='en' else 'Первая проверка: Основная мысль распознана')
        assert page.evaluate('localStorage.length===0 && sessionStorage.length===0')
        page.reload()
        expect(page.locator('#session-review')).to_be_hidden()
        expect(page.locator('#recall-notice')).to_be_hidden()
        assert not errors,errors
        print(lang,width,'recorded demo / first-last / targeted retry / manual-only / recall / no persistence: PASS',flush=True)
        page.close()

    page=browser.new_page(viewport={'width':390,'height':844})
    calls=[]
    page.route(base+'review',lambda r:calls.append(r))
    page.goto(base+'#en')
    page.locator('#answer').fill('Early answer')
    page.locator('#submit').click()
    for _ in range(40):
        if calls:break
        page.wait_for_timeout(25)
    assert len(calls)==1
    page.locator('#answer').fill('Changed answer')
    calls[0].fulfill(status=200,content_type='application/json',body=json.dumps({'noteId':'RPD-MAJOR-01','status':'matched'}))
    page.wait_for_timeout(100)
    expect(page.locator('#session-review')).to_be_hidden()
    expect(page.locator('#evidence')).to_be_hidden()
    expect(page.locator('#feedback')).to_contain_text('Your answer changed')
    page.locator('#submit').click()
    for _ in range(40):
        if len(calls)>1:break
        page.wait_for_timeout(25)
    assert len(calls)==2
    calls[1].fulfill(status=200,content_type='application/json',body=json.dumps({'noteId':'RPD-MAJOR-01','status':'not_enough'}))
    expect(page.locator('#session-review')).to_be_visible()
    expect(page.locator('#session-list')).to_contain_text('First check: Meaning unconfirmed')
    expect(page.locator('#session-list')).not_to_contain_text('Key idea recognized')
    print('stale response discarded before history/criteria: PASS',flush=True)
    browser.close()
