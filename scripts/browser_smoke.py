"""Test the repository-local SVGs as HTML img elements (the profile README format)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile

root = Path(__file__).resolve().parents[1]
out = root / 'browser-captures'
out.mkdir(exist_ok=True)
profile = (root/'README.md').read_text()
import re
imgs = re.findall(r'<img\s+src="([^"]+)"[^>]*alt="([^"]+)"', profile)
template = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Profile artwork test</title><style>
body{background:#fff;color:#1f2328;font:16px/1.55 Arial,sans-serif;margin:0}.view{max-width:896px;padding:24px;margin:auto}img{width:100%;height:auto;display:block;margin:16px 0}h2{margin-top:28px;border-bottom:1px solid #d1d9e0}p{margin:10px 0 20px}@media(prefers-color-scheme:dark){body{background:#0d1117;color:#e6edf3}h2{border-color:#30363d}}</style>
<div class="view">"""
import html
template += f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="{(root/"assets/studio-still.svg").as_uri()}"><img src="{(root/imgs[0][0]).as_uri()}" alt="{html.escape(imgs[0][1],quote=True)}"></picture><p>Graphics, AI infrastructure and developer tools.</p><h2>Selected work</h2>'
for src, alt in imgs[1:]:
    template += f'<img src="{(root/src).as_uri()}" alt="{html.escape(alt,quote=True)}"><p>{html.escape(alt)}</p>'
template += '</div>'
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp) / 'preview.html'
    p.write_text(template)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        for name,dim,scheme,reduced in [('desktop',{'width':1120,'height':900},'light','no-preference'),('mobile',{'width':390,'height':844},'dark','reduce')]:
            page=browser.new_page(viewport=dim,color_scheme=scheme,reduced_motion=reduced)
            errors=[]
            requests=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('request',lambda r:requests.append(r.url))
            page.goto(p.as_uri())
            page.wait_for_load_state('load')
            result=page.evaluate('''() => [...document.images].map(img=>({src:img.getAttribute('src'),width:img.naturalWidth,visible:img.getBoundingClientRect().width}))''')
            assert len(result)==5 and all(x['width']==960 and 0<x['visible']<=dim['width'] for x in result)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            first=page.locator('img').first
            expected = 'studio-still.svg' if reduced == 'reduce' else 'studio.svg'
            assert first.evaluate('(e) => e.currentSrc').endswith(expected), 'Picture must select the appropriate motion asset'
            initial=first.screenshot()
            page.wait_for_timeout(700)
            second=first.screenshot()
            if reduced=='reduce':
                assert initial==second, 'Reduced motion must remain static'
            else:
                assert initial!=second, 'Hero should animate'
            assert not errors
            assert not any(u.startswith(('https:', 'http:')) for u in requests)
            page.screenshot(path=str(out/f'{name}.png'),full_page=True)
            print(f'PASS {name}: all five images loaded, no overflow, no network, motion mode verified')
            page.close()
        browser.close()
