"""Check the exact README picture markup in a browser, including GIF playback."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
import tempfile,re

root=Path(__file__).resolve().parents[1];out=root/'browser-captures';out.mkdir(exist_ok=True)
readme=(root/'README.md').read_text()
markup=re.sub(r'(src(?:set)?=")(assets/[^"]+)(")',lambda m:m[1]+(root/m[2]).as_uri()+m[3],readme)
doc='<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0;padding:24px;background:white}img{width:100%;height:auto;display:block}main{max-width:896px;margin:auto}</style><main>'+markup+'</main>'
with tempfile.TemporaryDirectory() as temp:
    path=Path(temp)/'preview.html';path.write_text(doc)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        cases=[('desktop',1120,940,'no-preference','last-signal.gif'),('mobile',390,900,'no-preference','last-signal-mobile.gif'),('desktop-still',1120,940,'reduce','last-signal-still.png'),('mobile-still',390,900,'reduce','last-signal-mobile-still.png')]
        for name,w,h,motion,expected in cases:
            page=browser.new_page(viewport={'width':w,'height':h},reduced_motion=motion)
            req=[];errs=[]
            page.on('request',lambda r:req.append(r.url));page.on('pageerror',lambda e:errs.append(str(e)))
            page.goto(path.as_uri());page.wait_for_load_state('load')
            im=page.locator('img')
            assert im.evaluate('(e)=>e.currentSrc').endswith(expected)
            assert im.evaluate('(e)=>e.complete&&e.naturalWidth>0')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            a=im.screenshot();page.wait_for_timeout(850);b=im.screenshot()
            if motion=='reduce':
                assert a==b
            else:
                assert a!=b
                # Verify multiple later cinematic beats in actual browser playback;
                # the exact decoded timecode/content parity is checked by verify.py.
                page.wait_for_timeout(5000)
                repair=im.screenshot();assert repair!=a and repair!=b
                page.screenshot(path=str(out/f'{name}-repair.png'),full_page=True)
                page.wait_for_timeout(8000)
                station=im.screenshot();assert station!=repair
                page.screenshot(path=str(out/f'{name}-station.png'),full_page=True)
                page.wait_for_timeout(3500)
                finale=im.screenshot();assert finale!=station
                page.screenshot(path=str(out/f'{name}-finale.png'),full_page=True)
            assert not errs and not any(u.startswith(('http:','https:')) for u in req)
            page.screenshot(path=str(out/f'{name}.png'),full_page=True)
            print('PASS',name,'expected responsive source, no overflow, motion mode, no external requests')
            page.close()
        browser.close()
