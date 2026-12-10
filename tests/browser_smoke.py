"""Optional Chromium end-to-end smoke test. Requires Playwright and a running server."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = os.getenv('TEAMDOCS_TEST_URL', 'http://127.0.0.1:8765')
SCREENSHOTS = Path(__file__).resolve().parents[1] / 'screenshots'


def sign_in(page, name):
    page.get_by_role('button', name=name, exact=True).click()
    page.get_by_role('button', name='Sign in').click()
    expect(page.locator('#workspace')).to_be_visible()


def run():
    with sync_playwright() as p:
        executable = os.getenv('CHROMIUM_PATH')
        browser = p.chromium.launch(executable_path=executable, args=['--no-sandbox'])
        page = browser.new_page(viewport={'width':1440,'height':900})
        errors=[]
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(BASE)
        expect(page.locator('#login-screen')).to_be_visible()
        if os.getenv('CAPTURE_SCREENSHOTS'): page.screenshot(path=str(SCREENSHOTS/'01-login.png'))
        sign_in(page,'Alice')
        page.get_by_role('button', name='New document').click()
        page.locator('#doc-title').fill('Product planning notes')
        editor=page.locator('#editor')
        editor.click(); page.keyboard.type('Project overview')
        page.locator('[data-value=h1]').click()
        page.keyboard.press('End'); page.keyboard.press('Enter')
        page.locator('[data-value=p]').click()
        page.keyboard.type('A focused plan for the next release.')
        page.keyboard.press('Enter'); page.locator('[data-command=bold]').click(); page.keyboard.type('Priorities'); page.locator('[data-command=bold]').click()
        page.keyboard.press('Enter'); page.locator('[data-command=insertUnorderedList]').click(); page.keyboard.type('Validate sharing flow'); page.keyboard.press('Enter'); page.keyboard.type('Review feedback')
        page.get_by_role('button',name='Save changes').click(); expect(page.locator('#save-status')).to_have_text('All changes saved')
        expect(editor.locator('h1')).to_have_text('Project overview'); expect(editor.locator('ul li')).to_have_count(2)
        assert editor.locator('b,strong').count() >= 1
        if os.getenv('CAPTURE_SCREENSHOTS'): page.screenshot(path=str(SCREENSHOTS/'02-editor.png'))
        page.get_by_role('button',name='Share',exact=True).click(); page.locator('#share-email').fill('bob@example.com'); page.get_by_role('button',name='Grant access').click(); expect(page.locator('#share-list')).to_contain_text('Bob Patel')
        page.locator('#share-email').fill('carol@example.com'); page.locator('#share-role').select_option('viewer'); page.get_by_role('button',name='Grant access').click(); expect(page.locator('#share-list')).to_contain_text('Carol Chen')
        if os.getenv('CAPTURE_SCREENSHOTS'): page.screenshot(path=str(SCREENSHOTS/'03-sharing.png'))
        page.get_by_role('button',name='Close sharing dialog').click(); page.get_by_role('button',name='Back to documents').click()
        expect(page.get_by_role('button',name='Product planning notes',exact=False)).to_be_visible()
        page.locator('#file-input').set_input_files({'name':'Meeting notes.txt','mimeType':'text/plain','buffer':b'Meeting notes\nNext steps'})
        expect(editor).to_contain_text('Next steps'); expect(page.locator('#doc-title')).to_have_value('Meeting notes')
        page.get_by_role('button',name='Back to documents').click(); expect(page.locator('#total-count')).to_have_text('2')
        if os.getenv('CAPTURE_SCREENSHOTS'): page.screenshot(path=str(SCREENSHOTS/'04-dashboard.png'))
        page.reload(); expect(page.locator('#total-count')).to_have_text('2')
        page.get_by_role('button',name='Sign out').click(); sign_in(page,'Bob'); page.get_by_role('button',name='Shared with me').click(); page.get_by_role('button',name='Product planning notes',exact=False).click(); expect(editor).to_have_attribute('contenteditable','true'); expect(page.locator('#share-button')).to_be_hidden()
        page.locator('#doc-title').fill('Updated product planning notes'); page.get_by_role('button',name='Save changes').click(); expect(page.locator('#save-status')).to_have_text('All changes saved'); page.get_by_role('button',name='Sign out').click(); sign_in(page,'Carol'); page.get_by_role('button',name='Updated product planning notes',exact=False).click(); expect(editor).to_have_attribute('contenteditable','false'); expect(page.locator('#viewer-banner')).to_be_visible(); expect(page.locator('#save-button')).to_be_hidden()
        assert not errors, errors
        browser.close()
        print('Browser smoke test passed: login, rich text, import, refresh, sharing, editor and viewer roles.')


if __name__=='__main__': run()
