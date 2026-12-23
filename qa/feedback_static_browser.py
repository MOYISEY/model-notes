from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import sys,json
with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=sys.argv[3],args=['--no-sandbox','--disable-dev-shm-usage','--disable-webgl'])
  page=browser.new_page(viewport={'width':390,'height':844})
  errors=[];requests=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('request',lambda r:requests.append((r.method,r.url)))
  page.goto(sys.argv[1])
  feedback=page.locator('#feedback');submit=page.locator('#submit')
  results=[]
  for spot,answer,expected in [
      ('B','Соеденяет оклюзионую накладку и большой соединитель.','оклюзионую → окклюзионную'),
      ('B','It joins the rest to the acrylic denture base instead of the main connector.','You excluded the main connector'),
  ]:
    if answer.startswith('It '):page.get_by_role('button',name='English').click()
    page.locator('[data-spot="'+spot+'"]').click()
    page.locator('#answer').fill(answer);submit.click()
    expect(submit).to_be_enabled(timeout=240000)
    expect(feedback).to_contain_text(expected)
    results.append({'answer':answer,'visible':feedback.inner_text()})
  assert all(method=='GET' for method,url in requests),requests
  assert not errors,errors
  Path(sys.argv[2]).write_text(json.dumps({'checks':results,'network_methods':sorted(set(m for m,u in requests)),'fixture':'same-origin pinned weights, not public CDN'},ensure_ascii=False,indent=2))
  browser.close()
print('OK: real static worker, spelling + contradiction, only GET')
