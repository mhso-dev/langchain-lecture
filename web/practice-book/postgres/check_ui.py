"""Optional local-browser verification; needs Playwright Chromium installed."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1050},device_scale_factor=1)
    page.goto('http://127.0.0.1:18581',wait_until='networkidle')
    page.get_by_text('1,976건',exact=True).wait_for(timeout=30000)
    page.get_by_text('현재 결과 CSV 다운로드',exact=True).wait_for(timeout=30000)
    page.screenshot(path=str(ROOT/'evidence/explorer.png'),full_page=True)
    assert page.get_by_text('현재 결과 CSV 다운로드',exact=True).count()==1
    page.get_by_role('combobox').nth(0).click()
    page.get_by_role('option',name='6월',exact=True).click()
    page.wait_for_timeout(700)
    # June seeded reservations are independently counted from the CSV.
    import csv
    sessions={r['session_id']:r for r in csv.DictReader((ROOT/'data/sessions.csv').open())}
    june=sum(sessions[r['session_id']]['starts_at'].startswith('2026-06') for r in csv.DictReader((ROOT/'data/reservations.csv').open()))
    page.get_by_text(f'{june:,}건',exact=True).wait_for(timeout=10000)
    with page.expect_download() as download_info: page.get_by_text('현재 결과 CSV 다운로드',exact=True).click()
    download=download_info.value
    download.save_as(ROOT/'evidence/explorer-june-download.csv')
    assert len(list(csv.DictReader((ROOT/'evidence/explorer-june-download.csv').open(encoding='utf-8-sig'))))==june
    page.screenshot(path=str(ROOT/'evidence/explorer-june.png'),full_page=True)
    page.goto((ROOT/'index.html').as_uri(),wait_until='load')
    assert page.locator('section[id^="m"]').count()==19 # missions + 18 individual missions
    page.screenshot(path=str(ROOT/'evidence/index-desktop.png'),full_page=True)
    page.screenshot(path=str(ROOT/'evidence/index-desktop-top.png'))
    page.set_viewport_size({'width':390,'height':844})
    page.screenshot(path=str(ROOT/'evidence/index-mobile.png'),full_page=True)
    overflow=page.evaluate('document.documentElement.scrollWidth > window.innerWidth')
    assert not overflow,'mobile horizontal overflow'
    for page_name,track in [('solutions','answers'),('students','starter')]:
        page.goto((ROOT/f'{page_name}.html').as_uri(),wait_until='load')
        assert page.locator('.cell').filter(has_text='= review_result(').count()==18
        assert page.locator('.cell').filter(has_text='= compare_claims(').count()==18
        page.set_viewport_size({'width':1200,'height':1000})
        target=page.locator('.cell').filter(has_text='print(json.dumps(comparison_13')
        target.screenshot(path=str(ROOT/f'evidence/{track}-model-comparison.png'))
        page.locator('.cell').filter(has_text='print(json.dumps(comparison_15').screenshot(path=str(ROOT/f'evidence/{track}-model-mismatch.png'))
        page.set_viewport_size({'width':390,'height':844})
        assert not page.evaluate('document.documentElement.scrollWidth > window.innerWidth')
    page.goto((ROOT/'model-review-notes.html').as_uri(),wait_until='load')
    page.set_viewport_size({'width':390,'height':844})
    assert not page.evaluate('document.documentElement.scrollWidth > window.innerWidth')
    page.set_viewport_size({'width':1200,'height':1000})
    page.screenshot(path=str(ROOT/'evidence/model-review-notes.png'),full_page=True)
    browser.close()
(ROOT/'evidence/ui-verification.json').write_text(json.dumps({'model_calls_visible':36,'comparison_cells_visible':36,'model_pages_mobile_overflow':False,'initial_reservations':1976,'june_reservations':june,'download_rows':june,'month_filter':True,'csv_download':True,'mobile_width':390,'mobile_horizontal_overflow':overflow},indent=2)+'\n')
