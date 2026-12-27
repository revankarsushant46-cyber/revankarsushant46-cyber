"""Create original 1-bit art as responsive deterministic vector pixels, without fonts or external assets."""
from pathlib import Path
from math import sin, cos, pi, floor
from xml.sax.saxutils import escape
from PIL import Image, ImageDraw
R=Path(__file__).resolve().parents[1]
W,H=320,198
# 5x7 pixel glyphs. Lowercase glyphs carry ascenders/descenders within the grid.
DICT={
'A':'01110/10001/10001/11111/10001/10001/10001','B':'11110/10001/10001/11110/10001/10001/11110',
'C':'01111/10000/10000/10000/10000/10000/01111','D':'11110/10001/10001/10001/10001/10001/11110',
'E':'11111/10000/10000/11110/10000/10000/11111','F':'11111/10000/10000/11110/10000/10000/10000',
'G':'01111/10000/10000/10111/10001/10001/01111','H':'10001/10001/10001/11111/10001/10001/10001',
'I':'111/010/010/010/010/010/111','J':'00111/00010/00010/00010/10010/10010/01100',
'K':'10001/10010/10100/11000/10100/10010/10001','L':'10000/10000/10000/10000/10000/10000/11111',
'M':'10001/11011/10101/10101/10001/10001/10001','N':'10001/11001/10101/10011/10001/10001/10001',
'O':'01110/10001/10001/10001/10001/10001/01110','P':'11110/10001/10001/11110/10000/10000/10000',
'Q':'01110/10001/10001/10001/10101/10010/01101','R':'11110/10001/10001/11110/10100/10010/10001',
'S':'01111/10000/10000/01110/00001/00001/11110','T':'11111/00100/00100/00100/00100/00100/00100',
'U':'10001/10001/10001/10001/10001/10001/01110','V':'10001/10001/10001/10001/10001/01010/00100',
'W':'10001/10001/10001/10101/10101/11011/10001','X':'10001/10001/01010/00100/01010/10001/10001',
'Y':'10001/10001/01010/00100/00100/00100/00100','Z':'11111/00001/00010/00100/01000/10000/11111',
'a':'00000/00000/01110/00001/01111/10001/01111','b':'10000/10000/10110/11001/10001/10001/11110',
'c':'00000/00000/01111/10000/10000/10000/01111','d':'00001/00001/01101/10011/10001/10001/01111',
'e':'00000/00000/01110/10001/11111/10000/01111','f':'00110/01001/01000/11100/01000/01000/01000',
'g':'00000/01111/10001/10001/01111/00001/01110','h':'10000/10000/10110/11001/10001/10001/10001',
'i':'1/0/1/1/1/1/1','j':'001/000/001/001/001/101/010',
'k':'10000/10000/10010/10100/11000/10100/10010','l':'10/10/10/10/10/10/01',
'm':'00000/00000/11010/10101/10101/10101/10101','n':'00000/00000/10110/11001/10001/10001/10001',
'o':'00000/00000/01110/10001/10001/10001/01110','p':'00000/11110/10001/10001/11110/10000/10000',
'q':'00000/01111/10001/10001/01111/00001/00001','r':'00000/00000/10110/11001/10000/10000/10000',
's':'00000/00000/01111/10000/01110/00001/11110','t':'01000/11110/01000/01000/01000/01001/00110',
'u':'00000/00000/10001/10001/10001/10011/01101','v':'00000/00000/10001/10001/10001/01010/00100',
'w':'00000/00000/10001/10001/10101/10101/01010','x':'00000/00000/10001/01010/00100/01010/10001',
'y':'00000/10001/10001/10001/01111/00001/01110','z':'00000/00000/11111/00010/00100/01000/11111',
' ':'000/000/000/000/000/000/000','-':'00000/00000/00000/11111/00000/00000/00000',
'.':'0/0/0/0/0/0/1',',':'00/00/00/00/00/01/10',':':'0/0/1/0/0/1/0','!':'1/1/1/1/1/0/1',
'?':'01110/10001/00010/00100/00100/00000/00100'
}
def text_width(s,z=1):
    return sum((len(DICT[c].split('/')[0])+1)*z for c in s)-z
def text(im,x,y,s,z=1,threshold=16):
    d=ImageDraw.Draw(im)
    # Ordered 4x4 threshold produces discrete black/white text reveals.
    matrix=((0,8,2,10),(12,4,14,6),(3,11,1,9),(15,7,13,5))
    for char in s:
        rows=DICT[char].split('/')
        for ry,row in enumerate(rows):
            for rx,v in enumerate(row):
                if v=='1':
                    for dx in range(z):
                        for dy in range(z):
                            px=x+rx*z+dx; py=y+ry*z+dy
                            if matrix[py%4][px%4]<threshold:
                                d.point((px,py),fill=1)
        x+=(len(rows[0])+1)*z

def pixelpath(im):
    parts=[]
    pix=im.load()
    active={}
    for y in range(im.height+1):
        runs=set()
        x=0
        while y<im.height and x<im.width:
            if not pix[x,y]:
                x+=1; continue
            start=x
            while x<im.width and pix[x,y]:
                x+=1
            runs.add((start,x-start))
        for (x,n),top in sorted(active.items()):
            if (x,n) not in runs:
                parts.append(f'M{x} {top}h{n}v{y-top}h-{n}z')
                del active[(x,n)]
        for run in sorted(runs):
            active.setdefault(run,y)
    return ''.join(parts)

def canvas():
    return Image.new('1',(W,H),0)

def draw_base():
    im=canvas(); d=ImageDraw.Draw(im)
    # Top identity: deliberately compact, not centered.
    text(im,12,10,'Sushant R Revankar',2)
    text(im,12,30,'RV College of Engineering')
    text(im,12,41,'Second-year CSE')
    text(im,12,53,'Art and technology are more fun together.')
    # Fine pixel rule; ends in a little hand-built square.
    d.line((12,65,304,65),fill=1);d.rectangle((306,63,309,67),outline=1)
    # Isometric floor tile and distant workshop: white stipple, no gray pixels.
    for y in range(146,165,4):
        for x in range(25+(y-146)*2,295-(y-146)*2,8):
            d.point((x,y),fill=1)
    # Desk, bevel, legs, and neatly routed cables.
    d.polygon([(54,126),(123,126),(145,137),(76,137)],outline=1,fill=0)
    d.line([(54,126),(76,137),(76,140),(145,140),(145,137)],fill=1)
    d.line([(54,126),(54,130),(76,140)],fill=1)
    for x in (81,138):
        d.line((x,140,x,155),fill=1,width=2)
        d.line((x-1,155,x+2,155),fill=1)
    # Stool, slim outlined frame.
    d.rectangle((32,138,48,140),outline=1)
    d.line((36,141,35,158),fill=1,width=2);d.line((45,141,48,158),fill=1,width=2)
    # Sitting maker silhouette, hair and headphones. Hand-crafted 1-bit linework.
    # Body with angled sleeve and torso.
    d.polygon([(41,104),(49,105),(57,112),(61,123),(55,132),(36,132),(32,119),(35,109)],outline=1,fill=0)
    for y in range(112,130,2):
        for x in range(35,42,2):
            if x<39 or y%4==0: d.point((x,y),fill=1)
    d.line([(49,106),(46,112),(45,117)],fill=1)
    # Legs and boots (clear seated posture).
    d.polygon([(37,132),(52,132),(65,137),(64,142),(60,144),(49,140),(42,141),(36,139)],outline=1,fill=0)
    d.polygon([(58,141),(65,141),(63,153),(70,153),(73,157),(71,159),(57,159),(55,156),(58,151)],outline=1,fill=0)
    d.polygon([(44,140),(50,142),(49,153),(54,156),(52,159),(40,159),(39,156),(44,152)],outline=1,fill=0)
    d.line((58,157,71,157),fill=1)
    # Head, nose and sweeping hair. Eye is rendered in changing frame.
    d.polygon([(33,83),(38,77),(50,77),(57,82),(59,90),(60,93),(57,96),(56,101),(49,105),(41,104),(34,100),(31,93)],outline=1,fill=0)
    d.polygon([(32,83),(37,78),(49,78),(55,83),(54,87),(48,85),(44,88),(40,85),(36,90),(32,89)],fill=1)
    # Hairline texture and iris/glasses frame.
    d.line([(36,91),(36,100),(41,103)],fill=1,width=2)
    d.line([(39,84),(42,80),(47,80)],fill=0)
    d.rectangle((46,88,54,94),outline=1)
    d.line((54,91,58,91),fill=1)
    d.point((53,99),fill=1);d.point((54,99),fill=1)
    # Headphone band and pad.
    d.line([(32,89),(30,84),(35,78),(43,76)],fill=1)
    d.rectangle((29,90,34,97),outline=1,fill=0);d.line((31,92,31,95),fill=1)
    # Computer screen angled on desk. Physical frame and keys.
    d.polygon([(96,96),(130,89),(136,113),(102,121)],outline=1,fill=0)
    d.polygon([(99,98),(128,92),(132,111),(104,117)],outline=1,fill=0)
    d.polygon([(102,121),(136,113),(145,123),(111,131)],outline=1,fill=0)
    for y in (120,123,126):
        for x in range(110,135,5): d.point((x,y-(x-110)//5),fill=1)
    d.line((114,128,124,126),fill=1)
    # Pencil sketch notebook and compact coffee cup.
    d.polygon([(70,122),(89,119),(100,124),(81,128)],outline=1)
    d.line((80,123,88,122),fill=1);d.line((82,125,92,123),fill=1)
    d.rectangle((86,108,93,118),outline=1);d.arc((91,110,98,116),270,90,fill=1)
    d.line((86,107,93,107),fill=1)
    # Cabled link from computer to the sculpture's carefully authored board.
    d.line([(136,106),(157,106),(157,149),(183,149)],fill=1)
    d.line([(140,110),(153,110),(153,153),(183,153)],fill=1)
    for x,y in [(157,106),(157,149),(153,110),(153,153)]: d.rectangle((x-1,y-1,x+1,y+1),fill=1)
    # Isometric base (solder pads / traces), schematic, not a generic frame.
    d.polygon([(171,140),(228,116),(295,140),(238,166)],outline=1,fill=0)
    d.polygon([(171,140),(171,145),(238,172),(295,146),(295,140),(238,166)],outline=1,fill=0)
    d.line((238,166,238,172),fill=1)
    for x in range(178,231,5): d.point((x,145+(x-178)*4//10),fill=1)
    for x in range(245,290,5): d.point((x,166-(x-245)*4//10),fill=1)
    # Base circuitry flows in right angles and provides open space.
    for trace in [[(181,140),(203,140),(203,146),(217,146)],[(194,132),(216,132),(216,144)],[(285,140),(269,140),(269,146),(255,146)],[(271,133),(249,133),(249,144)],[(219,151),(229,154),(244,154),(255,149)]]:
        d.line(trace,fill=1)
        for x,y in (trace[0],trace[-1]): d.rectangle((x-1,y-1,x+1,y+1),outline=1)
    d.polygon([(218,137),(234,130),(251,137),(235,144)],fill=0,outline=1)
    d.line([(218,137),(218,140),(235,147),(251,140),(251,137)],fill=1)
    for x,y in [(180,138),(205,127),(277,135),(236,157),(257,154)]: d.rectangle((x-1,y-1,x+1,y+1),outline=1)
    # Below the scene, a terminal-like dotted section boundary.
    for x in range(12,309,3): d.point((x,178),fill=1)
    return im

def frame(step):
    """24 discrete moments. Sediment of ideas compiles into a flower with circuit stems."""
    im=canvas(); d=ImageDraw.Draw(im)
    # Blink and posture: small changes, not a whole-image flash.
    if step in (6,7,19):
        d.line((49,92,52,92),fill=1)
    else: d.rectangle((50,90,51,92),fill=1)
    # Right arm moves between notebook and laptop.
    lift=0 if step%8<4 else 2
    d.line([(52,111),(62,118-lift),(73,118-lift),(83,123-lift)],fill=1,width=2)
    d.line([(54,115),(63,121-lift),(72,120-lift),(81,126-lift)],fill=1)
    d.line((82,122-lift,91,118-lift),fill=1)
    d.point((91,118-lift),fill=1)
    # Laptop tiny glyphs animate as stylized code lines, not telemetry.
    for i in range(3):
        z=step%3
        x=104+i*2
        d.line((x,103+i*4,x+10+(z if i!=1 else 0),101+i*4),fill=1)
    # Moving packet bits travel along cable on each cycle.
    route=[(137,106),(143,106),(151,106),(157,106),(157,115),(157,125),(157,135),(157,146),(164,149),(175,149),(184,149),(195,143),(207,141),(219,137)]
    for gap in (0,5):
        px,py=route[(step+gap)%len(route)]
        d.rectangle((px-1,py-1,px+1,py+1),fill=1)
    # A small circuit sprout rises through material stages.
    growth=min(step%12, 8)
    if step>=12: growth=8
    stem_y=137-3*growth
    d.line((234,136,234,stem_y),fill=1,width=2)
    if growth>=2:
        d.line([(234,130),(221,122),(211,122)],fill=1)
        d.line([(234,130),(247,122),(257,122)],fill=1)
        for x,y in [(211,122),(257,122)]: d.rectangle((x-1,y-1,x+1,y+1),outline=1)
    if growth>=4:
        d.line([(234,119),(224,112),(216,112)],fill=1)
        d.line([(234,119),(244,112),(252,112)],fill=1)
    # Geometric blossom with angular petals, revealed from seed into intricate full design.
    cy=110-max(0,growth-3)*3
    cx=234
    if growth<=2:
        d.rectangle((cx-2,stem_y-4,cx+2,stem_y),outline=1)
    else:
        p=min(1.0,(growth-2)/6); rad=max(5,int(24*p))
        # angular petals in eight octants, precise crisp pixel edges; flower becomes circuit sculpture
        for k in range(8):
            ang=k*pi/4
            spread=0.31
            q=[(cx,cy),(round(cx+rad*.58*cos(ang-spread)),round(cy+rad*.58*sin(ang-spread))),
               (round(cx+rad*cos(ang)),round(cy+rad*sin(ang))),
               (round(cx+rad*.58*cos(ang+spread)),round(cy+rad*.58*sin(ang+spread)))]
            d.polygon(q,outline=1,fill=0)
            if growth>=7:
                tx,ty=q[2];d.rectangle((tx-1,ty-1,tx+1,ty+1),fill=1)
                if (k+step//3)%3==0:
                    d.line((cx,cy,tx,ty),fill=1)
        # Soldered center of flower: stepped gem with symmetric light cells.
        d.polygon([(cx,cy-8),(cx+7,cy-4),(cx+7,cy+4),(cx,cy+8),(cx-7,cy+4),(cx-7,cy-4)],outline=1,fill=0)
        d.line((cx-4,cy,cx+4,cy),fill=1);d.line((cx,cy-4,cx,cy+4),fill=1)
        # orbit fragments / particles. These are small, spatially separated (no flashing).
        if growth>=6:
            for k in range(8):
                a=(k*pi/4)+step*pi/24
                px=round(cx+34*cos(a));py=max(70,round(cy+29*sin(a)))
                d.point((px,py),fill=1)
                if k%3==0: d.rectangle((px-1,py-1,px+1,py+1),outline=1)
            # Two trace sprouts at left and right, visually connect the stage.
            d.line([(214,123),(204,116),(198,116)],fill=1)
            d.line([(254,123),(264,116),(270,116)],fill=1)
    # Progress tick marks beside the sculpture carry motion, not numeric claims.
    for k in range(6):
        x=282; y=97+k*4
        d.line((x,y,x+2+(k<growth//2)*3,y),fill=1)
    return im

QUOTES=['Curiosity is the first tool.','A little logic. A little magic.','Think in systems. Dream in pixels.']
def quote_frame(index,step):
    im=canvas()
    line=QUOTES[index]
    threshold=[4,8,12,16,16,16,16,16,16,16,12,8,4][step]
    text(im,(W-text_width(line))//2,184,line,threshold=threshold)
    return im
def mobile_base(base):
    im=Image.new('1',(W,272),0)
    text(im,12,10,'Sushant R Revankar',2)
    text(im,12,31,'RV College of Engineering',2)
    text(im,12,51,'Second-year CSE',2)
    text(im,12,74,'Art and technology are',2)
    text(im,12,92,'more fun together.',2)
    im.paste(base.crop((0,62,W,H)),(0,112))
    return im

def mobile_scene(step):
    out=Image.new('1',(W,272),0)
    out.paste(frame(step),(0,50))
    return out

def mobile_quote(index,step):
    im=Image.new('1',(W,272),0)
    phrases=[('Curiosity is','the first tool.'),('A little logic.','A little magic.'),('Think in systems.','Dream in pixels.')]
    visibility=[4,8,12,16,16,16,16,16,16,16,12,8,4][step]
    for i,phrase in enumerate(phrases[index]):
        text(im,(W-text_width(phrase,2))//2,234+i*17,phrase,2,threshold=visibility)
    return im

def svg_doc(base,animated,mobile=False):
    title='Sushant R Revankar'
    desc='RV College of Engineering. Second-year CSE. Art and technology are more fun together. A pixel maker at a workstation grows a geometric circuit flower. Curiosity is the first tool. A little logic. A little magic. Think in systems. Dream in pixels.'
    height=base.height
    scene=mobile_scene if mobile else frame
    quote=mobile_quote if mobile else quote_frame
    if mobile:
        # Keep the lower quote region distinct; clear the copied desktop quote space.
        ImageDraw.Draw(base).rectangle((0,230,W-1,height-1),fill=0)
    start=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W*3}" height="{height*3}" shape-rendering="crispEdges" role="img" aria-labelledby="title description"><title id="title">{escape(title)}</title><desc id="description">{escape(desc)}</desc><rect width="{W}" height="{height}" fill="#000000"/>'
    if not animated:
        return start+f'<path fill="#ffffff" d="{pixelpath(base)}"/><path fill="#ffffff" d="{pixelpath(scene(17))}"/><path fill="#ffffff" d="{pixelpath(quote(0,3))}"/></svg>\n'
    # Only one binary frame visible at a time. No fade via alpha.
    # Each stage is 500 ms. Text is a separate stepped 300ms slideshow.
    styles=['.scene,.thought{visibility:hidden}', '.scene{animation:scene 12s steps(1,end) infinite}', '.thought{animation:thought 11.7s steps(1,end) infinite}',
       '@keyframes scene{0%{visibility:visible}4.166667%{visibility:hidden}100%{visibility:hidden}}',
       '@keyframes thought{0%{visibility:visible}2.564103%{visibility:hidden}100%{visibility:hidden}}',
       '@media(prefers-reduced-motion:reduce){.scene,.thought{animation:none!important;visibility:hidden}.stillscene,.stillthought{visibility:visible}}']
    parts=[start,'<style>'+''.join(styles)+'</style>',f'<path fill="#ffffff" d="{pixelpath(base)}"/>']
    for i in range(24):
        delay=-(24-i)*.5 if i else 0
        # No layout transform, scale interpolation or opacity.
        parts.append(f'<path class="scene{" stillscene" if i==17 else ""}" style="animation-delay:{delay:g}s" visibility="hidden" fill="#ffffff" d="{pixelpath(scene(i))}"/>')
    unique={}
    refs=[]
    for j in range(39):
        d=pixelpath(quote(j//13,j%13))
        unique.setdefault(d,len(unique))
        refs.append(unique[d])
    parts.append('<defs>'+''.join(f'<path id="q{i}" d="{d}"/>' for d,i in unique.items())+'</defs>')
    for j,ref in enumerate(refs):
        delay=-(39-j)*.3 if j else 0
        parts.append(f'<use class="thought{" stillthought" if j==3 else ""}" style="animation-delay:{delay:g}s" visibility="hidden" fill="#ffffff" href="#q{ref}"/>')
    return ''.join(parts)+'</svg>\n'

if __name__=='__main__':
    (R/'assets').mkdir(exist_ok=True)
    base=draw_base()
    (R/'assets'/'pixel-studio.svg').write_text(svg_doc(base,True),encoding='utf-8')
    (R/'assets'/'pixel-studio-still.svg').write_text(svg_doc(base,False),encoding='utf-8')
    (R/'assets'/'pixel-studio-mobile.svg').write_text(svg_doc(mobile_base(base),True,True),encoding='utf-8')
    (R/'assets'/'pixel-studio-mobile-still.svg').write_text(svg_doc(mobile_base(base),False,True),encoding='utf-8')
    # Local exact pixel proof, not committed to the repo.
    from PIL import ImageChops
    image=ImageChops.lighter(ImageChops.lighter(base,frame(17)),quote_frame(0,3))
    image.resize((W*3,H*3),Image.Resampling.NEAREST).save(R/'still-preview.png')

    mobile=ImageChops.lighter(ImageChops.lighter(mobile_base(base),mobile_scene(17)),mobile_quote(0,3))
    mobile.resize((W*2,272*2),Image.Resampling.NEAREST).save(R/'mobile-preview.png')
