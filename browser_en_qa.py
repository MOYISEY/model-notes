"""Local browser regression; synthetic API fixtures do not assess model accuracy."""
import sys
from playwright.sync_api import sync_playwright, expect

url, binary=sys.argv[1:]
notes_fixtures={
 'A':{'fact':'Joins the right and left sides of the framework.', 'name':'Major connector','hint':'Trace the long connector.','sourceName':'University of Baghdad lecture'},
 'C':{'fact':'Sits on the chewing surface of a tooth and supports the denture vertically.', 'name':'Occlusal rest','hint':'Look at where the part rests.','sourceName':'Mustansiriyah University lecture'}
}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=binary,args=['--no-sandbox','--disable-webgl','--disable-gpu'])
 for width in (320,390,1024):
  page=b.new_page(viewport={'width':width,'height':844})
  errors=[]; pending=[]; posted=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  def notes(route):
   r=route.fetch(); data=r.json()
   for key,en in notes_fixtures.items():data[key]['en']=en
   route.fulfill(response=r,json=data)
  def review(route):
   pending.append(route); posted.append(route.request.post_data_json)
  page.route(url+'notes.json',notes);page.route(url+'review',review)
  page.goto(url)
  assert page.locator('html').get_attribute('lang')=='ru'
  page.keyboard.press('Tab'); expect(page.get_by_role('button',name='Русский')).to_be_focused()
  page.keyboard.press('Tab'); expect(page.get_by_role('button',name='English')).to_be_focused()
  page.keyboard.press('Enter')
  expect(page.locator('html')).to_have_attribute('lang','en')
  expect(page.get_by_role('heading',name='Read the framework')).to_be_visible()
  expect(page.get_by_role('button',name='English')).to_have_attribute('aria-pressed','true')
  assert page.evaluate('document.documentElement.scrollWidth')==width
  c=page.get_by_role('button',name='Point C')
  c.focus();page.keyboard.press('Enter')
  expect(page.get_by_role('heading',name='Where does the highlighted part sit, and what does it do?')).to_be_visible()
  answer=page.get_by_label('Your answer'); answer.fill('It sits on the chewing surface.')
  btn=page.get_by_role('button',name='Check answer')
  def send(s):
   n=len(pending)
   btn.click()
   for i in range(30):
    if len(pending)>n:break
    page.wait_for_timeout(20)
   assert posted[-1]=={'spot':'C','answer':s},posted
   return pending[-1]
  def release(route,status,noteId='RPD-REST-01',**rest):
   route.fulfill(status=200,json={'status':status,'noteId':noteId,**rest})
  r=send('It sits on the chewing surface.')
  page.get_by_role('button',name='Русский').click()
  expect(page.get_by_label('Твой ответ')).to_have_value('It sits on the chewing surface.')
  release(r,'partial',missing=['function'])
  f=page.locator('#feedback')
  expect(f).to_contain_text('Добавь, что делает')
  page.get_by_role('button',name='English').click()
  expect(f).to_contain_text('Add what the highlighted part does.')
  expect(f).not_to_contain_text('chewing surface')
  answer.fill('It sits on a chewing surface and provides vertical support.')
  r=send('It sits on a chewing surface and provides vertical support.')
  release(r,'matched',missing=['function'])
  expect(f).to_contain_text(notes_fixtures['C']['fact'])
  expect(f).not_to_contain_text(notes_fixtures['C']['hint'])
  expect(f.get_by_role('link',name='Source for this note')).to_have_attribute('href', 'https://uomustansiriyah.edu.iq/media/lectures/3/3_2021_11_30%2112_03_02_AM.pdf#page=2')
  page.get_by_role('button',name='Open the study note without checking').click()
  expect(page.get_by_role('heading',name='Occlusal rest')).to_be_visible()
  page.get_by_role('button',name='Open 3D view').focus();page.keyboard.press('Enter')
  expect(page.locator('#mesh')).to_be_visible()
  expect(page.get_by_role('button',name='Rotate left')).to_be_visible()
  expect(page.get_by_role('button',name='Back to top view')).to_be_focused()
  expect(f).to_contain_text(notes_fixtures['C']['fact'])
  page.get_by_role('button',name='Русский').click()
  expect(page.get_by_role('button',name='Вернуть вид сверху')).to_be_visible()
  expect(page.get_by_role('heading',name='Окклюзионная накладка')).to_be_visible()
  page.get_by_role('button',name='Вернуть вид сверху').click()
  expect(page.locator('#mesh')).to_be_hidden()
  page.get_by_role('button',name='English').click()
  expect(f).to_contain_text(notes_fixtures['C']['fact'])
  page.get_by_role('button',name='Point A').click();c.click()
  expect(f).to_contain_text(notes_fixtures['C']['fact'])
  expect(answer).to_have_value('It sits on a chewing surface and provides vertical support.')
  answer.fill('This changed while checking.')
  r=send('This changed while checking.')
  answer.fill('Another answer.')
  release(r,'matched')
  expect(f).to_have_text('Your answer changed. Check it again.')
  r=send('Another answer.');release(r,'not_enough',missing=['not a real criterion'])
  expect(f).to_contain_text(notes_fixtures['C']['hint'])
  expect(f.get_by_role('link',name='Source for this hint')).to_be_visible()
  r=send('Another answer.');release(r,'unavailable',noteId=None)
  expect(f).to_contain_text('Answer checking is unavailable.')
  expect(f.get_by_role('link')).to_have_count(0)
  assert len(posted)==5
  assert page.evaluate('document.documentElement.scrollWidth')==width
  assert not errors,errors
  if width==390:page.screenshot(path='english-390.png',full_page=True)
  page.close()
  print(f'{width}px: keyboard language, retained and late results, source, 3D and status distinctions PASS')
 page=b.new_page(viewport={'width':390,'height':844})
 page.add_init_script('HTMLCanvasElement.prototype.getContext = () => null;')
 page.goto(url+'#en')
 expect(page.get_by_role('heading',name='Read the framework')).to_be_visible()
 page.get_by_role('button',name='Open 3D view').click()
 expect(page.locator('#view-status')).to_have_text('The 3D view could not start. The top view and exercise still work.')
 expect(page.locator('#mesh')).to_be_hidden()
 expect(page.locator('.drawing svg')).to_be_visible()
 page.close()
 page=b.new_page(java_script_enabled=False)
 page.goto(url)
 expect(page.locator('#locale')).to_be_hidden()
 expect(page.get_by_role('heading',name='Разбери каркас')).to_be_visible()
 expect(page.locator('.static-notice')).to_be_visible()
 expect(page.locator('#answer')).to_be_hidden()
 expect(page.locator('#submit')).to_be_hidden()
 expect(page.locator('#manual')).to_be_hidden()
 expect(page.locator('#view-toggle')).to_be_hidden()
 for point in ('A','B','C'):
  expect(page.locator(f'[data-spot={point}]')).to_be_disabled()
 print('Direct English URL, localized Canvas fallback and no-JS static diagram without inert controls PASS')
 b.close()
