from pathlib import Path
import re,xml.etree.ElementTree as ET
from PIL import Image
root=Path(__file__).resolve().parents[1]
readme=(root/'README.md').read_text()
assert readme.count('<picture>')==1 and readme.count('<img ') == 1
assert readme.count('<source ') == 3
assert all(s in readme for s in ('Sushant R Revankar','RV College of Engineering','Second-year CSE','Art and technology are more fun together.'))
assert 'github.com' not in readme and 'http' not in readme and 'project' not in readme.lower()
files=sorted((root/'assets').glob('*.svg'))
assert len(files)==4
assert {str(p.relative_to(root)) for p in files}==set(re.findall(r'(?:src|srcset)="([^"]+)"',readme))
svg='{http://www.w3.org/2000/svg}'
for p in files:
    tree=ET.parse(p); node=tree.getroot()
    assert node.tag==svg+'svg' and node.attrib['shape-rendering']=='crispEdges'
    assert node.find(svg+'title').text=='Sushant R Revankar'
    assert node.find(svg+'desc') is not None
    for e in node.iter():
        assert e.tag.removeprefix(svg) in {'svg','title','desc','rect','path','style','defs','use'}
        for k,v in e.attrib.items():
            assert not k.lower().startswith('on')
            assert not any(t in v for t in ('https:','http:','javascript:'))
            if k in ('fill','stroke'): assert v in ('#ffffff','#000000')
            if k in ('href','xlink:href'): assert v.startswith('#')
            assert k not in ('opacity','fill-opacity','stroke-opacity')
    styles=node.find(svg+'style')
    if 'still' in p.name:
        assert styles is None
    else:
        assert 'prefers-reduced-motion' in styles.text
        assert 'opacity' not in styles.text and 'steps(1,end)' in styles.text
        assert sum('scene' in e.attrib.get('class','').split() for e in node.iter())==24
        assert sum('thought' in e.attrib.get('class','').split() for e in node.iter())==39
for f in ('still-preview.png','mobile-preview.png'):
    p=root/f
    if p.exists():
        assert set(Image.open(p).getdata()) <= {0,255}
print('PASS: one profile panel, four local responsive assets, binary palette, no projects, motion frames and static fallback.')
