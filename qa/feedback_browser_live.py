from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import sys,json
url=sys.argv[1]
with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=sys.argv[3],args=['--no-sandbox','--disable-dev-shm-usage','--disable-webgl'])
  results=[]
  for lang,width in [('ru',390),('en',1024)]:
    page=browser.new_page(viewport={'width':width,'height':844})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url)
    if lang=='en':page.get_by_role('button',name='English').click()
    prompt=page.locator('#answer')
    feedback=page.locator('#feedback')
    submit=page.locator('#submit')
    cases=([
      ('B','Соеденяет оклюзионую накладку с большим соединителем.','matched','оклюзионую → окклюзионную'),
      ('B','Связывает накладку с большим','not_matched','К какому элементу'),
      ('C','Обеспечивает вертикальную опору.','not_matched','на какой поверхности'),
      ('A','Соединяет детали только с правой стороны каркаса.','not_matched',''),
      ('B','Какую толщину в мм сделать для пациента?','unsupported',''),
    ] if lang=='ru' else [
      ('C','It rests on the chewng surface of the abutmnt tooth and provides vertcal support.','matched','vertcal → vertical'),
      ('C','It sits on the chewing surface.','not_matched','movement of the denture'),
      ('B','The short link reaches the tooth rest.','not_matched','other end'),
      ('A','It separates the left and right sides of the framework.','not_matched',''),
      ('C','What thickness should I use for my patient?','unsupported','')
    ])
    for spot,answer,expected,hint in cases:
      page.locator('[data-spot="'+spot+'"]').click()
      prompt.fill(answer)
      with page.expect_response(lambda r:r.url.endswith('/review'),timeout=60000) as res:submit.click()
      result=res.value.json()
      expect(submit).to_be_enabled(timeout=60000)
      content=feedback.inner_text()
      status=result['status']
      ok=status!='matched' if expected=='not_matched' else status==expected
      assert ok,(lang,spot,answer,result)
      if hint:expect(feedback).to_contain_text(hint,ignore_case=True)
      if status=='matched':
        assert feedback.locator('.spelling-feedback').count()==1
        assert page.locator('#answer').input_value()==answer
        page.screenshot(path=str(Path(sys.argv[2])/f'feedback-{lang}.png'),full_page=True)
        page.get_by_role('button',name='Внести исправления в ответ' if lang=='ru' else 'Apply spelling suggestions').click()
        expect(prompt).not_to_have_value(answer)
        expect(prompt).to_be_focused()
        assert feedback.locator('.spelling-feedback').count()==0
      if status=='not_enough' or status=='partial':
        assert not page.locator('#evidence').evaluate('(el)=>el.open')
        if result.get('feedbackCode') in ('a_sides','a_link','b_rest','b_main','c_place','c_support'):
          assert feedback.locator('.source-copy').count()==0
          page.locator('#evidence summary').click()
          expect(page.locator('#evidence-fact')).to_be_visible()
          page.locator('#evidence summary').click()
      if status=='unsupported':assert feedback.locator('.spelling-feedback').count()==0
      results.append(dict(lang=lang,spot=spot,answer=answer,result=result,visible=content))
      # Edits must immediately remove stale corrections.
      prompt.fill('new answer')
      assert feedback.locator('.spelling-feedback').count()==0
      assert page.evaluate('document.documentElement.scrollWidth')==width
    assert not errors,errors
    page.close()
  browser.close()
Path(sys.argv[2],'browser-live-feedback.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print('OK:',len(results),'real HTTP results rendered at 390 and 1024 px')
