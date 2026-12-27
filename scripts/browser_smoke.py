"""Exercise the exact README picture source choices and rendered animated pixel art."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
from io import BytesIO
import tempfile,re

root=Path(__file__).resolve().parents[1]
out=root/'browser-captures';out.mkdir(exist_ok=True)
readme=(root/'README.md').read_text()
markup=re.sub(r'(src(?:set)?=")(assets/[^"]+)(")',lambda m:m[1]+(root/m[2]).as_uri()+m[3],readme)
doc='<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0;padding:24px;background:white}img{width:100%;height:auto;display:block}main{max-width:896px;margin:auto}</style><main>'+markup+'</main>'
def crop(b,y0,y1):
    im=Image.open(BytesIO(b)).convert('RGB'); w,h=im.size
    return im.crop((0,int(y0*h),w,int(y1*h)))
def exact_binary(b):
    pixels=Image.open(BytesIO(b)).convert('RGB').getcolors(maxcolors=10)
    assert pixels is not None and set(col for _,col in pixels)<= {(0,0,0),(255,255,255)},pixels
with tempfile.TemporaryDirectory() as temp:
    path=Path(temp)/'preview.html';path.write_text(doc)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        cases=[('desktop',1120,900,'no-preference','pixel-studio.svg'),('mobile',390,900,'no-preference','pixel-studio-mobile.svg'),('desktop-still',1120,900,'reduce','pixel-studio-still.svg'),('mobile-still',390,900,'reduce','pixel-studio-mobile-still.svg')]
        for name,w,h,motion,expected in cases:
            page=browser.new_page(viewport={'width':w,'height':h},reduced_motion=motion)
            req=[];errs=[]
            page.on('request',lambda r:req.append(r.url));page.on('pageerror',lambda e:errs.append(str(e)))
            page.goto(path.as_uri());page.wait_for_load_state('load')
            im=page.locator('img')
            assert im.evaluate('(e)=>e.currentSrc').endswith(expected)
            assert im.evaluate('(e)=>e.complete&&e.naturalWidth>0')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            # Header must remain pixel-identical, stage must change on animated version.
            a=im.screenshot()
            page.wait_for_timeout(800)
            b=im.screenshot()
            exact_binary(a);exact_binary(b)
            assert crop(a,0,.28).tobytes()==crop(b,0,.28).tobytes()
            if motion=='reduce':
                assert a==b
            else:
                assert a!=b
                # Capture different slideshow line and advanced build stage.
                page.wait_for_timeout(4300)
                c=im.screenshot()
                exact_binary(c)
                assert crop(a,.91,1).tobytes()!=crop(c,.91,1).tobytes()
            assert not errs and not any(u.startswith(('http:','https:')) for u in req)
            page.screenshot(path=str(out/f'{name}.png'),full_page=True)
            print('PASS',name,'exact binary render, expected motion, appropriate responsive asset, no external requests')
            page.close()
        browser.close()
