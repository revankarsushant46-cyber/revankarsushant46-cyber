"""Decode every GIF frame; compare timeline with original source and check black/white only."""
from pathlib import Path
from bisect import bisect_right
from PIL import Image
from build_assets import scene,FPS,DELAY,dimensions
import re
root=Path(__file__).resolve().parents[1]
readme=(root/'README.md').read_text()
assert readme.count('<picture>')==1 and readme.count('<img ')==1 and readme.count('<source ')==3
assert all(s in readme for s in ('Sushant R Revankar','RV College of Engineering','Second-year CSE','Art and technology are more fun together.'))
assert not any(s in readme.lower() for s in ('github.com','http','project'))
assert set(re.findall(r'(?:src|srcset)="([^"]+)"',readme))=={str(p.relative_to(root)) for p in (root/'assets').iterdir()}
ends=[];end=0
for delay in DELAY:end+=delay;ends.append(end)
assert end==16000
times=[0,750,2750,4250,6250,8750,10250,11250,13250,15250]
for mobile in (False,True):
    suffix='-mobile' if mobile else ''
    im=Image.open(root/'assets'/f'after-midnight-flight{suffix}.gif')
    assert im.size==tuple(v*2 for v in dimensions(mobile)) and im.info['loop']==0
    assert 260<=im.n_frames<=320
    first=im.convert('RGB');last=None;elapsed=0;maximum=0;found=set();parity=[]
    rect=(0,0,840,(91 if mobile else 75)*2)
    identity=first.crop(rect)
    for i in range(im.n_frames):
        im.seek(i); delay=im.info['duration'];assert delay>0
        maximum=max(maximum,delay);frame=im.convert('RGB')
        colors=frame.getcolors(3)
        assert colors is not None and {c for _,c in colors} <= {(0,0,0),(255,255,255)},i
        assert frame.crop(rect).tobytes()==identity.tobytes()
        for beat in times:
            if elapsed<=beat<elapsed+delay:
                intended=bisect_right(ends,beat)
                expected=scene(intended/FPS,mobile).resize(im.size,Image.Resampling.NEAREST).convert('RGB')
                assert frame.tobytes()==expected.tobytes(),(suffix,beat,intended)
                found.add(beat);parity.append(frame.tobytes())
        elapsed+=delay;last=frame
    assert elapsed==16000 and maximum<=150,(elapsed,maximum)
    assert found==set(times) and len(set(parity))==len(times)
    assert last is not None and first.tobytes()==last.tobytes()
    still=Image.open(root/'assets'/f'after-midnight-flight{suffix}-still.png').convert('RGB')
    assert still.size==im.size
    assert still.tobytes()==scene(7,mobile).resize(im.size,Image.Resampling.NEAREST).convert('RGB').tobytes()
    print('PASS',suffix or 'desktop',im.n_frames,'encoded frames, exactly 16s, maximum pause',maximum,'ms, ten exact moments and matching first/last frame')
from build_assets import pose
samples=[pose(i/FPS) for i in range(len(DELAY))]
assert min(x[2] for x in samples)<-.95 and max(x[2] for x in samples)>.95
assert min(x[3] for x in samples)<.8 and max(x[3] for x in samples)>1.2
assert max(abs(x[4]) for x in samples)>25
assert max(x[5] for x in samples)>150 and min(x[5] for x in samples)<-150
assert sum(not x[7] for x in samples)>=80
assert abs(samples[0][0]-samples[-1][0])<1 and abs(samples[0][1]-samples[-1][1])<1
print('PASS choreography: front/back depth, bank, reverse bursts, and deliberate hover intervals')
