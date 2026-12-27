from pathlib import Path
import re
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

root = Path(__file__).resolve().parents[1]
readme = (root / 'README.md').read_text()
images = re.findall(r'<img\s+src="([^"]+)"[^>]*alt="([^"]+)"', readme)
assets = sorted((root / 'assets').glob('*.svg'))
assert len(images) == 5 and len(assets) == 6
assert '<source media="(prefers-reduced-motion: reduce)" srcset="assets/studio-still.svg"' in readme
assert {p for p, alt in images} | {'assets/studio-still.svg'} == {str(p.relative_to(root)) for p in assets}
assert all(alt.strip() for _, alt in images)
svg = '{http://www.w3.org/2000/svg}'
allowed = {'svg','title','desc','defs','style','linearGradient','radialGradient','stop','filter','feDropShadow','g','path','ellipse','circle','rect','text'}
for p in assets:
    tree = ET.parse(p)
    t = tree.getroot()
    assert t.tag == svg + 'svg'
    assert t.find(svg+'title') is not None and t.find(svg+'desc') is not None
    x,y,w,h = map(float,t.attrib['viewBox'].split())
    assert x==0 and y==0 and w==int(t.attrib['width']) and h==int(t.attrib['height'])
    assert w==960 and h>0
    assert p.stat().st_size < 30000
    ids = [e.attrib['id'] for e in t.iter() if 'id' in e.attrib]
    assert len(ids)==len(set(ids))
    for e in t.iter():
        assert e.tag.removeprefix(svg) in allowed
        for k,v in e.attrib.items():
            assert not k.lower().startswith('on')
            assert 'http:' not in v and 'https:' not in v and 'javascript:' not in v
            for ref in re.findall(r'url\(#([^)]*)\)', v):
                assert ref in ids
    st=t.find(svg+'style').text
    if p.name == 'studio-still.svg':
        assert 'animation' not in st and '@keyframes' not in st
    else:
        assert 'prefers-reduced-motion' in st
    assert '@import' not in st
assert 'http://' not in readme
urls = re.findall(r'https://[^\s)"><]+',readme)
assert all(urlparse(url).netloc == 'github.com' for url in urls)
assert all(urlparse(url).path.startswith('/revankarsushant46-cyber') for url in urls)
assert not any('Liftline' in x or 'local-voice-lab' in x for x in urls)
print(f'PASS: {len(assets)} SVGs; all local, accessible, no scripts/network dependencies; README links restricted to approved public account projects.')
