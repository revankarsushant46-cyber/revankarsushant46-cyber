"""The Last Signal: original, replayable one-bit pixel film.

Timeline: drift (0–4), repair (4–10), transmission (10–13),
orbital awakening (13–17), constellation / return (17–20).
"""
from pathlib import Path
from math import sin,cos,pi,ceil
from random import Random
from PIL import Image, ImageDraw
from pixel_font import text,text_width

ROOT=Path(__file__).resolve().parents[1]
FPS=8
FRAME_COUNT=160
# Alternating 120/130ms GIF delays have exact 20.0s total.
DELAY=[120,130]*80
WALL_W,WALL_H=900,300
RANDOM=Random(182761)
STARS=[(RANDOM.randrange(WALL_W),RANDOM.randrange(WALL_H),RANDOM.choices((1,2,3),weights=(86,11,3))[0],i) for i in range(420)]
BAYER=((0,8,2,10),(12,4,14,6),(3,11,1,9),(15,7,13,5))
SMALL={
'A':'010/101/111/101/101','B':'110/101/110/101/110','C':'011/100/100/100/011','D':'110/101/101/101/110','E':'111/100/110/100/111','F':'111/100/110/100/100','G':'011/100/101/101/011','H':'101/101/111/101/101','I':'111/010/010/010/111','J':'001/001/001/101/010','K':'101/101/110/101/101','L':'100/100/100/100/111','M':'101/111/111/101/101','N':'101/111/111/111/101','O':'010/101/101/101/010','P':'110/101/110/100/100','Q':'010/101/101/111/011','R':'110/101/110/101/101','S':'011/100/010/001/110','T':'111/010/010/010/010','U':'101/101/101/101/111','V':'101/101/101/101/010','W':'101/101/111/111/101','X':'101/101/010/101/101','Y':'101/101/010/010/010','Z':'111/001/010/100/111',' ':'00/00/00/00/00','-':'000/000/111/000/000','.':'0/0/0/0/1'
}
def tiny(im,x,y,s):
    d=ImageDraw.Draw(im)
    for c in s.upper():
        lines=SMALL[c].split('/')
        for dy,row in enumerate(lines):
            for dx,v in enumerate(row):
                if v=='1':d.point((x+dx,y+dy),fill=1)
        x+=len(lines[0])+1

def clamp(x):return min(1,max(0,x))
def ease(x):
    x=clamp(x); return x*x*(3-2*x)
def mix(a,b,t):return a+(b-a)*clamp(t)
def ip(x):return int(round(x))

def camera(t,mobile):
    # Continuous camera trajectory. Portrait uses a narrower window on the same world.
    cx=125;cy=150;vw=240
    if t<4:
        q=ease(t/4);cx=mix(125,215,q);cy=mix(150,139,q);vw=mix(248,152,q)
    elif t<10:
        q=ease((t-4)/2);cx=mix(215,228,q);cy=139;vw=mix(152,144,q)
    elif t<13:
        q=ease((t-10)/3);cx=mix(228,525,q);cy=mix(139,145,q);vw=mix(144,248,q)
    elif t<17:
        q=ease((t-13)/2.7);cx=mix(525,532,q);cy=mix(145,139,q);vw=mix(248,200,q)
    else:cx=532;cy=139;vw=200
    if mobile:vw=max(133,vw*.86)
    return cx,cy,vw

def starfield(im,t):
    d=ImageDraw.Draw(im)
    for x,y,size,index in STARS:
        # Major stars are persistent; just a sparse twinkle pair changes.
        d.point((x,y),fill=1)
        if size>=2:d.point((x+1,y),fill=1)
        if size==3:
            d.line((x-1,y,x+1,y),fill=1)
            d.line((x,y-1,x,y+1),fill=1)
            if (index+int(t*2))%7==0:
                d.point((x+2,y),fill=1);d.point((x,y-2),fill=1)
    # Planet crescent below the action; authentic stair-step surface.
    d.ellipse((78,242,258,420),fill=0,outline=1)
    d.arc((79,244,255,416),207,330,fill=1)
    for x,y in [(91,277),(115,255),(142,248),(151,249),(181,250),(203,257),(223,268),(238,286)]:
        d.point((x,y),fill=1)
    # Distant tiny planet near the station, mostly black.
    d.ellipse((565,32,580,47),outline=1,fill=0);d.arc((567,34,580,47),245,80,fill=1)
    d.line((564,42,582,37),fill=1)

def ornament(d,x,y):
    d.line((x-2,y,x+2,y),fill=1);d.line((x,y-2,x,y+2),fill=1)
    d.point((x,y),fill=1)

def astronaut(im,x,y,t,work):
    # Small original pixel astronaut, right-facing, expressive visor and soft suit.
    x,y=ip(x),ip(y); d=ImageDraw.Draw(im)
    def p(a,b):return (x+a,y+b)
    def poly(points,fill=0):d.polygon([p(*q) for q in points],fill=fill,outline=1)
    def ln(points,w=1,c=1):d.line([p(*q) for q in points],fill=c,width=w)
    def box(a,b,c,e,fill=0):d.rectangle((x+a,y+b,x+c,y+e),fill=fill,outline=1)
    # Pack, stout life-support module and a short aerial.
    poly([(3,14),(7,11),(10,13),(10,25),(3,26),(1,22),(1,17)])
    ln([(3,16),(3,23)]);ln([(5,15),(8,15)])
    ln([(4,13),(2,8),(1,8)])
    # suit body, panels, striped cuffs and foot outline.
    poly([(10,15),(19,14),(24,18),(25,27),(21,30),(11,29),(7,24),(8,18)])
    box(13,18,21,24)
    for a,b in [(15,20),(17,20),(19,20),(15,22),(17,22)]:
        d.point(p(a,b),fill=1)
    # helmet shell and black visor with reflected glass stripe.
    poly([(10,3),(15,0),(23,0),(28,4),(30,9),(29,13),(25,17),(15,17),(9,13),(8,7)])
    poly([(15,4),(24,3),(28,7),(28,11),(24,14),(15,13),(13,10),(13,7)])
    ln([(17,5),(24,5),(26,7)])
    d.point(p(21,9),fill=1);d.point(p(24,9),fill=1)
    ln([(23,12),(26,11)])
    ln([(9,7),(9,12),(12,15)],w=2)
    # Rim notches and mechanical backpack strap.
    d.point(p(11,4),fill=1);d.point(p(12,3),fill=1);ln([(11,17),(9,25)])
    # legs during drift subtly tuck and extend; repair braces foot against access panel.
    k=ip(sin(t*2.4)*2)
    if work:
        poly([(11,29),(16,28),(19,33),(15,38),(10,38),(8,35)])
        poly([(17,30),(23,29),(29,31),(32,36),(30,38),(25,37),(22,34),(18,34)])
        ln([(10,35),(15,35)]);ln([(27,35),(31,35)])
    else:
        poly([(10,29),(15,28),(16,34+k),(10,38+k),(5,35+k),(7,31)])
        poly([(17,29),(23,28),(27,32-k),(32,35-k),(30,39-k),(24,36-k),(21,34-k)])
        ln([(6,34+k),(11,36+k)])
    # Arm(s) are deliberately posed by repair progress. Fingers reach hatch and solder point.
    if work is not None and work>=0:
        rise=(0,-2,-4,-1)[min(3,int(work*4))]
        poly([(22,17),(25,17),(30,20),(38,18+rise),(41,20+rise),(39,23+rise),(30,24),(26,22),(23,23)])
        ln([(34,20+rise),(36,22+rise)])
        box(39,18+rise,42,21+rise)
        # slim tool in working glove
        ln([(42,19+rise),(47,16+rise)])
        if .2<work<.85 and int(t*FPS)%3==0:
            ornament(d,x+47,y+16+rise)
    else:
        poly([(21,17),(25,16),(29,19),(33,17+k),(35,19+k),(34,22+k),(29,23),(26,21),(22,23)])
    # rear arm glove
    poly([(8,17),(5,24),(6,28),(10,29),(12,26),(10,24),(11,19)])

def satellite(im,t,repair):
    d=ImageDraw.Draw(im); cx,cy=236,131
    # Satellite fuselage, bevels, vents, broken solar cells.
    d.polygon([(cx-14,cy-11),(cx+8,cy-16),(cx+18,cy-9),(cx+18,cy+11),(cx+1,cy+16),(cx-14,cy+8)],outline=1,fill=0)
    d.line([(cx-14,cy-11),(cx+1,cy-4),(cx+18,cy-9),(cx+1,cy-4),(cx+1,cy+16)],fill=1)
    d.line((cx+5,cy+4,cx+14,cy+1),fill=1);d.line((cx+5,cy+7,cx+14,cy+4),fill=1)
    # Two solar arrays stretch along an axis; only damaged segment reconnects.
    d.line((cx+18,cy,cx+26,cy),fill=1,width=2)
    d.polygon([(cx+26,cy-12),(cx+55,cy-19),(cx+55,cy+8),(cx+26,cy+15)],fill=0,outline=1)
    for k in (9,18):
        d.line((cx+26+k,cy-12-k//4,cx+26+k,cy+15-k//4),fill=1)
    for k in (0,8,16):
        d.line((cx+26,cy-12+k,cx+55,cy-19+k),fill=1)
    # smaller vertical array provides a clear satellite silhouette.
    d.line((cx+5,cy+15,cx+5,cy+20),fill=1,width=2)
    d.polygon([(cx-4,cy+22),(cx+12,cy+18),(cx+12,cy+35),(cx-4,cy+39)],fill=0,outline=1)
    d.line((cx+4,cy+20,cx+4,cy+37),fill=1)
    d.line((cx-4,cy+30,cx+12,cy+26),fill=1)
    # Dish antenna on top: obvious break in the stem until repair.
    if repair<.82:
        d.line((cx+8,cy-15,cx+12,cy-21),fill=1)
        d.line((cx+16,cy-25,cx+20,cy-28),fill=1)
        d.arc((cx+10,cy-41,cx+29,cy-24),342,169,fill=1)
        d.line((cx+12,cy-30,cx+27,cy-31),fill=1)
        if repair>.56:
            # Restore the conductor one pixel at a time.
            for i in range(max(1,ip((repair-.56)/.26*5))):
                d.point((cx+12+i,cy-21-i),fill=1)
    else:
        d.line((cx+8,cy-15,cx+18,cy-28),fill=1,width=2)
        d.arc((cx+10,cy-41,cx+30,cy-23),340,170,fill=1)
        d.line((cx+12,cy-30,cx+27,cy-30),fill=1)
        d.line((cx+19,cy-30,cx+23,cy-37),fill=1);d.point((cx+23,cy-37),fill=1)
    # Access hatch opens, revealing two traces, three pins and a broken latch.
    if .08<repair<.94:
        d.polygon([(cx-16,cy-8),(cx-10,cy-13),(cx-4,cy-17),(cx-10,cy-20),(cx-16,cy-15)],outline=1,fill=0)
        d.rectangle((cx-12,cy-7,cx-1,cy+6),outline=1,fill=0)
        d.rectangle((cx-10,cy-5,cx-7,cy-2),outline=1)
        d.rectangle((cx-6,cy+1,cx-3,cy+4),outline=1)
        route=[(cx-8,cy-3),(cx-6,cy-3),(cx-6,cy-1),(cx-4,cy-1),(cx-4,cy+1)]
        d.point(route[0],fill=1);d.point(route[-1],fill=1)
        if repair>.23:
            n=max(1,ip((repair-.23)/.36*len(route)));d.line(route[:min(len(route),n)],fill=1)
        if repair>.5:
            for i in range(3):d.point((cx-10+i*3,cy+5),fill=1)
    else:
        d.polygon([(cx-12,cy-7),(cx-1,cy-2),(cx-1,cy+7),(cx-12,cy+3)],outline=1,fill=0)
        d.line((cx-8,cy-2,cx-5,cy-1),fill=1)
    # Status indicator is black initially. When repaired, a row of lights survives.
    for i in range(3):
        d.rectangle((cx+5+i*3,cy-4-i,cx+6+i*3,cy-3-i),outline=1,fill=1 if repair>.89 else 0)
    if repair>.89:
        for y in (cy-9,cy-1,cy+6):
            for x in (cx+31,cx+41,cx+51):d.point((x,y-(x-cx-30)//4),fill=1)
    # Concentric packet pulse originates in the repaired dish.
    if t>=9:
        q=(t-9)%1.2
        for j in range(2):
            rr=ip((q+j*.5)%1.2*21)+4
            d.arc((cx+21-rr,cy-33-rr,cx+21+rr,cy-33+rr),-55,40,fill=1)
    return (cx+22,cy-34)

def signal(im,t):
    d=ImageDraw.Draw(im)
    if not 10<=t<13.6:return
    p=clamp((t-10)/3.6);head=ip(mix(258,532,p));yy=ip(mix(97,137,p))
    for trail in range(5):
        x=head-trail*12;y=ip(mix(97,137,clamp((x-258)/274)))
        if x<253:continue
        radius=4+trail*3
        d.arc((x-radius,y-radius,x+radius,y+radius),-76,76,fill=1)
        if trail==0:
            d.rectangle((x-2,y-1,x+2,y+1),fill=1)
            ornament(d,x+2,y)
    if head>280:
        for x in range(max(258,head-55),head-10,9):
            y=ip(mix(97,137,clamp((x-258)/274)))
            d.point((x,y),fill=1)

def station(im,t):
    d=ImageDraw.Draw(im);cx,cy=532,140
    power=clamp((t-13.2)/3.1)
    collapse=clamp((t-17)/1.55)
    if collapse>=1:return
    # Ring is built from interlocking angular segments; during collapse break into stars.
    if t<18.55:
        layer=Image.new('1',im.size,0);d=ImageDraw.Draw(layer)
        # ring structure perimeter, perspective cross-section with a real outer/inner ellipse.
        for a,b in [(67,41),(60,35)]:
            d.ellipse((cx-a,cy-b,cx+a,cy+b),outline=1)
        d.arc((cx-67,cy-35,cx+67,cy+47),0,180,fill=1)
        d.arc((cx-60,cy-29,cx+60,cy+41),0,180,fill=1)
        # pylon braces and alternating broad panel facets.
        nodes=[]
        for k in range(12):
            a=k*pi/6
            ox=ip(cx+64*cos(a));oy=ip(cy+39*sin(a))
            ix=ip(cx+43*cos(a));iy=ip(cy+25*sin(a))
            nodes.append((ox,oy))
            d.line((ox,oy,ix,iy),fill=1)
            d.line((ix,iy,cx+ip(17*cos(a)),cy+ip(12*sin(a))),fill=1)
            # Build a little structural panel around the outer node.
            dx=-sin(a)*5;dy=cos(a)*3
            p=[(ip(ox+dx),ip(oy+dy)),(ip(ox-dx),ip(oy-dy)),(ip(ix-dx),ip(iy-dy)),(ip(ix+dx),ip(iy+dy))]
            d.polygon(p,outline=1,fill=0)
            if k<ip(power*12):
                d.rectangle((ox-2,oy-2,ox+2,oy+2),fill=1)
                for offset in range(3):d.point((ip(mix(ox,ix,offset/3)),ip(mix(oy,iy,offset/3))),fill=1)
            else:
                d.rectangle((ox-2,oy-2,ox+2,oy+2),outline=1,fill=0)
        # Central reactor and supporting solar fins.
        d.polygon([(cx,cy-18),(cx+15,cy-10),(cx+15,cy+9),(cx,cy+18),(cx-15,cy+9),(cx-15,cy-10)],outline=1,fill=0)
        d.polygon([(cx,cy-12),(cx+10,cy-6),(cx+10,cy+6),(cx,cy+12),(cx-10,cy+6),(cx-10,cy-6)],outline=1,fill=0)
        d.line((cx-12,cy,cx+12,cy),fill=1)
        for i in range(ip(power*5)):
            d.rectangle((cx-4+i*2,cy-2,cx-3+i*2,cy+2),fill=1)
        for side in (-1,1):
            xx=cx+side*72
            d.line((cx+side*68,cy,xx,cy),fill=1,width=2)
            d.rectangle((min(xx,xx+side*10),cy-11,max(xx,xx+side*10),cy+11),outline=1,fill=0)
            for yy in (cy-6,cy,cy+6):
                d.line((min(xx,xx+side*10),yy,max(xx,xx+side*10),yy),fill=1)
            if power>.75:d.point((xx+side*7,cy),fill=1)
        # Dissolve the machine through actual binary pixel removal, never alpha.
        if collapse>0:
            mask=layer.load()
            limit=ip(16*(1-collapse))
            for py in range(cy-54,cy+54):
                for px in range(cx-85,cx+85):
                    if BAYER[py%4][px%4]>=limit:mask[px,py]=0
        im.paste(1,mask=layer)
        d=ImageDraw.Draw(im)
    # Lights form a specific constellation (six-point flowering circuit constellation).
    const=[(-52,4),(-29,-31),(5,-46),(36,-29),(55,4),(26,31),(-18,34)]
    stage=clamp((t-15.1)/1.9)
    if stage>0:
        pts=[(ip(cx+x*(1-collapse)),ip(cy+y*(1-collapse))) for x,y in const]
        n=max(1,ip(len(pts)*stage))
        for k in range(n):
            x,y=pts[k]
            ornament(d,x,y)
            if k:d.line((pts[k-1],pts[k]),fill=1)
            if n==len(pts):d.line((pts[-1],pts[0]),fill=1)
        if stage>.68 and collapse<.8:
            for k in (0,2,4,6):d.line((pts[k],(cx,cy)),fill=1)
    # A star concentrates at the center as structure disappears into the sky.
    if collapse>.35:
        size=ip(mix(1,5,collapse))
        d.line((cx-size,cy,cx+size,cy),fill=1,width=1)
        d.line((cx,cy-size,cx,cy+size),fill=1,width=1)
        d.rectangle((cx-1,cy-1,cx+1,cy+1),fill=1)

def world(t):
    im=Image.new('1',(WALL_W,WALL_H),0);starfield(im,t)
    if t<4:
        q=ease(t/4)
        # Clearly cross the empty sky to rendezvous with the satellite.
        x=mix(50,177,q);y=mix(146,125,q)+sin(t*1.9)*3
        astronaut(im,x,y,t,None)
        satellite(im,t,0)
        # A few old trail pixels behind the drifting suit; no propulsion flash.
        d=ImageDraw.Draw(im)
        for k in range(5):
            px=ip(x-6-k*5);py=ip(y+24+sin(t+k)*2)
            d.point((px,py),fill=1)
    else:
        # Access panel repair begins as astronaut brakes just beside it.
        repair=clamp((t-4.4)/4.8)
        if t<11.2: astronaut(im,177,125+sin(t*1.2),t,repair if t<9.4 else None)
        satellite(im,t,repair)
        if t>=10:signal(im,t)
        if t>=10.7:station(im,t)
    return im

def identity(im,mobile):
    d=ImageDraw.Draw(im)
    if mobile:
        # Transparent-feeling black local backing, not a full-width header.
        # Larger portrait text is two lines with source-level pixel glyphs.
        d.rectangle((6,5,136,42),fill=0)
        text(im,8,7,'Sushant R Revankar')
        text(im,8,17,'RV College of')
        text(im,8,25,'Engineering')
        text(im,8,35,'Second-year CSE')
        # tiny line wraps at the left, leaving the right sky entirely open.
        d.rectangle((6,44,132,58),fill=0)
        tiny(im,8,45,'ART AND TECHNOLOGY')
        tiny(im,8,52,'ARE MORE FUN TOGETHER.')
    else:
        d.rectangle((6,5,126,47),fill=0)
        text(im,8,7,'Sushant R Revankar')
        tiny(im,8,18,'RV COLLEGE OF ENGINEERING')
        tiny(im,8,25,'SECOND-YEAR CSE')
        # width of each line intentionally below half the full desktop canvas.
        tiny(im,8,34,'ART AND TECHNOLOGY ARE')
        tiny(im,8,41,'MORE FUN TOGETHER.')

def dimensions(mobile):
    return (180,245) if mobile else (240,190)

def scene(t,mobile):
    w,h=dimensions(mobile)
    cx,cy,vw=camera(t,mobile)
    vh=vw*h/w
    im=world(t)
    bounds=(ip(cx-vw/2),ip(cy-vh/2),ip(cx+vw/2),ip(cy+vh/2))
    canvas=im.crop(bounds).resize((w,h),Image.Resampling.NEAREST)
    # Shooting star traverses the black sky after the orbital constellation has collapsed.
    if t>=18.55:
        q=clamp((t-18.55)/1.35);d=ImageDraw.Draw(canvas)
        sx=ip(mix(w*.55,w*1.17,q));sy=ip(mix(h*.50,h*.13,q))
        for k in range(22):
            px=sx-k;py=sy+ip(k*.48)
            if k<6 or k%3==0:d.point((px,py),fill=1)
        ornament(d,sx,sy)
        d.rectangle((sx-1,sy-1,sx+1,sy+1),fill=1)
        # Ordered binary wipe, to exactly the same opening shot; never gray.
        if t>=19.2:
            initial=scene(0,mobile)
            threshold=ip(ease((t-19.2)/.675)*16)
            if threshold>=16:return initial
            pix=canvas.load();src=initial.load()
            for y in range(h):
                for x in range(w):
                    if BAYER[y%4][x%4]<threshold:pix[x,y]=src[x,y]
    identity(canvas,mobile)
    # Discrete, quietly placed scene text near bottom. It doesn't describe the artwork.
    phrases=['Curiosity is the first tool.','A little logic. A little magic.','What we build keeps moving.','Keep looking up.']
    idx=min(3,int(t/5));q=t%5
    threshold=16 if .5<=q<=4.5 else ip(16*clamp(q/.5 if q<.5 else (5-q)/.5))
    if threshold and t<19.2:
        words=phrases[idx]
        pos=(w-text_width(words))//2
        if pos<2:pos=2
        # Keep a tiny black dock local to the line; no full-width header or divider.
        d=ImageDraw.Draw(canvas)
        d.rectangle((max(0,pos-2),h-12,min(w-1,pos+text_width(words)+2),h-3),fill=0)
        text(canvas,pos,h-11,words,1,threshold=threshold)
    return canvas

def palette_frame(im,scale):
    # Explicit 2-entry black/white palette; avoid gray/antialiased conversion.
    return im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST).convert('P').point(lambda q: 1 if q else 0).convert('P')

def pal(im,scale=4):
    src=im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST)
    out=Image.new('P',src.size)
    out.putpalette([0,0,0,255,255,255]+[0,0,0]*254)
    out.paste(1,mask=src)
    return out

def save_variant(mobile):
    suffix='-mobile' if mobile else ''
    scale=3
    frames=[pal(scene(i/FPS,mobile),scale) for i in range(FRAME_COUNT)]
    # The final frame is identical to frame zero, seamless wrap.
    frames[-1]=frames[0].copy()
    fp=ROOT/'assets'/f'last-signal{suffix}.gif'
    frames[0].save(fp,save_all=True,append_images=frames[1:],duration=DELAY,loop=0,optimize=True,disposal=1)
    # Choose the repair shot for the still fallback; it explains the premise without motion.
    scene(7.5,mobile).resize((dimensions(mobile)[0]*scale,dimensions(mobile)[1]*scale),Image.Resampling.NEAREST).save(ROOT/'assets'/f'last-signal{suffix}-still.png')
    # Representative proof storyboard. Not a committed asset.
    points=[.5,3.4,5.4,7.5,9.5,11.8,13.9,16.1,17.9,19.1]
    w,h=dimensions(mobile)
    sheet=Image.new('1',(w*5,(h+13)*2),0)
    for i,t in enumerate(points):
        x=i%5*w;y=i//5*(h+13)
        sheet.paste(scene(t,mobile),(x,y))
        tiny(sheet,x+6,y+h+3,str(int(t)) if False else ['DRIFT','RENDEZVOUS','OPEN HATCH','REPAIR','RESTORE','TRANSMIT','WAKE','CONSTELLATE','COLLAPSE','SHOOTING STAR'][i])
    sheet.resize((sheet.width*2,sheet.height*2),Image.Resampling.NEAREST).save(ROOT/f'proof{suffix}.png')
    print(fp.name,fp.stat().st_size)

if __name__=='__main__':
    (ROOT/'assets').mkdir(exist_ok=True)
    save_variant(False);save_variant(True)
