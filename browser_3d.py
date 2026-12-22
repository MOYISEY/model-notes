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
def settled(page):
    page.wait_for_function("() => !document.getElementById('mesh').hasAttribute('aria-busy')")
    return vector_signature(page)
def assembly_check(page):
    slider=page.get_by_role("slider",name="Высота подъёма каркаса")
    seated=settled(page)
    page.get_by_role('button',name='Поднять каркас').click()
    raised=settled(page)
    expect(slider).to_have_value("100")
    assert seated!=raised
    slider.press("Home")
    expect(page.locator('#lift-value')).to_have_text("0%")
    assert seated==settled(page)
    slider.press("PageUp")
    expect(page.locator('#lift-value')).to_have_text("10%")
    assert settled(page) not in (seated,raised)
    page.get_by_role("button",name="English").click()
    expect(page.get_by_role("slider",name="Framework lift height")).to_have_value("10")
    page.get_by_role("button",name="Lower framework").click()
    assert settled(page)==seated
    page.get_by_role("button",name="Русский").click()
    expect(slider).to_have_value("0")
def run(browser,width):
    page=browser.new_page(viewport={"width":width,"height":844})
    no_webgl(page)
    errors=[]; requests=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("request",lambda r:requests.append(r.url))
    page.goto(url)
    assert page.evaluate("document.createElement('canvas').getContext('webgl') === null")
    assert not any(name.endswith(('/mesh.js', '/framework.js', '.glb')) for name in requests)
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
    assert requests.count(url+'model-notes-framework.glb')==1
    bounds=page.locator('#mesh').bounding_box()
    # Bilateral bounded gaps. Neither original first molar stays with the cast.
    initial=vector_signature(page)
    page.get_by_role('button',name='Без протеза').click()
    teeth=vector_signature(page)
    expect(page.locator('#lift-toggle')).to_be_disabled()
    expect(page.locator('#case-info')).to_contain_text("36 и 46")
    page.get_by_role('button',name='Номера зубов от середины').click()
    assert vector_signature(page)!=teeth
    page.locator('#numbering').click()
    page.locator('[data-layer=frame]').click()
    frame=vector_signature(page)
    assert len({initial,teeth,frame})==3
    expect(page.locator('#lift-toggle')).to_be_enabled()
    page.locator('[data-layer=full]').click()
    assert vector_signature(page)==initial
    expect(page.get_by_label('Твой ответ')).to_have_value('Это короткая перемычка.')
    # Exercise each of the four rests on the actual GLB.
    for x,y in ((.245,.45),(.195,.664),(.783,.698),(.752,.476)):
        page.locator('[data-spot=B]').click()
        page.locator('#mesh').click(position={'x':bounds['width']*x,'y':bounds['height']*y})
        expect(page.get_by_role('button',name='Точка C')).to_have_attribute('aria-pressed','true')
    full=vector_signature(page)
    page.get_by_role('button',name='К детали C').click()
    detail=settled(page)
    assert detail!=full
    assembly_check(page)
    page.get_by_role('button',name='Вся дуга').click()
    assert settled(page)==full
    page.get_by_role('button',name='Поднять каркас').click()
    page.get_by_role('button',name='Сбросить вид').click()
    assert settled(page)==full
    expect(page.locator('#lift-height')).to_have_value("0")
    page.get_by_role('button',name='Точка B').click()
    expect(page.get_by_label('Твой ответ')).to_have_value('Это короткая перемычка.')
    assert vector_signature(page)!=full
    before=vector_signature(page)
    # The lower controls may have scrolled the plate on narrow screens.
    page.locator('#mesh').scroll_into_view_if_needed()
    bounds=page.locator('#mesh').bounding_box()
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
    expect(page.locator('#assembly')).to_be_hidden()
    expect(page.get_by_role('button',name='Открыть 3D-вид')).to_be_focused()
    expect(page.get_by_label('Твой ответ')).to_have_value('Это короткая перемычка.')
    page.locator('#view-toggle').click()
    expect(page.locator('#mesh')).to_be_visible()
    assert requests.count(url+'model-notes-framework.glb')==1
    assert not errors,errors
    assert all(request.startswith(url) for request in requests),requests
    page.close()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=binary,args=['--no-sandbox','--disable-setuid-sandbox','--disable-webgl','--disable-gpu'])
    for width in (390,320):
        run(browser,width)
        print('OK',width,'px, no WebGL, lazy asset, focus, lift, reseat, pointer, keyboard and retained answer')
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
    page.emulate_media(reduced_motion="reduce")
    page.locator('#focus-part').tap()
    expect(page.locator('#mesh')).not_to_have_attribute('aria-busy','true')
    page.locator('#lift-toggle').tap()
    assert page.locator('#lift-height').input_value()=="100"
    page.locator('#view-toggle').tap()
    page.locator('#view-toggle').tap()
    expect(page.locator('#lift-height')).to_have_value("100")
    page.locator('#lift-toggle').tap()
    assert page.locator('#lift-height').input_value()=="0"
    print("OK, reduced motion, touch lift and retained view")
    page.close()
    page=browser.new_page()
    page.route('**/*.glb',lambda route:route.fulfill(status=200,body='invalid GLB'))
    page.goto(url)
    page.get_by_label("Твой ответ").fill("Черновик")
    page.locator("#view-toggle").click()
    expect(page.locator("#view-status")).to_contain_text("не запустился")
    expect(page.locator('#assembly')).to_be_hidden()
    expect(page.locator(".drawing svg")).to_be_visible()
    expect(page.get_by_label("Твой ответ")).to_have_value("Черновик")
    page.unroute('**/*.glb')
    page.locator("#view-toggle").click()
    expect(page.locator("#mesh")).to_be_visible()
    print('OK, corrupt GLB leaves the exercise available and retry works')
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
