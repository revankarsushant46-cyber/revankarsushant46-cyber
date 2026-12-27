"""Original one-bit pixel art: After Midnight. No third-party artwork/fonts."""
from pathlib import Path
from random import Random
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
FPS=10; FRAME_COUNT=160; DELAY=[100]*FRAME_COUNT
BAYER=((0,8,2,10),(12,4,14,6),(3,11,1,9),(15,7,13,5))
def dimensions(mobile): return (420,430) if mobile else (420,370)
def ink(im,xy,s,size=11):
    d=ImageDraw.Draw(im); d.fontmode='1'
    d.text(xy,s,font=ImageFont.load_default(size=size),fill=1,stroke_width=0)
def pat(im,points,level,edge=False):
    d=ImageDraw.Draw(im); d.polygon(points,fill=0)
    if level:
        bounds=(min(x for x,y in points),min(y for x,y in points),max(x for x,y in points),max(y for x,y in points))
        mask=Image.new('1',im.size);ImageDraw.Draw(mask).polygon(points,fill=1); pix=im.load();mp=mask.load()
        for y in range(max(0,bounds[1]),min(im.height,bounds[3]+1)):
            for x in range(max(0,bounds[0]),min(im.width,bounds[2]+1)):
                if mp[x,y] and BAYER[y%4][x%4]<level:pix[x,y]=1
    if edge:d.line(points+[points[0]],fill=1)
def box(im,b,level=0,edge=True):
    x,y,X,Y=b;pat(im,[(x,y),(X,y),(X,Y),(x,Y)],level,edge)
def room(t):
    # A hand-pixeled, two-point perspective room. Original one-bit shading is spatial dithering.
    im=Image.new('1',(420,290));d=ImageDraw.Draw(im)
    def p(points,lev=0,edge=True):pat(im,points,lev,edge)
    def l(points,w=1):d.line(points,fill=1,width=w)
    def r(b,lev=0,edge=True):box(im,b,lev,edge)
    def e(b,outline=1,fill=0):d.ellipse(b,outline=outline,fill=fill)
    # wall panels with intentional sparsity, recognizable perspective floor.
    l([(20,14),(20,219),(379,219),(397,210),(397,9)])
    l([(21,218),(379,218),(396,209)])
    p([(20,220),(379,220),(419,258),(419,289),(0,289),(0,258)],0,False)
    for x in range(-160,591,90):
        for y in range(224,289):
            a=(y-220)/69;xx=round(209+(x-209)*a)
            if y%4==0 and 0<=xx<420:d.point((xx,y),fill=1)
    for y in (231,243,258,276):
        for x in range(0,420,4):d.point((x,y),fill=1)
    # Night window right, deep frame and city silhouette.
    r((252,16,389,134),1)
    r((255,19,386,131),0)
    r((259,23,382,127),0)
    rng=Random(87)
    for i in range(55):
        x=rng.randint(262,379);y=rng.randint(26,96)
        if (i+int(t*2))%19!=0:d.point((x,y),fill=1)
    for x,y in [(282,39),(365,29),(336,47)]:
        l([(x-2,y),(x+2,y)]);l([(x,y-2),(x,y+2)])
    # Crescent: a real silhouette instead of a line drawing.
    d.ellipse((339,36,360,57),fill=1);d.ellipse((345,33,365,54),fill=0)
    x=260; i=0
    rng=Random(690)
    while x<381:
        w=rng.randint(8,16);h=rng.randint(13,38);y=127-h
        d.rectangle((x,y,min(x+w,381),127),fill=0,outline=1)
        if i%3==0:l([(x+w//2,y),(x+w//2,y-6)])
        for yy in range(y+4,126,5):
            for xx in range(x+3,min(x+w-1,380),4):
                if (xx+yy+i)%5!=0 and (int(t)+xx+yy)%23!=0:d.point((xx,yy),fill=1)
        x+=w+1;i+=1
    # Central mullion and lower sill.
    p([(320,22),(324,22),(324,128),(320,128)],1)
    p([(249,130),(392,130),(397,136),(245,136)],5)
    l([(249,137),(390,137)])
    # Curtain folds, slight drift, darker than the window.
    sway=int(round(sin(t*2*pi/16)*2))
    p([(245,16),(258,16),(257+sway,71),(263+sway,130),(241,130),(246,75)],2)
    for x in (246,251,256):l([(x,18),(x-1+sway,70),(x+2+sway,125)])
    p([(382,16),(393,16),(392,76),(396,131),(380,131),(384+sway,75)],2)
    l([(388,18),(386+sway,78),(390,126)])
    l([(240,12),(396,12)],2)
    # wall clock: digits advance at midnight over the loop; circular hand is a minute stylization.
    r((166,18,232,45),2);r((168,20,230,43),0)
    phase=0 if t<4 else 1 if t<11 else 2
    val=['11:59','12:00','12:01'][phase]
    # Separate digits from colon for intentional blink and unobstructed numerals.
    def clockface(v,pm):
        b=Image.new('1',(62,21));ink(b,(5,0),v[:2],16);ink(b,(28,0),v[3:],16)
        z=ImageDraw.Draw(b)
        if int(t*2)%2==0:
            z.rectangle((24,6,25,7),fill=1);z.rectangle((24,11,25,12),fill=1)
        ink(b,(52,2),'P' if pm else 'A',7);ink(b,(52,9),'M',7)
        return b
    panel=clockface(val,phase==0)
    if t>=14.8:
        other=clockface('11:59',True);threshold=round((t-14.8)/1.1*16)
        for py in range(panel.height):
            for px in range(panel.width):
                if BAYER[py%4][px%4]<threshold:panel.putpixel((px,py),other.getpixel((px,py)))
    im.paste(panel,(168,21))
    l([(174,46),(224,46)])
    # Shelf books and small potted plant silhouette, wall texture.
    p([(31,52),(141,52),(147,58),(36,58)],4)
    for j,(x,w,h) in enumerate([(36,8,20),(46,6,26),(54,12,18),(68,8,24),(78,7,19),(87,14,22)]):
        p([(x,51-h),(x+w,51-h),(x+w,51),(x,51)],j%3*3+1)
        l([(x+2,50-h+4),(x+w-2,50-h+4)]);l([(x+2,47),(x+w-2,47)])
    p([(113,42),(135,42),(131,52),(117,52)],3)
    for q in [[(124,42),(124,23)],[(124,34),(113,27),(113,22),(120,24),(124,34)],[(124,34),(136,22),(138,27),(132,33),(124,34)],[(124,27),(128,17),(132,18),(129,23),(124,27)]]:l(q)
    # Desk surface: strong perspective and chipped front edge.
    p([(95,151),(334,151),(381,191),(60,191)],4)
    p([(60,191),(381,191),(378,200),(63,200)],2)
    l([(64,196),(377,196)])
    for k in range(13):
        x=75+k*21;l([(x,187),(x+12,187)])
    for q in [[(75,200),(85,200),(84,268),(75,272)],[(352,200),(363,200),(362,273),(354,269)]]:p(q,2)
    l([(80,269),(358,269)])
    # monitor shadow/stand
    p([(211,156),(239,156),(248,164),(201,164)],6)
    p([(218,126),(230,126),(230,158),(219,158)],2)
    # main monitor, slight perspective, bevel + glowing rim from stipple.
    p([(137,67),(275,67),(280,74),(280,140),(275,146),(138,146),(131,140),(131,73)],3)
    r((137,73,274,140),0);r((140,76,271,135),0)
    l([(141,78),(268,78)]);l([(142,132),(269,132)])
    # editor content: code printed in tiny white glyph fragments and scrolls through a synthetic file.
    r((142,81,268,129),0,False)
    l([(152,83),(152,127)]);l([(228,81),(228,129)])
    for ix in [145,147,149]:d.point((ix,79),fill=1)
    rows=[
        'fn wake() {','  let thought =','    make(idea);','  if ready {','    build();','  }','  return art;','}'
    ]
    # short monospace blocks; actual typography at pixel resolution, not exposed code/logs.
    n=int(t*2)%8
    for j in range(6):
        idx=(j+n//3)%len(rows)
        ink(im,(155,84+j*7),rows[idx],7)
        if j==n%6:l([(154,86+j*7),(154,90+j*7)])
    if int(t*4)%2:l([(217,87+(n%6)*7),(217,91+(n%6)*7)])
    # miniature live preview is a pixel constellation shape, signaling 'build'.
    l([(233,85),(265,85)]);l([(233,124),(265,124)])
    for j in range(16):
        x=249+round(cos(j*2*pi/16+t*.4)*12);y=104+round(sin(j*2*pi/16+t*.4)*12)
        d.point((x,y),fill=1)
        if j%4==0:l([(249,104),(x,y)])
    e((246,101,252,107),1,0)
    d.point((267,143),fill=1)
    # secondary display, small notification card
    p([(291,99),(333,94),(336,134),(294,139)],2)
    p([(295,103),(330,99),(332,130),(298,135)],0)
    l([(302,107),(326,104)])
    for j in range(3):
        y=113+j*5;l([(302,y),(319-j*3,y-2)])
    p([(313,137),(321,136),(321,151),(315,151)],3)
    p([(305,152),(329,149),(333,154),(308,156)],4)
    # Desk objects: notebook, pencil, keyboard, mouse and cup.
    p([(118,161),(150,160),(163,175),(127,176)],6)
    p([(120,163),(151,162),(159,172),(128,174)],0)
    for y in (165,168,171):l([(129,y),(150,y-1)])
    l([(153,160),(165,171)],2)
    p([(172,166),(251,166),(268,182),(159,182)],1)
    for k in range(4):
        yy=169+k*3
        for j in range(14):
            xx=174+j*5-k
            d.rectangle((xx,yy,xx+3,yy+1),fill=1 if ((j+k+int(t*5))%16==0) else 0,outline=1)
    p([(282,172),(313,169),(324,181),(292,185)],2)
    e((293,170,306,180));l([(299,171),(299,174)])
    p([(340,165),(353,165),(350,180),(343,180)],4)
    d.ellipse((339,163,354,168),fill=0,outline=1)
    d.arc((352,168,360,177),270,95,fill=1)
    for j in range(3):
        x=344+j*3+round(sin(t*2*pi/4+j))
        y=160-j*4-(int(t*2+j)%2)
        l([(x,y),(x-1,y-2),(x,y-4)])
    # speaker and headphones hook
    p([(103,120),(120,119),(124,148),(104,149)],3)
    e((108,124,117,133));e((107,136,119,147));e((110,139,116,145))
    # Chair back, wheels; seated figure is back-facing but right profile is legible.
    p([(74,178),(106,175),(118,215),(111,235),(81,240),(66,225)],4)
    p([(78,183),(101,180),(109,214),(104,230),(82,233),(71,223)],1)
    p([(94,236),(104,236),(104,262),(94,262)],3)
    l([(99,258),(72,265),(70,267)],2);l([(99,258),(126,265),(128,267)],2)
    e((65,264,73,271));e((125,264,133,271))
    # Person's trousers, bent knees and shoes under desk.
    p([(109,203),(150,201),(180,218),(173,236),(133,232),(111,225)],2)
    p([(159,224),(174,230),(176,251),(166,260),(153,260),(155,249)],3)
    p([(165,254),(179,254),(188,260),(184,266),(162,266)],5)
    l([(165,264),(184,264)])
    # torso, relaxed hoodie contours and folds
    p([(105,131),(126,124),(144,131),(152,154),(154,184),(147,208),(112,209),(100,196),(97,155)],3)
    p([(109,141),(122,137),(141,145),(144,161),(138,195),(116,201),(103,188),(104,157)],1,False)
    l([(104,157),(100,179),(107,195)]);l([(113,201),(138,203)])
    l([(123,142),(128,157),(129,169)])
    # Head, hair silhouette with dithered detail; neck and ear.
    bob=round(sin(t*2*pi/8))
    p([(115,124),(115,116+bob),(132,115+bob),(134,128),(140,132),(124,141),(110,133)],4)
    p([(105,96+bob),(111,84+bob),(127,80+bob),(140,86+bob),(148,97+bob),(146,108+bob),(139,117+bob),(130,125+bob),(116,120+bob),(107,112+bob)],5)
    p([(106,96+bob),(112,87+bob),(128,83+bob),(138,88+bob),(147,95+bob),(142,98+bob),(134,94+bob),(131,100+bob),(122,104+bob),(118,117+bob),(111,112+bob),(107,107+bob)],0)
    for x,y in [(112,92),(115,89),(120,87),(127,85),(131,88),(136,90),(111,98),(116,95),(119,93),(123,91),(128,90),(116,101),(120,98),(124,95)]:d.point((x,y+bob),fill=1)
    p([(133,96+bob),(141,96+bob),(145,101+bob),(148,104+bob),(144,107+bob),(144,113+bob),(137,119+bob),(130,115+bob),(129,108+bob)],5)
    # eye / spectacles, nose, mouth
    l([(136,101+bob),(142,101+bob),(141,104+bob),(136,104+bob),(136,101+bob),(129,100+bob)])
    d.point((140,102+bob),fill=0);l([(139,112+bob),(143,111+bob)])
    e((125,105+bob,132,112+bob))
    d.point((128,108+bob),fill=1)
    # Sleeve and forearm onto keyboard move with steady typing.
    hand=round(sin(t*2*pi*2.5))
    p([(135,143),(146,142),(154,153),(166,164),(185,165+hand),(188,171+hand),(166,175),(149,169),(139,160)],3)
    l([(141,151),(151,162),(166,169)])
    p([(183,165+hand),(192,165+hand),(197,168+hand),(200,171+hand),(196,173+hand),(185,170+hand)],8)
    d.point((197,169+hand),fill=0)
    p([(148,149),(153,148),(163,157),(185,159-hand),(190,163-hand),(185,166-hand),(162,166),(153,160)],2)
    p([(184,159-hand),(191,158-hand),(196,161-hand),(196,164-hand),(187,165-hand)],8)
    # companion dot cloud: a wide ellipse orbiting above and around focus.
    # Small clusters form a distinct pet-like cloud, not a network diagram.
    theta=2*pi*t/16
    cx=119+round(40*cos(theta));cy=74+round(19*sin(theta))
    for i in range(45):
        a=i*2.39996;rad=(i%7+1)*1.9
        x=cx+round(cos(a+theta*2)*rad);y=cy+round(sin(a+theta*2)*rad*.7)
        d.point((x,y),fill=1)
        if i in (4,12,22,35,40):d.rectangle((x,y,x+1,y+1),fill=1)
    # satellite specks trailing cloud and friendly pulse to screen.
    for i in range(7):
        ang=theta-i*.22;x=119+round(35*cos(ang));y=78+round(18*sin(ang));d.point((x,y),fill=1)
    # Once each 4sec, a discrete message pulses toward editor.
    u=t%4
    if u<1.7:
        for i in range(5):
            a=(u/1.7-i*.095)
            if 0<=a<=1:
                x=round(cx+(215-cx)*a);y=round(cy+(94-cy)*a-14*sin(pi*a));d.point((x,y),fill=1)
                if i==0:l([(x-1,y),(x+1,y)]);l([(x,y-1),(x,y+1)])
    return im
def scene(t,mobile=False):
    # An actual room loop with quiet time-lapse reset crossing midnight. 
    if t >=15.9:t=0
    im=Image.new('1',dimensions(mobile));d=ImageDraw.Draw(im)
    ink(im,(12,9),'Sushant R Revankar',19 if mobile else 16)
    ink(im,(12,32 if mobile else 29),'RV College of Engineering',14 if mobile else 11)
    ink(im,(12,49 if mobile else 43),'Second-year CSE',14 if mobile else 11)
    ink(im,(12,66 if mobile else 58),'Art and technology are more fun together.',12 if mobile else 10)
    art=room(t)
    if mobile:
        im.paste(art,(0,91))
        ink(im,(12,391),'The city sleeps. We keep building.',12)
    else:
        im.paste(art,(0,75))
    return im
def generate(mobile):
    suffix='-mobile' if mobile else '';size=tuple(v*2 for v in dimensions(mobile))
    frames=[scene(i/FPS,mobile).resize(size,Image.Resampling.NEAREST).convert('L').point(lambda x:1 if x else 0).convert('P') for i in range(FRAME_COUNT)]
    for f in frames:f.putpalette([0,0,0,255,255,255]+[0,0,0]*254)
    frames[0].save(ROOT/'assets'/f'after-midnight{suffix}.gif',save_all=True,append_images=frames[1:],duration=DELAY,loop=0,optimize=True,disposal=1)
    scene(7,mobile).resize(size,Image.Resampling.NEAREST).save(ROOT/'assets'/f'after-midnight{suffix}-still.png')
if __name__=='__main__':
    for phone in (False,True):generate(phone)
