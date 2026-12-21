import sys
from playwright.sync_api import sync_playwright, expect

url, binary=sys.argv[1:]
def no_webgl(page, denied_canvas=False):
    page.add_init_script("""(() => {
      const saved=HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext=function(type,...args){
        if(String(type).toLowerCase().includes('webgl') || """ + str(denied_canvas).lower() + """)return null;
        return saved.call(this,type,...args);
      };
    })();""")
def vector_signature(page):
    return page.locator('#mesh').evaluate("v=>v.toDataURL()")
def run(browser,width):
    page=browser.new_page(viewport={"width":width,"height":844})
    no_webgl(page)
    errors=[]; requests=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("request",lambda r:requests.append(r.url))
    page.goto(url)
    assert page.evaluate("document.createElement('canvas').getContext('webgl') === null")
    assert not any('mesh.js' in name for name in requests)
    assert page.evaluate("document.documentElement.scrollWidth")==width
    expect(page.locator('.drawing svg')).to_be_visible()
    expect(page.locator('#mesh')).to_be_hidden()
    page.get_by_role("button",name="Точка B").click()
    page.get_by_label("Твой ответ").fill("Это короткая перемычка.")
    toggle=page.get_by_role('button',name='Открыть 3D-вид')
    toggle.focus();page.keyboard.press('Enter')
    expect(page.locator('#mesh')).to_be_visible()
    expect(page.locator('.drawing svg')).to_be_hidden()
    expect(page.get_by_role('button',name='Вернуть вид сверху')).to_be_focused()
    expect(page.get_by_role('button',name='Точка B')).to_have_attribute('aria-pressed','true')
    expect(page.get_by_label('Твой ответ')).to_have_value('Это короткая перемычка.')
    assert len([x for x in requests if x.endswith('/mesh.js')])==1
    bounds=page.locator('#mesh').bounding_box()
    before=vector_signature(page)
    page.mouse.move(bounds['x']+bounds['width']*.36,bounds['y']+bounds['height']*.40)
    page.mouse.down()
    page.mouse.move(bounds['x']+bounds['width']*.62,bounds['y']+bounds['height']*.46,steps=6)
    page.mouse.up()
    assert vector_signature(page)!=before
    before=vector_signature(page)
    page.locator('#mesh').focus()
    page.keyboard.press('ArrowLeft')
    assert vector_signature(page)!=before
    before=vector_signature(page)
    page.get_by_role("button",name="Наклонить вниз").click()
    assert vector_signature(page)!=before
    assert page.evaluate("document.documentElement.scrollWidth")==width
    page.get_by_role('button',name='Точка C').click()
    expect(page.get_by_label('Твой ответ')).to_have_value('')
    page.get_by_role('button',name='Точка B').click()
    expect(page.get_by_label('Твой ответ')).to_have_value('Это короткая перемычка.')
    if width==390: page.screenshot(path='/tmp/model-notes-3d-390.png',full_page=True)
    page.get_by_role('button',name='Вернуть вид сверху').click()
    expect(page.locator('#mesh')).to_be_hidden()
    expect(page.get_by_role('button',name='Открыть 3D-вид')).to_be_focused()
    expect(page.get_by_label('Твой ответ')).to_have_value('Это короткая перемычка.')
    assert not errors,errors
    assert all(request.startswith(url) for request in requests),requests
    page.close()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=binary,args=['--no-sandbox','--disable-setuid-sandbox','--disable-webgl','--disable-gpu'])
    for width in (390,320):
        run(browser,width)
        print('OK',width,'px, no WebGL, lazy asset, pointer, keyboard, active step and retained answer')
    page=browser.new_page(viewport={"width":390,"height":844},has_touch=True,is_mobile=True)
    no_webgl(page)
    page.goto(url)
    page.get_by_role("button",name="Открыть 3D-вид").tap()
    expect(page.locator("#mesh")).to_be_visible()
    bounds=page.locator("#mesh").bounding_box()
    pos={"x":bounds["x"]+bounds["width"]*.4,"y":bounds["y"]+bounds["height"]*.38}
    cdp=page.context.new_cdp_session(page)
    before=vector_signature(page)
    cdp.send("Input.dispatchTouchEvent",{"type":"touchStart","touchPoints":[pos]})
    cdp.send("Input.dispatchTouchEvent",{"type":"touchMove","touchPoints":[{"x":pos["x"]+50,"y":pos["y"]+12}]})
    cdp.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]})
    assert vector_signature(page)!=before
    print("OK, 390 px touch drag")
    page.close()
    page=browser.new_page(viewport={"width":390,"height":844})
    no_webgl(page,True)
    page.goto(url)
    page.get_by_label("Твой ответ").fill("Учебный ответ")
    page.get_by_role("button",name="Открыть 3D-вид").click()
    expect(page.locator('#view-status')).to_contain_text('не запустился')
    expect(page.locator('#mesh')).to_be_hidden()
    expect(page.locator('.drawing svg')).to_be_visible()
    expect(page.get_by_label("Твой ответ")).to_have_value("Учебный ответ")
    print('OK, Canvas unavailable: static view and typed answer survive')
    browser.close()
