"""Original one-bit pixel art: After Midnight. No third-party artwork/fonts."""
from pathlib import Path
from random import Random
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
FPS=20; FRAME_COUNT=320; DELAY=[50]*FRAME_COUNT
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
# Choreographed flight, not per-frame random noise. Each keyframe supplies
# orbit angle, elevation above the head, and orbit radius. Quintic ease gives
# deliberate fast center arcs plus genuinely stationary arrival/departure.
# Positive depth is in front of the sitter; negative depth is behind.
KEYS=[
    (0.0,pi,-23,64), (1.20,pi,-23,64),
    (2.85,2*pi,-43,78), (4.15,2*pi,-43,78),
    (5.70,3*pi,-12,73), (7.15,3*pi,-12,73),
    (8.85,2*pi,-27,114), (10.20,2*pi,-27,114),
    (11.95,pi,-36,69), (13.05,pi,-36,69),
    (13.95,1.48*pi,-17,56), (14.35,1.48*pi,-17,56),
    (15.50,pi,-23,64), (16.0,pi,-23,64)
]
def spline(t):
    t=t%16
    for i in range(len(KEYS)-1):
        t0,a0,h0,r0=KEYS[i];t1,a1,h1,r1=KEYS[i+1]
        if t0<=t<t1:
            u=(t-t0)/(t1-t0);q=u*u*u*(10+u*(-15+6*u))
            angle=a0+(a1-a0)*q;h=h0+(h1-h0)*q;r=r0+(r1-r0)*q
            moving=abs(a1-a0)>.001 or abs(h1-h0)>.001
            if moving:
                # Tiny spring overshoot at the end of each movement. Derivatives
                # are zero at both ends; an ease-in/ease-out is not a snap.
                spring=sin(2*pi*u)*sin(pi*u)**3
                angle+=(1 if a1>a0 else -1)*spring*.055
            z=sin(angle)
            x=171+cos(angle)*r
            y=107+h+z*26+1.7*sin(2*pi*t/2)
            scale=1.0+.22*z
            return x,y,z,scale,moving,u,a1-a0
    raise ValueError(t)
def pose(t):
    x,y,z,scale,moving,u,direction=spline(t)
    x0,y0,*_=spline(t-.035);x1,y1,*_=spline(t+.035)
    vx=(x1-x0)/.07;vy=(y1-y0)/.07
    # Bank into lateral acceleration/deceleration, with a soft counter-bank on arrival.
    bank=max(-28,min(28,-vx*.28))
    if moving:
        bank+=(-1 if direction>0 else 1)*13*sin(2*pi*u)*sin(pi*u)
    else:
        bank+=3*sin(t*2*pi/2)
    return x,y,z,scale,bank,vx,vy,moving
def cloud_sprite(t,scale,bank):
    # Preserve the user's white scalloped silhouette, black oval eyes, no mouth.
    mask=Image.new('1',(48,38),0);d=ImageDraw.Draw(mask)
    cx,cy=22,18
    for bx,by,BX,BY in [(-16,-6,-2,9),(-12,-13,3,4),(-3,-16,12,2),(7,-11,20,7),(10,-4,24,11),(1,0,18,15),(-11,0,7,15),(-19,-1,-6,12)]:
        d.ellipse((cx+bx,cy+by,cx+BX,cy+BY),fill=1)
    d.rectangle((cx-10,cy-4,cx+14,cy+8),fill=1)
    sprite=mask.copy();d=ImageDraw.Draw(sprite)
    if 3.6<t<3.72 or 6.45<t<6.58 or 12.42<t<12.56:
        d.line((cx-5,cy+1,cx-2,cy+1),fill=0,width=2);d.line((cx+8,cy+1,cx+11,cy+1),fill=0,width=2)
    else:
        d.ellipse((cx-5,cy-4,cx-1,cy+4),fill=0)
        d.ellipse((cx+7,cy-4,cx+11,cy+4),fill=0)
    dims=(round(mask.width*scale),round(mask.height*scale))
    mask=mask.resize(dims,Image.Resampling.NEAREST).rotate(bank,resample=Image.Resampling.NEAREST,expand=True)
    sprite=sprite.resize(dims,Image.Resampling.NEAREST).rotate(bank,resample=Image.Resampling.NEAREST,expand=True)
    return sprite,mask
def draw_cloud(im,t):
    x,y,z,scale,bank,vx,vy,moving=pose(t);d=ImageDraw.Draw(im)
    # Small directional motion cues only when the sprite is actually traveling.
    speed=(vx*vx+vy*vy)**.5
    if moving and speed>35:
        for i in range(1,5):
            xx,yy,*_=spline(t-i*.075)
            if abs(xx-x)+abs(yy-y)>25:
                d.point((round(xx),round(yy)),fill=1)
    # Send a visible pulse from the hovering mascot only, toward editor.
    u=t%4
    if not moving and u<1.4:
        for i in range(5):
            a=u/1.4-i*.14
            if 0<=a<=1:
                xx=round(x+(217-x)*a); yy=round(y+(92-y)*a-12*sin(pi*a))
                d.point((xx,yy),fill=1)
                if i==0:d.line((xx-1,yy,xx+1,yy),fill=1);d.line((xx,yy-1,xx,yy+1),fill=1)
    sprite,mask=cloud_sprite(t,scale,bank)
    im.paste(sprite,(round(x-sprite.width/2),round(y-sprite.height/2)),mask)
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
    # Back half of flight is genuinely occluded by the sitter and chair.
    if pose(t)[2]<-0.04:draw_cloud(im,t)
    # Back-facing developer seated at the desk; viewed from the room behind them.
    # Feet rest on the floor, knees bend forward underneath the desktop; the
    # chair is drawn in front of the torso because it really supports the sitter.
    # Trousers and feet are mostly occluded by desk and chair, as in a rear view.
    p([(151,202),(167,205),(176,238),(167,259),(157,263),(151,254),(154,235),(144,218)],2)
    p([(183,205),(200,204),(208,228),(211,251),(205,263),(194,263),(191,250),(190,233),(179,218)],2)
    p([(153,254),(166,254),(172,262),(169,268),(149,268),(145,265)],4)
    p([(194,254),(206,253),(216,261),(216,266),(192,268),(189,264)],4)
    l([(149,266),(169,266)]);l([(193,266),(214,265)])
    # Seat cushion behind the knees, with front legs / base castors.
    p([(135,212),(200,210),(209,221),(202,234),(140,235),(128,225)],3)
    p([(137,219),(201,219),(202,230),(139,231)],1)
    # Chair gas piston, five-star base in perspective, hidden behind backrest.
    p([(166,231),(176,231),(176,257),(166,257)],5)
    for target in [(136,263),(155,270),(185,270),(209,263),(171,246)]:
        l([(171,257),target],2)
        x,y=target;d.ellipse((x-3,y-1,x+4,y+5),fill=0,outline=1)
    # Back of hoodie, broad but relaxed shoulders and coherent neck.
    shift=round(sin(t*2*pi/8))
    p([(145,137),(158,130),(170,127),(183,129),(194,137),(200,154),(198,179),(193,216),(145,216),(139,186),(137,156)],3)
    p([(150,141),(160,136),(180,136),(191,142),(194,172),(187,204),(150,204),(143,169)],1,False)
    # Shoulder seam and draped fabric folds; silhouette is never face-on.
    l([(145,139),(153,145),(158,151)]);l([(191,139),(184,145),(180,151)])
    l([(143,157),(146,177),(154,186)]);l([(194,157),(191,177),(183,186)])
    l([(157,195),(164,200),(177,200),(185,194)])
    # Neck is visible ONLY under the back of the head.
    p([(160,118+shift),(178,118+shift),(179,131),(183,136),(178,141),(161,141),(155,135),(160,130)],4)
    # Rear-facing head with taper at nape, dark hair and dense directional dither.
    hair=[(151,96+shift),(154,88+shift),(163,84+shift),(176,85+shift),(184,89+shift),(189,97+shift),(189,109+shift),(185,118+shift),(178,125+shift),(161,125+shift),(154,118+shift),(151,108+shift)]
    p(hair,2)
    # Interior locks and contour; no eyes, ears in profile, nose or mouth.
    d.polygon([(153,98+shift),(157,91+shift),(164,87+shift),(176,88+shift),(183,92+shift),(186,101+shift),(185,111+shift),(180,119+shift),(175,123+shift),(162,123+shift),(155,116+shift),(153,107+shift)],fill=0)
    for pts in [[(155,99),(159,91),(166,89)],[(160,99),(166,94),(173,93)],[(164,104),(171,97),(179,97)],[(158,106),(164,100)],[(173,105),(180,100),(184,101)],[(155,111),(159,106)],[(164,111),(170,107)],[(174,114),(180,108),(185,106)],[(159,116),(166,115)],[(166,120),(174,116)],[(176,121),(181,116)]]:
        l([(x,y+shift) for x,y in pts])
    # The raised hood rests against upper back, behind the neck.
    p([(151,131),(161,137),(177,137),(187,132),(190,140),(183,148),(170,154),(157,149),(149,141)],2)
    l([(156,139),(163,143),(176,144),(184,138)])
    # Left and right upper arms angle OUT from shoulder, then forearms extend
    # forward to the distinct keyboard left/right halves. The desk occludes
    # knees, and the backrest occludes the lower torso.
    tap=round(sin(t*2*pi*2.5))
    p([(143,143),(148,151),(142,169),(151,176),(173,168+tap),(179,171+tap),(176,177+tap),(149,185),(137,182),(132,172),(135,154)],3)
    l([(137,159),(136,174),(142,179),(150,180),(169,173+tap)])
    p([(172,168+tap),(179,166+tap),(186,167+tap),(193,170+tap),(192,173+tap),(183,173+tap),(178,177+tap),(173,174+tap)],7)
    # Right arm reaches to keyboard right. Its silhouette follows the right shoulder.
    p([(192,144),(199,148),(205,163),(212,171),(229,166-tap),(236,169-tap),(236,175-tap),(210,182),(199,176),(191,164)],3)
    l([(198,154),(202,165),(211,177),(226,172-tap)])
    p([(228,166-tap),(236,163-tap),(242,165-tap),(247,169-tap),(245,172-tap),(237,171-tap),(232,175-tap)],7)
    # Chair backrest from rear. It is centered on the person's spine and
    # overlaps lower shoulder blades/waist, unmistakably supporting the body.
    p([(136,172),(144,165),(160,163),(183,163),(197,168),(202,177),(201,215),(195,226),(142,226),(133,218),(131,180)],5)
    p([(138,178),(145,170),(160,168),(183,168),(194,173),(198,180),(197,212),(192,220),(143,220),(137,214)],1)
    # Rear support and mesh rows add a rounded, tangible contour.
    for y in range(179,213,4):
        for x in range(145,191,4):
            if (x+y)%9!=0:d.point((x,y),fill=1)
    l([(145,175),(158,172),(184,172),(191,176)])
    p([(162,215),(179,215),(180,231),(163,231)],3)
    l([(166,219),(175,219)])
    # armrests connect seat to the chair, not to the body or desk.
    p([(127,191),(135,188),(142,192),(139,197),(129,198),(124,195)],4)
    p([(127,198),(133,198),(135,219),(130,219)],2)
    p([(200,190),(211,187),(217,191),(216,196),(204,198),(199,195)],4)
    p([(208,197),(214,197),(211,220),(205,221)],2)
    # Front half of flight composites in front of the developer and desk.
    if pose(t)[2]>=-0.04:draw_cloud(im,t)
    return im
def scene(t,mobile=False):
    # An actual room loop with quiet time-lapse reset crossing midnight. 
    if t >=15.95:t=0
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
    frames[0].save(ROOT/'assets'/f'after-midnight-flight{suffix}.gif',save_all=True,append_images=frames[1:],duration=DELAY,loop=0,optimize=True,disposal=1)
    scene(7,mobile).resize(size,Image.Resampling.NEAREST).save(ROOT/'assets'/f'after-midnight-flight{suffix}-still.png')
if __name__=='__main__':
    for phone in (False,True):generate(phone)
