import os
from pathlib import Path
from playwright.sync_api import sync_playwright
Path(".cache").mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROME_BIN'),headless=True,args=['--disable-background-networking'])
    page=browser.new_page(viewport={"width":1350,"height":930},offline=True)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.goto(Path('public/portfolio.html').resolve().as_uri())
    page.get_by_role('link',name="Report").click()
    assert page.url.endswith('/index.html')
    page.locator('.js-plotly-plot').nth(14).wait_for(state='attached')
    page.wait_for_load_state('load')
    print(page.title(),page.locator('.js-plotly-plot').count(),page.locator('details').count(), page.locator('#TOC a').count())
    page.screenshot(path='.cache/intro.png')
    page.locator("details summary").first.click()
    print('fold',page.locator("details").first.evaluate("e=>e.open"))
    page.locator("details summary").first.click()
    page.locator('#TOC a').nth(1).click()
    page.wait_for_timeout(500)
    print("toc",page.url.split("#")[-1])
    plots=page.locator('.chart')
    print([x.text_content() for x in page.locator('.chart-title').all()])
    assert page.locator("#TOC a").count()==7
    assert page.evaluate("() => Array.from(document.querySelectorAll('#TOC a')).every(a=>document.getElementById(a.hash.slice(1)))")
    assert page.locator(".js-plotly-plot").count()==15
    assert page.evaluate("() => [...document.links].filter(a=>a.hash.length>1).every(a=>document.getElementById(decodeURIComponent(a.hash.slice(1))))")
    assert page.evaluate("() => !performance.getEntriesByType('resource').some(r=>r.name.startsWith('http'))")
    plots.nth(5).locator(".point").first.hover(force=True)
    page.wait_for_timeout(350)
    assert plots.nth(5).locator(".hovertext").count()>0
    page.locator("#quarto-code-tools-menu").click()
    page.locator("#quarto-show-all-code").click()
    assert page.locator("details.code-fold:not([open])").count()==0
    page.locator("#quarto-code-tools-menu").click()
    page.locator("#quarto-hide-all-code").click()
    assert page.locator("details.code-fold[open]").count()==0
    box=page.locator("#policy")
    print(box.inner_text())
    assert "13,985" in box.inner_text()
    box.locator("input").last.fill("0")
    assert "None" in box.inner_text()
    box.locator("button").click()
    assert "13,985" in box.inner_text()
    box.screenshot(path=".cache/policy.png")
    page.locator('.overview').screenshot(path='.cache/grid.png')
    page.locator('.transition').screenshot(path='.cache/matrix.png')
    page.locator('.sources-more > summary').click()
    print("table",page.locator('.sources-more tbody tr').count())
    page.locator('.sources-more > summary').click()
    for j in [5,11,12,13,14]:
        plots.nth(j).screenshot(path=f".cache/d{j}.png")
    picker=page.locator('.picker select')
    print('choices', picker.locator('option').count())
    for i in list(range(14))+[0]:
        picker.select_option(index=i)
        page.wait_for_timeout(130)
        state=plots.nth(6).locator('.js-plotly-plot').evaluate('e=>[e.data.findIndex(t=>t.visible),e.clientHeight]')
        print(i,state)
        assert state[0]==i
        if i==4:plots.nth(6).screenshot(path='.cache/gi.png')
    page.set_viewport_size({"width":390,"height":850})
    page.wait_for_timeout(800)
    picker.select_option(index=6)
    page.wait_for_timeout(300)
    picker.select_option(index=0)
    page.wait_for_timeout(400)
    print('width',page.evaluate("() => [document.documentElement.scrollWidth, ...[...document.querySelectorAll('.chart')].map(e=>e.scrollWidth)]"))
    print("plot sizes",page.evaluate("() => [...document.querySelectorAll('.js-plotly-plot')].map(e=>e._fullLayout.width)"))
    print('remote',page.evaluate("() => performance.getEntriesByType('resource').filter(r=>r.name.startsWith('http')).length"))
    page.locator('.overview').screenshot(path='.cache/mgrid.png')
    page.locator('.transition').screenshot(path='.cache/mmatrix.png')
    print('matrix',page.locator('.state-label').all_text_contents(),page.locator('.transition strong').all_text_contents())
    print('width matrix', page.locator('.transition').evaluate("e=>[e.clientWidth,e.scrollWidth,e.getBoundingClientRect().right]"))
    assert page.locator('.transition strong').all_text_contents()==['92.8%', '7.2%', '24.0%', '76.0%']
    for j in [5,11,12,13,14]:
        plots.nth(j).screenshot(path=f".cache/m{j}.png")
    print('code',page.locator('details.code-fold').count())
    print('halos',page.evaluate("() => [...document.querySelectorAll('.js-plotly-plot')].flatMap(e=>e.data.filter(t=>t.mode==='lines+markers').map(t=>t.marker.line.width))"))
    box.screenshot(path=".cache/phone.png")
    assert page.evaluate("()=>document.documentElement.scrollWidth<=innerWidth")
    assert not errors,errors
    browser.close()
