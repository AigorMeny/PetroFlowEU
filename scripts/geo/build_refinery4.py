import random, math
random.seed(21)
W,H=1500,440
GY=318
o=[];a=o.append
sc=[]      # scene (reflected too)
def S(s): sc.append(s)
lights=[]  # x,y,r,type
def light(x,y,r=1.2,t=None):
    if t is None: t=random.choices(['o','w','c','r'],[.55,.28,.1,.07])[0]
    lights.append((x,y,r,t))
def lrow(x0,x1,y,step,t=None,r=1.0,jit=.4):
    x=x0
    while x<x1:
        light(x,y+random.uniform(-jit,jit),r*random.uniform(.8,1.2),t); x+=step*random.uniform(.8,1.25)

a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMaxYMin slice">')
a('''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#040a1e"/><stop offset=".4" stop-color="#0a1a44"/><stop offset=".62" stop-color="#1a2e5e"/><stop offset=".72" stop-color="#4a4768"/><stop offset=".78" stop-color="#8a5a5a"/><stop offset=".8" stop-color="#b8744c"/></linearGradient>
<radialGradient id="pol" cx=".62" cy="1" r=".6"><stop offset="0" stop-color="#ff9a4a" stop-opacity=".55"/><stop offset=".5" stop-color="#d06a3a" stop-opacity=".2"/><stop offset="1" stop-color="#d06a3a" stop-opacity="0"/></radialGradient>
<linearGradient id="cN" x1="0" x2="1"><stop offset="0" stop-color="#1b2f60"/><stop offset=".3" stop-color="#060b20"/><stop offset=".7" stop-color="#050a1c"/><stop offset=".92" stop-color="#4a3d4a"/><stop offset="1" stop-color="#9a6a50"/></linearGradient>
<linearGradient id="cM" x1="0" x2="1"><stop offset="0" stop-color="#24407a"/><stop offset=".35" stop-color="#0d1838"/><stop offset=".75" stop-color="#0b1532"/><stop offset="1" stop-color="#6a5a68"/></linearGradient>
<linearGradient id="cF" x1="0" x2="1"><stop offset="0" stop-color="#34508a"/><stop offset=".5" stop-color="#26396c"/><stop offset="1" stop-color="#5a5f8a"/></linearGradient>
<linearGradient id="hz" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a3f78"/><stop offset="1" stop-color="#5d5f86"/></linearGradient>
<linearGradient id="pipe" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a5a88"/><stop offset=".4" stop-color="#141f45"/><stop offset="1" stop-color="#04081a"/></linearGradient>
<linearGradient id="lit" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffa550" stop-opacity=".5"/><stop offset="1" stop-color="#ffa550" stop-opacity="0"/></linearGradient>
<linearGradient id="fog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c8784a" stop-opacity="0"/><stop offset=".65" stop-color="#b8724e" stop-opacity=".30"/><stop offset="1" stop-color="#7a5a6a" stop-opacity=".4"/></linearGradient>
<linearGradient id="wat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a2146"/><stop offset=".25" stop-color="#0a1230"/><stop offset="1" stop-color="#050a20"/></linearGradient>
<linearGradient id="plm" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e8a070" stop-opacity=".8"/><stop offset=".5" stop-color="#8a8ab0" stop-opacity=".45"/><stop offset="1" stop-color="#6b7aa8" stop-opacity="0"/></linearGradient>
<linearGradient id="flm" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff4cc"/><stop offset=".3" stop-color="#ffc060"/><stop offset=".75" stop-color="#ff6c1c"/><stop offset="1" stop-color="#b8300c" stop-opacity=".5"/></linearGradient>
<radialGradient id="gO" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffe2b0"/><stop offset=".22" stop-color="#ffa850" stop-opacity=".6"/><stop offset="1" stop-color="#ff8a30" stop-opacity="0"/></radialGradient>
<radialGradient id="gW" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffffff"/><stop offset=".22" stop-color="#bcd8ff" stop-opacity=".55"/><stop offset="1" stop-color="#6aa0ff" stop-opacity="0"/></radialGradient>
<radialGradient id="gC" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#d8f6ff"/><stop offset=".25" stop-color="#6fd0ff" stop-opacity=".55"/><stop offset="1" stop-color="#3a9aff" stop-opacity="0"/></radialGradient>
<radialGradient id="gR" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffb0a0"/><stop offset=".3" stop-color="#ff3b2f" stop-opacity=".6"/><stop offset="1" stop-color="#ff3b2f" stop-opacity="0"/></radialGradient>
<radialGradient id="fl" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd080" stop-opacity=".95"/><stop offset=".3" stop-color="#ff8a30" stop-opacity=".45"/><stop offset="1" stop-color="#ff7a20" stop-opacity="0"/></radialGradient>
<filter id="b1"><feGaussianBlur stdDeviation="1"/></filter>
<filter id="b2"><feGaussianBlur stdDeviation="2.2"/></filter>
<filter id="b4"><feGaussianBlur stdDeviation="4.5"/></filter>
<filter id="b10"><feGaussianBlur stdDeviation="11"/></filter>
<filter id="smoke" x="-60%" y="-60%" width="220%" height="220%"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.022" numOctaves="3" seed="8" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="50" xChannelSelector="R" yChannelSelector="G"/><feGaussianBlur stdDeviation="7"/></filter>
<filter id="cloud" x="-30%" y="-80%" width="160%" height="260%"><feTurbulence type="fractalNoise" baseFrequency="0.006 0.03" numOctaves="3" seed="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="40"/><feGaussianBlur stdDeviation="9"/></filter>
<filter id="fire" x="-50%" y="-50%" width="200%" height="200%"><feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="2" seed="2" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="8"/><feGaussianBlur stdDeviation="1.2"/></filter>
<filter id="rip" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.003 0.12" numOctaves="2" seed="6" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="22" xChannelSelector="R" yChannelSelector="G"/><feGaussianBlur stdDeviation="1.4 3.2"/></filter>
<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .8  0 0 0 0 .8  0 0 0 0 .9  0 0 0 .55 0"/></filter>
<linearGradient id="mh" x1="0" x2="1"><stop offset="0" stop-color="#000"/><stop offset=".12" stop-color="#000"/><stop offset=".4" stop-color="#bbb"/><stop offset=".58" stop-color="#fff"/><stop offset="1" stop-color="#fff"/></linearGradient>
<linearGradient id="mv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#777"/><stop offset=".1" stop-color="#fff"/><stop offset=".78" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<linearGradient id="rm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#555"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="m1"><rect width="1500" height="440" fill="url(#mh)"/></mask>
<mask id="m2"><rect width="1500" height="440" fill="url(#mv)"/></mask>
<mask id="mr"><rect y="@GY@" width="1500" height="@HG@" fill="url(#rm)"/></mask>
<clipPath id="water"><rect y="@GY@" width="1500" height="200"/></clipPath>
</defs>'''.replace('@GY@',str(GY)).replace('@HG@',str(H-GY)))

# ---------- scene pieces ----------
def far():
    x=260
    S('<g filter="url(#b1)" opacity=".85">')
    while x<W:
        k=random.choice(['col','col','spire','tank','bld','stack','rack'])
        if k=='col': w=random.uniform(7,15);h=random.uniform(30,100)
        elif k=='spire': w=3;h=random.uniform(55,120)
        elif k=='tank': w=random.uniform(30,56);h=random.uniform(12,22)
        elif k=='stack': w=5;h=random.uniform(60,115)
        elif k=='rack': w=random.uniform(50,110);h=random.uniform(10,16)
        else: w=random.uniform(22,50);h=random.uniform(16,34)
        S(f'<rect x="{x:.0f}" y="{GY-h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="url(#hz)" opacity="{random.uniform(.5,.85):.2f}"/>')
        if random.random()<.55: light(x+w/2,GY-h*random.uniform(.15,.9),.9)
        if k=='rack': lrow(x,x+w,GY-h+3,7,'o',.8)
        x+=w+random.uniform(1,10)
    S('</g>')

def column(x,w,top,base,grad='cN',lamps=True):
    h=base-top
    S(f'<rect x="{x-2:.1f}" y="{base-12:.1f}" width="{w+4:.1f}" height="12" fill="url(#cN)"/>')
    S(f'<rect x="{x:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}" fill="url(#{grad})"/>')
    S(f'<path d="M{x:.1f},{top:.1f} Q{x+w/2:.1f},{top-w*.7:.1f} {x+w:.1f},{top:.1f}Z" fill="url(#{grad})"/>')
    yy=top+random.uniform(16,30)
    while yy<base-18:
        S(f'<rect x="{x:.1f}" y="{yy:.1f}" width="{w:.1f}" height="1" fill="#000" opacity=".4"/>')
        yy+=random.uniform(14,26)
    py=top+random.uniform(20,34)
    while py<base-24:
        e=random.uniform(3,6)
        S(f'<rect x="{x-e:.1f}" y="{py:.1f}" width="{w+2*e:.1f}" height="2.2" fill="#02040f"/>')
        S(f'<line x1="{x-e:.1f}" y1="{py-5:.1f}" x2="{x+w+e:.1f}" y2="{py-5:.1f}" stroke="#7a6a78" stroke-width="1" stroke-dasharray="1 2.6" opacity=".6"/>')
        if lamps:
            if random.random()<.9: light(x-e+1,py-2.5,1.3,'o' if random.random()<.7 else 'w')
            if random.random()<.8: light(x+w+e-1,py-2.5,1.3,'o' if random.random()<.7 else 'w')
            if random.random()<.5: light(x+w/2,py-2.5,1.1,'w')
        py+=random.uniform(24,42)
    lx=x+w*.28
    S(f'<line x1="{lx:.1f}" y1="{top+8:.1f}" x2="{lx:.1f}" y2="{base-12:.1f}" stroke="#01030c" stroke-width="2.4"/>')
    S(f'<line x1="{lx:.1f}" y1="{top+8:.1f}" x2="{lx:.1f}" y2="{base-12:.1f}" stroke="#8a7a80" stroke-width="1.2" stroke-dasharray="1 2.2" opacity=".5"/>')
    S(f'<rect x="{x+w+1.5:.1f}" y="{top+h*.1:.1f}" width="3" height="{h*.88:.1f}" fill="url(#pipe)"/>')
    for _ in range(3):
        ny=top+random.uniform(h*.25,h*.9)
        S(f'<rect x="{x-9:.1f}" y="{ny:.1f}" width="9" height="2.6" fill="url(#pipe)"/>')
    if random.random()<.3: light(x+w/2,top-w*.7,1.4,'r')

def rack(x0,x1,y,posts,levels=2):
    n=int((x1-x0)/posts)
    for i in range(n+1):
        px=x0+i*posts
        S(f'<rect x="{px:.1f}" y="{y:.1f}" width="2.4" height="{GY-y:.1f}" fill="#02040f"/>')
        if i<n: S(f'<line x1="{px:.1f}" y1="{GY:.1f}" x2="{px+posts:.1f}" y2="{y+levels*11:.1f}" stroke="#02040f" stroke-width="1"/>')
    for l in range(levels+1):
        S(f'<rect x="{x0:.1f}" y="{y+l*11:.1f}" width="{x1-x0:.1f}" height="2.2" fill="#02040f"/>')
    for l in range(levels):
        for k in range(3):
            S(f'<rect x="{x0:.1f}" y="{y+l*11+3+k*2.8:.1f}" width="{x1-x0:.1f}" height="1.6" fill="{random.choice(["#1a2650","#2c3a6c","#4a5a8a","#5a4a52"])}"/>')
        S(f'<rect x="{x0:.1f}" y="{y+l*11+3:.1f}" width="{x1-x0:.1f}" height="0.6" fill="#ffb070" opacity=".35"/>')
    lrow(x0,x1,y-2,9,'o',1.0)
    lrow(x0,x1,y+levels*11+4,16,'w',.9)

def tank(x,w,h,floating=True):
    S(f'<rect x="{x:.1f}" y="{GY-h:.1f}" width="{w:.1f}" height="{h:.1f}" fill="url(#cM)"/>')
    S(f'<ellipse cx="{x+w/2:.1f}" cy="{GY-h:.1f}" rx="{w/2:.1f}" ry="{w*.045:.1f}" fill="#1d2a58"/>')
    S(f'<ellipse cx="{x+w/2:.1f}" cy="{GY-h:.1f}" rx="{w/2:.1f}" ry="{w*.045:.1f}" fill="none" stroke="#b08060" stroke-width=".8" opacity=".55"/>')
    S(f'<polyline points="{x+w*.2:.1f},{GY:.1f} {x+w*.5:.1f},{GY-h*.55:.1f} {x+w*.25:.1f},{GY-h:.1f}" fill="none" stroke="#01030c" stroke-width="1.3"/>')
    lrow(x+2,x+w-2,GY-h-1,5,'o',.8,.2)
    S(f'<rect x="{x:.1f}" y="{GY-h*0.4:.1f}" width="{w:.1f}" height="{h*.4:.1f}" fill="url(#lit)" opacity=".7"/>')

def furnace(x,w,h):
    S(f'<rect x="{x:.1f}" y="{GY-h:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#070d26"/>')
    S(f'<rect x="{x:.1f}" y="{GY-h:.1f}" width="{w:.1f}" height="1.4" fill="#8a6a62" opacity=".7"/>')
    S(f'<rect x="{x+w*.3:.1f}" y="{GY-h-h*.6:.1f}" width="{w*.4:.1f}" height="{h*.6:.1f}" fill="url(#cN)"/>')
    S(f'<rect x="{x+4:.1f}" y="{GY-h*.35:.1f}" width="{w-8:.1f}" height="3" fill="#ff9a3c" opacity=".85"/>')
    light(x+w/2,GY-h*.35+1,2.6,'o')

def aircooler(x,w):
    h=16
    S(f'<rect x="{x:.1f}" y="{GY-h-12:.1f}" width="{w:.1f}" height="3" fill="#02040f"/>')
    for k in range(int(w/7)):
        S(f'<rect x="{x+2+k*7:.1f}" y="{GY-h-9:.1f}" width="5" height="9" fill="#10183a"/>')
    for k in (0.1,0.5,0.9): S(f'<rect x="{x+w*k:.1f}" y="{GY-h-9:.1f}" width="2" height="{h+9:.1f}" fill="#02040f"/>')
    lrow(x+3,x+w-3,GY-h-12,8,'w',.9)

def lowbld(x,w,h):
    S(f'<rect x="{x:.1f}" y="{GY-h:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#04081c"/>')
    S(f'<rect x="{x:.1f}" y="{GY-h:.1f}" width="{w:.1f}" height="1.3" fill="#a07a68" opacity=".5"/>')
    for r_ in range(max(1,int(h/9))):
        for k in range(int(w/8)):
            if random.random()<.6:
                c=random.choice(['#ffd89a','#ffd89a','#dff0ff'])
                S(f'<rect x="{x+3+k*8:.1f}" y="{GY-h+5+r_*8:.1f}" width="3.4" height="2.8" fill="{c}" opacity=".9"/>')

def stack(x,w,h,bands=True):
    S(f'<polygon points="{x:.1f},{GY:.1f} {x+w:.1f},{GY:.1f} {x+w*.76:.1f},{GY-h:.1f} {x+w*.24:.1f},{GY-h:.1f}" fill="url(#cM)"/>')
    if bands:
        k=0
        while k<h*.55:
            S(f'<rect x="{x+w*.3:.1f}" y="{GY-h+k:.1f}" width="{w*.4:.1f}" height="7" fill="#c8402e" opacity=".65"/>');k+=26
    light(x+w/2,GY-h,2,'r'); light(x+w/2,GY-h*.55,1.5,'r')

def plume(x,y,drift,hh,w):
    pts=f'M{x-w/2:.0f},{y} C{x-w:.0f},{y-hh*.4:.0f} {x+drift*.5-w*1.6:.0f},{y-hh*.7:.0f} {x+drift-w*2.6:.0f},{y-hh:.0f} L{x+drift+w*2.6:.0f},{y-hh:.0f} C{x+drift*.5+w*1.6:.0f},{y-hh*.7:.0f} {x+w:.0f},{y-hh*.4:.0f} {x+w/2:.0f},{y} Z'
    S(f'<path d="{pts}" fill="url(#plm)" filter="url(#smoke)"/>')

def flare(fx,h,sc_):
    ft=GY-h
    S(f'<g stroke="#02040f" fill="none"><line x1="{fx-6*sc_}" y1="{GY}" x2="{fx-1.5}" y2="{ft}" stroke-width="1.5"/><line x1="{fx+6*sc_}" y1="{GY}" x2="{fx+1.5}" y2="{ft}" stroke-width="1.5"/>')
    y=GY
    while y>ft+10:
        ny=y-20
        w0=6*sc_*(1-(GY-y)/(GY-ft)*.75);w1=6*sc_*(1-(GY-ny)/(GY-ft)*.75)
        S(f'<line x1="{fx-w0:.1f}" y1="{y:.1f}" x2="{fx+w1:.1f}" y2="{ny:.1f}" stroke-width=".8"/><line x1="{fx+w0:.1f}" y1="{y:.1f}" x2="{fx-w1:.1f}" y2="{ny:.1f}" stroke-width=".8"/>')
        y=ny
    S('</g>')
    S(f'<line x1="{fx+1.5}" y1="{GY}" x2="{fx+1.5}" y2="{ft}" stroke="#ff9a50" stroke-width="1" opacity=".35"/>')
    S(f'<rect x="{fx-3:.1f}" y="{ft-12:.1f}" width="6" height="14" fill="#06102a"/>')
    fyb=ft-12
    S(f'<ellipse cx="{fx}" cy="{fyb-16*sc_}" rx="{110*sc_:.0f}" ry="{95*sc_:.0f}" fill="url(#fl)"/>')
    k=sc_
    S(f'<g filter="url(#fire)"><path d="M{fx-6*k},{fyb} C{fx-18*k},{fyb-22*k} {fx-8*k},{fyb-38*k} {fx-2*k},{fyb-70*k} C{fx+9*k},{fyb-44*k} {fx+22*k},{fyb-26*k} {fx+6*k},{fyb}Z" fill="url(#flm)"/>'
      f'<path d="M{fx-3.5*k},{fyb} C{fx-9*k},{fyb-16*k} {fx-3*k},{fyb-26*k} {fx},{fyb-46*k} C{fx+5*k},{fyb-28*k} {fx+10*k},{fyb-16*k} {fx+3.5*k},{fyb}Z" fill="#ffe8a0"/>'
      f'<path d="M{fx-2*k},{fyb} C{fx-4*k},{fyb-9*k} {fx-1*k},{fyb-15*k} {fx},{fyb-24*k} C{fx+2*k},{fyb-15*k} {fx+4*k},{fyb-8*k} {fx+2*k},{fyb}Z" fill="#fffbe8"/></g>')
    S(f'<circle cx="{fx}" cy="{fyb-10*k}" r="{30*k:.0f}" fill="#ffb060" opacity=".4" filter="url(#b10)"/>')
    return fx

# ---------- compose ----------
far()
# mid
mid=[(380,12,120),(430,14,150),(500,12,135),(552,14,170),(615,12,140),(690,14,160),(760,12,150),(830,14,175),(910,12,130),(990,14,160),(1070,12,115),(1150,14,140),(1230,12,105),(1300,14,125),(1380,12,95)]
for x,w,hh in mid: column(x,w,GY-hh,GY,'cF',lamps=False)
rack(330,1250,GY-36,32,2)
stack(1190,12,230); stack(540,10,185); stack(960,9,210)
plume(1196,GY-230,-190,110,9); plume(545,GY-185,-170,95,8); plume(964,GY-210,-150,100,9)
# hero
hero=[(420,18,190),(470,26,140),(520,16,215),(575,28,160),(630,18,235),(685,26,150),(735,18,200),(790,30,168),(850,20,245),(905,26,185),(958,16,225),(1012,28,160),(1068,22,205),(1120,18,145),(1170,28,180),(1230,16,125),(1275,24,150),(1330,18,105),(1380,26,90)]
random.seed(5)
extra=[(448,10,120),(500,9,170),(553,10,130),(603,9,190),(660,10,140),(712,9,175),(763,10,125),(822,9,195),(878,10,150),(932,9,170),(985,10,120),(1040,9,185),(1095,10,135),(1148,9,160),(1205,10,110),(1255,9,140),(1305,10,95)]
for x,w,hh in extra: column(x,w,GY-hh*.8,GY,'cM')
for x,w,hh in hero: column(x,w,GY-hh*.82,GY,'cN')
for i in range(len(hero)-1):
    x1=hero[i][0]+hero[i][1];x2=hero[i+1][0]
    if x2-x1<4: continue
    y=GY-min(hero[i][2],hero[i+1][2])*.82*random.uniform(.3,.65)
    S(f'<rect x="{x1:.1f}" y="{y:.1f}" width="{x2-x1:.1f}" height="2.4" fill="url(#pipe)"/><rect x="{x1:.1f}" y="{y:.1f}" width="{x2-x1:.1f}" height="0.6" fill="#ffb878" opacity=".4"/>')
for x,w,h in [(1000,60,26),(1072,64,30),(1150,60,24),(1226,66,28),(1304,60,22),(340,48,18),(392,40,22)]: tank(x,w,h)
for x,w,h in [(560,36,28),(748,34,24),(1010,40,26)]: furnace(x,w,h)
for x,w in [(430,90),(640,80),(880,74),(1100,90)]: aircooler(x,w)
for x,w,h in [(470,44,17),(700,40,15),(1330,70,19)]: lowbld(x,w,h)
flare(1240,205,1.0); flare(682,150,.7)
# bank + foreground lights
S(f'<rect y="{GY-3}" x="300" width="1200" height="6" fill="#03060f"/>')
lrow(330,1500,GY-1,11,'o',1.0,.6)

random.seed(33)
# ---------- assemble ----------
a('<g mask="url(#m1)"><g mask="url(#m2)">')
a(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
a(f'<rect width="{W}" height="{H}" fill="url(#pol)"/>')
for _ in range(70): a(f'<circle cx="{random.uniform(0,W):.0f}" cy="{random.uniform(0,170):.0f}" r="{random.uniform(.4,1):.1f}" fill="#d8e6ff" opacity="{random.uniform(.15,.5):.2f}"/>')
a('<g filter="url(#cloud)">'+''.join(f'<ellipse cx="{random.uniform(500,1500):.0f}" cy="{random.uniform(160,260):.0f}" rx="{random.uniform(120,260):.0f}" ry="{random.uniform(6,14):.0f}" fill="#d07a4a" opacity="{random.uniform(.18,.38):.2f}"/>' for _ in range(7))+'</g>')
a('<g filter="url(#cloud)">'+''.join(f'<ellipse cx="{random.uniform(300,1500):.0f}" cy="{random.uniform(40,150):.0f}" rx="{random.uniform(160,300):.0f}" ry="{random.uniform(8,16):.0f}" fill="#3a5aa0" opacity="{random.uniform(.12,.28):.2f}"/>' for _ in range(5))+'</g>')
# water base
a(f'<rect y="{GY}" width="{W}" height="{H-GY}" fill="url(#wat)"/>')
# scene def
lg=[]
for x,y,r,t in lights:
    lg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*(3 if t=='r' else 6):.1f}" fill="url(#g{t.upper()})" opacity="{.35 if t=='r' else .6}"/>')
lc=[]
for x,y,r,t in lights:
    col={'o':'#ffe6bd','w':'#ffffff','c':'#e8fbff','r':'#ff6a58'}[t]
    lc.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*.8:.1f}" fill="{col}"/>')
a('<defs><g id="scene">'+''.join(sc)+'<g style="mix-blend-mode:screen">'+''.join(lg)+'</g>'+''.join(lc)+'</g></defs>')
a('<use href="#scene"/>')
a(f'<rect y="{GY-60}" width="{W}" height="64" fill="url(#fog)"/>')
# reflection
a(f'<g clip-path="url(#water)" mask="url(#mr)"><g filter="url(#rip)" opacity=".5" transform="translate(0,{2*GY}) scale(1,-1)"><use href="#scene"/></g></g>')
a(f'<rect y="{GY}" width="{W}" height="1.2" fill="#c08060" opacity=".35"/>')
# flare glints on water
for fx,hh in ((1240,.8),(682,.5)):
    a(f'<g filter="url(#b2)" style="mix-blend-mode:screen">'+''.join(f'<rect x="{fx-random.uniform(2,14):.0f}" y="{GY+4+k*5}" width="{random.uniform(5,26):.0f}" height="1.6" fill="#ffa850" opacity="{hh*random.uniform(.2,.6):.2f}"/>' for k in range(18))+'</g>')
# haze above structures
a(f'<rect y="{GY-110}" width="{W}" height="115" fill="url(#fog)" opacity=".3"/>')
a(f'<rect width="{W}" height="{H}" filter="url(#grain)" opacity=".13"/>')
a('</g></g></svg>')
open('refinery4.svg','w').write('\n'.join(o))
print(len('\n'.join(o)))
