import os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,**({'executable_path':os.environ['CHROMIUM_PATH']} if os.environ.get('CHROMIUM_PATH') else {}))
    page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((ROOT/'dashboard/index.html').as_uri())
    assert page.locator('.kpi .num').first.inner_text()=='14,999'
    page.screenshot(path=str(ROOT/'assets/dashboard-overview.png'),full_page=True)
    page.select_option('#device','Android');assert page.locator('.kpi .num').first.inner_text()=='5,327'
    page.click('#reset');assert page.locator('.kpi .num').first.inner_text()=='14,999'
    for name,file in [('Engagement analysis','engagement'),('Data quality','quality'),('Customer segments','segments'),('Model & scoring','model'),('Campaign lab','campaign')]:
        page.get_by_role('button',name=name,exact=True).click();page.locator('h1').first.wait_for()
        page.screenshot(path=str(ROOT/f'assets/dashboard-{file}.png'),full_page=True)
        if name=='Model & scoring':
            prior=page.locator('#capLabel').inner_text();page.locator('#capacity').fill('10');assert prior!=page.locator('#capLabel').inner_text()
            with page.expect_download() as dl:page.click('#export')
            assert dl.value.suggested_filename=='eligible_unknown_scores.csv'
        if name=='Campaign lab':
            page.locator('#uplift').fill('0');assert 'RM -2,000' in page.locator('#economics').inner_text()
            page.get_by_role('button',name='Upside',exact=True).click();assert 'RM 2,000' in page.locator('#economics').inner_text()
    page.set_viewport_size({'width':390,'height':844});page.get_by_role('button',name='Executive overview',exact=True).click()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    page.screenshot(path=str(ROOT/'assets/dashboard-mobile.png'),full_page=True)
    assert not errors,errors
    browser.close()
    print('Browser QA passed: 6 pages, device filter, reset, capacity slider, CSV download, campaign inputs and mobile width; no JS errors.')
