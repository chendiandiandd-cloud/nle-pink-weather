"""Pink weather diptych. Frame zero starts at t=0, 30 fps."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
import numpy as np

DEFAULT_WORDS = ["gelato", "afternoon", "pink pink", "Weather Unavailable",
              "The Weather app isn’t connected to the internet to view weather.",
              "Check your connection, then try again.", "Go to Settings"]
S = 4/3
SIZE = (720, 960)
SPARKS = [(169,159,15,.03),(326,132,9,.08),(366,153,16,.19),(207,296,15,.07),
          (232,304,10,.05),(272,295,13,.05),(365,287,12,.12),(154,282,7,.1),
          (136,185,9,0),(395,174,9,.45)]
DROPS = [(364,333),(367,297),(371,299),(253,360),(73,372),(150,367),(364,397),
         (451,438),(404,450),(209,478),(375,499),(146,508),(417,539),(302,581),
         (477,598),(198,626),(287,640),(492,658),(277,682)]
CURVE = [(132,211,148,197,167,194),(170,181,182,172,198,174),(202,119,288,96,314,166),
         (342,149,365,169,366,194),(419,192,426,276,345,263),(332,286,298,291,272,267),
         (258,285,211,287,196,265),(161,285,130,267,132,230)]

def star(x,y,r,n,rot,inner,sc):
    pts=[]
    for j in range(n*2):
        a=rot+j*math.pi/n
        rho=r*(inner if j%2 else 1)
        pts.append((sc*(x+rho*math.sin(a)),sc*(y-rho*math.cos(a))))
    return pts

@lru_cache(maxsize=1)
def layers():
    yy,xx=np.mgrid[:480,:720]/S
    # Radius of the interpolated two-centre radial gradient.
    dy=yy-192
    b=14*dy-2440
    c=((xx-270)/1.36)**2+dy**2-25
    r=(b+np.sqrt(np.maximum(0,b**2+4*(244**2-49)*c)))/(2*(244**2-49))
    ramp=np.array([(237,230,251),(235,217,239),(241,174,203),(250,158,190)])
    top=Image.fromarray(np.dstack([np.interp(r,[0,.35,.72,1],a) for a in ramp.T]).astype('uint8'))
    shade=np.clip((np.hypot(xx-257,yy-170)-51)/264,0,1)
    vignette=Image.fromarray((shade*132.6).astype('uint8'))
    pts=[(132,230)]
    for x1,y1,x2,y2,x3,y3 in CURVE:
        x0,y0=pts[-1]
        for t in np.linspace(0,1,38)[1:]:
            s=1-t
            pts.append((s**3*x0+3*s*s*t*x1+3*s*t*t*x2+t**3*x3,
                        s**3*y0+3*s*s*t*y1+3*s*t*t*y2+t**3*y3))
    cloud=Image.new("L",(2160,1440))
    ImageDraw.Draw(cloud).polygon([(4*x,4*y) for x,y in pts],255)
    holes=Image.new("L",cloud.size)
    pen=ImageDraw.Draw(holes)
    for x,y,r,a in SPARKS:pen.polygon(star(x,y,r,4,a,.36,4),255)
    for x,y in [(408,192),(399,171),(388,176),(318,297),(337,289),(211,309),(158,278)]:
        pen.ellipse((4*x-8,4*y-8,4*x+8,4*y+8),255)
    seed=4318
    def rnd():
        nonlocal seed
        seed=(1664525*seed+1013904223)&0xffffffff
        return seed/4294967296
    dots=[(rnd()*720,rnd()*480,S*(.37+1.4*rnd())) for i in range(162)]
    drops=[(x,y,273+58*rnd(),6.28*rnd(),6*rnd()) for x,y in DROPS]
    return top,vignette,cloud.resize(top.size,Image.Resampling.LANCZOS),holes.resize(top.size,Image.Resampling.LANCZOS),dots,drops

@lru_cache(maxsize=3)
def captions(path,words):
    white=Image.new('L',SIZE)
    pen=ImageDraw.Draw(white)
    for r in [6,12,18]:
        pen.arc(tuple(round(S*a) for a in [272-r,181-r,272+r,181+r]),-136,-44,255,4)
    pen.line((345,211,377,241),255,4)
    pen.ellipse((360,239,365,244),255)
    for i,x,y,limit,h,advance in [(3,270,199,182,11,5.2),(4,270,218,269,8,4.4),
            (5,270,234,219,8,4.2),(6,270,253,119,9,5),(0,450,388,158,16,11.4),
            (1,88,521,158,16,11.4),(2,429,605,158,16,11.4)]:
        txt=words[i].strip()
        if not txt:continue
        font=ImageFont.truetype(path,80)
        box=font.getbbox(txt,stroke_width=2)
        label=Image.new('L',(box[2]-box[0],box[3]-box[1]))
        ImageDraw.Draw(label).text((-box[0],-box[1]),txt,fill=255,font=font,stroke_width=2 if i<=3 else 0)
        if not label.getbbox():continue
        width=min(limit,len(txt)*advance)
        label=label.crop(label.getbbox()).resize((max(1,round(S*width)),round(S*h)),Image.Resampling.LANCZOS)
        white.paste(label,(round(S*(x-width/2)),round(y*S)))
    return white,white.filter(ImageFilter.GaussianBlur(1.4)).point(lambda a:a*.74)

def render(f,images,cfg,assets):
    t=f/30
    vals=cfg.get('words') or DEFAULT_WORDS
    words=tuple(str(vals[i]) if i<len(vals) else v for i,v in enumerate(DEFAULT_WORDS))
    text,shadow=captions(str(assets/'font.ttf'),words)
    top,vignette,mask,stars,dots,drops=layers()
    panel=top.copy()
    pen=ImageDraw.Draw(panel,'RGBA')
    for i,(x,y,r) in enumerate(dots):
        pen.ellipse((x-r,y-r,x+r,y+r),fill=(255,255,255,round(255*(.60+.32*math.sin(3*t+i)))))
    dx=1.6*math.sin(3.3*t)
    dy=2.5*math.sin(t*1.9)
    def image(w,h,focus,color,opacity):
        q=ImageOps.fit(images[0],(round(w*S),round(h*S)),method=Image.Resampling.BICUBIC,centering=(.5,focus))
        return Image.blend(q,Image.new('RGB',q.size,color),opacity)
    for x,y,w,h,focus,tint,a,clip in [(115,105,310,195,.43,(20,14,36),.4,mask),(100,90,330,240,.45,(18,14,33),.51,stars)]:
        p=Image.new("RGB",top.size)
        p.paste(image(w,h,focus,tint,a),(round(S*(x+dx)),round(S*(y+dy))))
        panel.paste(p,(0,0),clip)
    result=Image.new('RGB',SIZE)
    result.paste(panel)
    lower=Image.new('RGB',top.size)
    lower.paste(image(550,372,.45,(16,16,28),.35),(round(S*(-5+dx)),round(S*(-6+dy))))
    lower.paste((14,14,20),(0,0,720,480),vignette)
    result.paste(lower,(0,480))
    result.paste((0,0,0),(0,0,720,960),shadow)
    result.paste((255,254,250),(0,0,720,960),text)
    pen=ImageDraw.Draw(result,'RGBA')
    for i,(x,y,speed,phase,swirl) in enumerate(drops):
        x+=swirl*math.sin(3.3*t+phase)
        y=y-282+(t-1.9)*speed
        if y<0 or t<.29:continue
        y=282+y%446
        alpha=min(1,(y-282)/14)*(.96 if y<360 else .56+.29*math.cos(3*t+phase))
        tint=(34,22,36) if y<360 else (255,192,195)
        pen.polygon(star(x,y,9.3,5 if i%3 else 4,i*.157+t*.32,.52 if i%3 else .37,S),tint+(round(alpha*255),))
    return result

