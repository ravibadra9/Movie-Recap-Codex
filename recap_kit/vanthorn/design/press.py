"""Typeset the Vanthorn design screens with a local Chromium (Edge if present, else Playwright's Chromium)."""
from pathlib import Path
import subprocess, sys
from playwright.sync_api import sync_playwright

R = Path(__file__).resolve().parent
ARGS = ['--allow-file-access-from-files']
p = sync_playwright().start()


def _launch():
    try:
        return p.chromium.launch(headless=True, channel='msedge', args=ARGS)
    except Exception:
        try:
            return p.chromium.launch(headless=True, args=ARGS)
        except Exception:
            subprocess.run([sys.executable, '-m', 'playwright', 'install', 'chromium'], check=True)
            return p.chromium.launch(headless=True, args=ARGS)


browser = _launch()
page = browser.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=1)
page.goto((R / 'canvas.html').as_uri())


def paint(js, w, h, path):
    page.set_viewport_size(dict(width=w, height=h))
    page.evaluate('''async ()=>{document.body.innerHTML=grunge+(''' + js + ''');await Promise.all(Array.from(document.querySelectorAll('.film')).map(n=>new Promise(res=>{let a=new Image();a.onload=a.onerror=res;a.src=n.style.backgroundImage.slice(5,-2)})));await Promise.all(Array.from(document.images).map(i=>i.decode()));await document.fonts.ready}''')
    page.wait_for_timeout(45)
    page.screenshot(path=path, quality=95, type='jpeg')


def finish():
    browser.close()
    p.stop()
