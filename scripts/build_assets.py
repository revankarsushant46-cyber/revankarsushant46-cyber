from pathlib import Path
from math import sin, cos, pi
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
STYLE = """<style>
  .trace{stroke-dasharray:12 280;animation:signal 6s linear infinite;}
  .trace-long{stroke-dasharray:7 370;animation:signal-long 8s linear infinite;}
  .pulse{animation:pulse 4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
  @keyframes signal{to{stroke-dashoffset:-292}}
  @keyframes signal-long{to{stroke-dashoffset:-377}}
  @keyframes pulse{0%,100%{opacity:.65;transform:scale(.86)}50%{opacity:1;transform:scale(1.1)}}
  @media (prefers-reduced-motion:reduce){.trace,.trace-long,.pulse{animation:none!important}}
  text{font-family:Arial,Helvetica,sans-serif}
</style>"""
def write(name,w,h,title,desc,content,defs=""):
    src=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title description">\n<title id="title">{escape(title)}</title><desc id="description">{escape(desc)}</desc><defs>{defs}</defs>{STYLE}{content}</svg>'
    (ASSETS/name).write_text(src, encoding="utf-8")
def label(x,y,s,fill="#eef4ff",size=15,weight=400,extra=""):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" {extra}>{escape(s)}</text>'
def ring(cx,cy,r,fill,stroke="#586a86",sw=1.2):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def rounded(x,y,w,h,r,fill,stroke="none",sw=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def path(d,stroke,width=1.3,fill="none",extra=""):
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{width}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
defs = """<linearGradient id="hero" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#202b44"/><stop offset=".48" stop-color="#152036"/><stop offset="1" stop-color="#101724"/></linearGradient>
<linearGradient id="a" x1="0" y1="1" x2="1" y2="0"><stop stop-color="#4d6de1"/><stop offset="1" stop-color="#a7d9ff"/></linearGradient>
<linearGradient id="metal" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#34486a"/><stop offset="1" stop-color="#1a273c"/></linearGradient>
<radialGradient id="wash"><stop stop-color="#466fc6" stop-opacity=".3"/><stop offset="1" stop-color="#152036" stop-opacity="0"/></radialGradient>
<filter id="shadow" x="-50%" y="-50%" width="200%" height="200%"><feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#000b1c" flood-opacity=".5"/></filter>"""
hero=rounded(1,1,958,302,24,"url(#hero)","#354763")+ '<ellipse cx="730" cy="145" rx="265" ry="140" fill="url(#wash)"/>'
# abstract project pathways, not actual telemetry
hero += '<g opacity=".42">'+''.join(path(f'M {x} 286 L {x+210} 54','#506381',.7) for x in range(420,860,38))+''.join(path(f'M {x} 56 L {x+130} 287','#465978',.7) for x in range(430,800,44))+'</g>'
hero += '<g opacity=".8">' + path('M 619 149 C 651 149 648 97 681 97 L 733 97 C 762 97 759 148 788 148 H 875','#577495',2)+path('M 619 167 C 655 167 652 202 690 202 H 805 C 833 202 832 180 866 180','#546e91',2)+path('M 665 61 V 104 Q 665 118 681 118 H 729','#496889',2)+ '</g>'
for d,cl,col in [('M 619 149 C 651 149 648 97 681 97 L 733 97 C 762 97 759 148 788 148 H 875','trace','#a5c9ff'),('M 619 167 C 655 167 652 202 690 202 H 805 C 833 202 832 180 866 180','trace-long','#d9aa7f')]:
    hero+=path(d,col,3,extra=f'class="{cl}"')
# layered angular, matte studio module with cool edge band
hero += '<g filter="url(#shadow)">'+path('M 699 114 L 763 86 L 829 114 L 763 144 Z','#7d99c4',1.2,'url(#metal)')+path('M 699 114 V 170 L 763 200 V 144 Z','#526e96',1.2,'#233650')+path('M 763 144 V 200 L 829 170 V 114 Z','#5577aa',1.2,'#17263c')+path('M 709 116 L 763 92 L 819 116 L 763 140 Z','#a7c5f3',1.4,'#45669a')+'</g>'
hero += path('M 739 116 L 763 105 L 788 116 L 763 127 Z','#b4d6ff',1.2,'#29446c') + path('M 716 154 L 749 170 M 716 162 L 749 178','#7296cf',1.2)+path('M 775 165 L 815 146','#759be2',1.6)
for cx,cy,co in [(619,149,'#91bdff'),(619,167,'#d9aa7f'),(875,148,'#91bdff'),(866,180,'#d9aa7f'),(665,61,'#829dc9')]:
    hero+=ring(cx,cy,6,'#17263b','#7293c5',1.2)+ring(cx,cy,2.6,co,co,.5)
hero += '<ellipse cx="764" cy="146" rx="150" ry="51" transform="rotate(-22 764 146)" fill="none" stroke="#a2b9e0" stroke-opacity=".35" stroke-width="1.2" stroke-dasharray="3 7"/>'
hero += '<circle class="pulse" cx="815" cy="146" r="5" fill="#b4d8ff"/>'
# typographic area held clear of artwork
hero += label(42,54,"DEVELOPER / CREATIVE TECHNOLOGIST","#adc1dd",12,700,'letter-spacing="2"')
hero += label(40,122,"Sushant","#f2f6ff",60,700,'letter-spacing="-2.1"')
hero += label(40,182,"Revankar","#f2f6ff",60,700,'letter-spacing="-2.1"')
hero += label(43,224,"Graphics. Systems. Open source.","#c2d3ee",19,400)
hero += path('M43 261 H 289','#789ce0',1.5) + label(43,280,"BUILD  /  INSPECT  /  IMPROVE","#adc1dd",11,700,'letter-spacing="2"')
hero += label(759,265,'SYSTEMS IN MOTION','#9aaccc',10,700,'letter-spacing="1.4" text-anchor="middle"')
write('studio.svg',960,304,'Sushant Revankar','Decorative circuit diagram with softly moving signals around a three-dimensional geometric module.',hero,defs)
(ASSETS/'studio-still.svg').write_text((ASSETS/'studio.svg').read_text(encoding='utf-8').replace(STYLE, '<style>text{font-family:Arial,Helvetica,sans-serif}</style>'), encoding='utf-8')

# Individual project strips. No text/data claims rely on raster/graphic.
cards=[
    ("splatfield.svg","Splatfield","Gaussian scene studio","#b9acf6","#28223d","#6557a7","RENDER / EDIT / COMPARE","splat"),
    ("prefill.svg","Prefill Lab","Inference digital twin","#9cd1ee","#182d42","#4586b9","SCHEDULE / MODEL / SIZE","prefill"),
    ("nemo.svg","NEMO-JUDGE","Evidence-driven repository review","#c8e2a9","#213b30","#71965f","TRACE / VERIFY / REVIEW","nemo"),
    ("waymark.svg","Waymark Navigator","Inspectable local web navigation","#f5d5ad","#442e25","#b88a56","DISCOVER / PLAN / AUDIT","waymark")
]
for fn,title,desc,accent,bg,mid,caption,kind in cards:
    # matte strip, with distinct icon compositions instead of interchangeable symbols
    card=rounded(1,1,958,141,18,bg,mid)
    card+=rounded(22,19,7,105,3,accent)
    card+=label(49,55,title,'#f4f6fb',30,700,'letter-spacing="-.8"')+label(51,83,desc,'#e1e6f0',17,400)
    card+=label(51,114,caption,accent,11,700,'letter-spacing="1.3"')
    card+=path('M 530 20 V 122',mid,1)
    if kind=="splat":
        # a hand-drawn field sampled deterministically; outlines and ellipse positions only
        card+=path('M 550 103 L 680 35 L 920 76 L 790 128 Z',mid,1)
        for row in range(5):
            card+=path(f'M {557+row*25} {100-row*13} L {795+row*25} {124-row*10}',mid,.6)
        for i in range(14):
            x=575+i*24
            y=75+18*sin(i*.81)
            for k in range(3):
                card+=f'<ellipse cx="{x+3*k}" cy="{y+k*7-7}" rx="{8+k*3}" ry="{3+k*.8}" transform="rotate({(-1)**i*22} {x} {y})" fill="{accent}" fill-opacity="{.26+k*.15}"/>'
        card+=ring(716,67,16,"none",accent,1.3)+path('M 697 67 H 735 M716 48 V86',accent,.9)
    elif kind=="prefill":
        for i,y in enumerate([31,69,107]):
            card+=path(f'M 560 {y} H 918',mid,2)
            for j in range(4):
                x=573+j*29+(i%2)*12
                card+=rounded(x,y-8,21,16,4,accent if j<2 else mid)
            card+=rounded(737,y-10,49,20,5,mid,accent,.7)
            for j in range(4):
                card+=rounded(807+j*23,y-6,16,12,3,accent if j==i else mid)
        card+=path('M 712 31 V 107 M796 31 V107',accent,1.1,extra='stroke-dasharray="3 4"')
    elif kind=="nemo":
        card+=rounded(565,21,104,100,9,"#192b25",mid)
        card+=path('M 583 41 H 650 M 583 53 H 632 M583 66 H648 M583 79 H621 M583 92 H643',accent,2.1)
        for y in [43,72,102]:
            d=f'M 669 {y} H 740 Q 750 {y} 750 72 H 805'
            card+=path(d,mid,1.7)
        card+=rounded(803,41,116,62,11,"#192b25",accent,1.3)
        card+=path('M 821 61 H 901 M821 73 H 880 M821 85 H 892',accent,2)
        for y in [43,72,102]: card+=ring(669,y,3,accent,accent,.5)
    else:
        pts=[(567,73),(635,28),(641,111),(718,63),(789,32),(798,110),(909,72)]
        for a,b in [(0,1),(0,2),(1,3),(2,3),(3,4),(3,5),(4,6),(5,6),(1,2),(4,5)]:
            x,y=pts[a];xx,yy=pts[b];card+=path(f'M{x} {y} L{xx} {yy}',mid,1.6)
        card+=path('M567 73 L635 28 L718 63 L789 32 L909 72',accent,3)
        for i,(x,y) in enumerate(pts):card+=ring(x,y,7,accent if i in [0,1,3,4,6] else bg,accent,1.2)
    write(fn,960,143,title,desc+'; illustrative diagram, not live measurements.',card)
