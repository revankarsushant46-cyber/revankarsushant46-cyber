"""Decode every frame of the shipped films; verify original grid and exact timeline."""
from pathlib import Path
from PIL import Image,ImageChops
from bisect import bisect_right
from build_assets import scene,FPS,DELAY,dimensions
import re

root=Path(__file__).resolve().parents[1]
readme=(root/'README.md').read_text()
assert readme.count('<picture>')==1 and readme.count('<img ')==1 and readme.count('<source ')==3
assert all(s in readme for s in ('Sushant R Revankar','RV College of Engineering','Second-year CSE','Art and technology are more fun together.'))
assert "github.com" not in readme and "http" not in readme and "project" not in readme.lower()
assert set(re.findall(r'(?:src|srcset)="([^"]+)"',readme))=={str(p.relative_to(root)) for p in (root/'assets').iterdir()}
logical_ends=[];end=0
for delay in DELAY:end+=delay;logical_ends.append(end)
assert end==20000
# Ten meaningful story beats: exact encoded frames have to match created source timecodes.
times=[500,3500,5500,7500,9500,11500,14000,16125,17875,19125]
for mobile in (False,True):
    suffix='-mobile' if mobile else ''
    p=root/'assets'/f'last-signal{suffix}.gif'
    im=Image.open(p)
    assert im.size==tuple(v*3 for v in dimensions(mobile))
    assert im.info['loop']==0
    assert 130<=im.n_frames<=160
    first=im.convert('RGB'); last=None; elapsed=0; max_delay=0; found=set(); parity=[]
    # Identity name/college/year stays completely stable throughout. Dithered end transition restores opening.
    identity_rect=(7*3,7*3,125*3,35*3) if not mobile else (7*3,7*3,132*3,42*3)
    identity=first.crop(identity_rect)
    for i in range(im.n_frames):
        im.seek(i)
        delay=im.info['duration']; assert delay>0
        max_delay=max(max_delay,delay)
        frame=im.convert('RGB')
        colors=frame.getcolors(3)
        assert colors is not None and {c for _,c in colors} <= {(0,0,0),(255,255,255)}
        assert frame.crop(identity_rect).tobytes()==identity.tobytes()
        for beat in times:
            if elapsed<=beat<elapsed+delay:
                intended_index=bisect_right(logical_ends,beat)
                expected=scene(intended_index/FPS,mobile).resize(im.size,Image.Resampling.NEAREST).convert('RGB')
                assert frame.tobytes()==expected.tobytes(),(suffix,beat,intended_index)
                found.add(beat);parity.append(frame.tobytes())
        elapsed+=delay;last=frame
    assert elapsed==20000 and max_delay<=500,(elapsed,max_delay)
    assert found==set(times)
    assert len(set(parity))==len(times),'Distinct story beats must differ'
    assert last is not None and first.tobytes()==last.tobytes()
    still=Image.open(root/'assets'/f'last-signal{suffix}-still.png').convert('RGB')
    assert still.size==im.size
    assert still.tobytes()==scene(7.5,mobile).resize(im.size,Image.Resampling.NEAREST).convert('RGB').tobytes()
    print('PASS',suffix or 'desktop',im.n_frames,'encoded frames, exactly 20s, largest pause',max_delay,'ms, ten exact story moments and seamless loop')
