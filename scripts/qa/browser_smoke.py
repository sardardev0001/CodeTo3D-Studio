"""Opt-in browser smoke; requires playwright and installed Chromium.
Run after `python -m pip install playwright` and `python -m playwright install chromium`.
Only creates an isolated temporary workspace and runs the trusted bundled Native template.
"""
import os, socket, subprocess, sys, tempfile, time, urllib.request
from playwright.sync_api import sync_playwright


def main():
    with tempfile.TemporaryDirectory(prefix='codeto3d-smoke-') as workspace:
        with socket.socket() as s:
            s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
        url=f'http://127.0.0.1:{port}'
        proc=subprocess.Popen([sys.executable,'-m','codeto3d.cli','--no-browser','--workspace',workspace,'--port',str(port)])
        try:
            for _ in range(100):
                try:
                    with urllib.request.urlopen(url+'/health',timeout=1): break
                except OSError: time.sleep(.1)
            else: raise RuntimeError('Core not ready')
            with sync_playwright() as pw:
                executable=os.environ.get('CODETO3D_CHROMIUM')
                browser=pw.chromium.launch(headless=True,**({'executable_path':executable} if executable else {}))
                try:
                    page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':900})
                    page.on('dialog',lambda dialog: dialog.accept())
                    page.goto(url,timeout=10000)
                    page.locator('#new').click(); page.locator('#create-form button[type=button] + button').click()
                    page.locator('#build').click(); page.wait_for_function("document.querySelector('#job').textContent === 'SUCCESS'",timeout=20000)
                    page.wait_for_function("document.querySelector('#object-count').textContent === '28'",timeout=10000)
                    page.locator('#wire').click(); assert page.locator('#wire').get_attribute('aria-pressed')=='true'
                    page.locator('#theme').click(); assert 'light' in (page.locator('body').get_attribute('class') or '')
                    page.locator('#lang').select_option('fa'); assert page.locator('html').get_attribute('dir')=='rtl'
                    with page.expect_download(timeout=10000) as download:
                        page.locator('#exports button',has_text='GLB').click()
                    assert download.value.path().read_bytes()[:4]==b'glTF'
                    print('Browser smoke: PASS')
                finally: browser.close()
        finally:
            proc.terminate(); proc.wait(timeout=10)

if __name__=='__main__': main()
