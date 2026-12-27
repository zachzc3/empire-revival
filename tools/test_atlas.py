"""Run with Python Playwright and Chromium against a local static server."""
import os
import sys
from playwright.sync_api import sync_playwright

root = (sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/').rstrip('/') + '/'
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None)
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(root + '#roman?groups=11')
    page.wait_for_selector('#summary .val')
    assert page.is_checked('#groups input:not(:disabled)')
    page.click('#groups input:not(:disabled)')
    assert page.inner_text('#summary .val') == '535M'
    page.click('#tlPlay')
    page.wait_for_url('**/#rome117')
    page.click('#tlPlay')
    assert 'AD 117' in page.title()
    page.goto(root + '#compare/roman/mongol')
    page.click('.overlap summary')
    page.wait_for_selector('.overlap .held')
    page.goto(root + '#places')
    page.fill('#discover input', 'Rome')
    page.wait_for_selector('#matches a[href="#rome117"]')
    page.goto(root + '#build')
    for code in ['ITA', 'FRA']:
        page.check(f'#choices input[value="{code}"]')
    page.click('.buildbar button')
    page.wait_for_selector('#summary .val')
    assert 'Custom empire' in page.title()
    page.goto(root + '#rankings')
    ids = page.locator('#ranking a').evaluate_all('links => links.map(a => a.hash)')
    assert len(ids) >= 55
    for width in (375, 1360):
        page.set_viewport_size({'width': width, 'height': 820})
        for fragment in ids:
            page.goto(root + fragment)
            page.wait_for_function('id => cur?.id === id && lastO.pop > 0', arg=fragment[1:])
            assert page.evaluate('document.body.scrollWidth <= innerWidth'), (width, fragment)
    assert not errors, errors
    browser.close()
