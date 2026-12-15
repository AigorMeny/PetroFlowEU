import numpy as np, random, math
from PIL import Image, ImageDraw, ImageFilter
random.seed(7); np.random.seed(7)
W,H=3840,1056
def noise(sc,seed):
    r=np.random.RandomState(seed); n=r.rand(H//sc+2,W//sc+2).astype('f4')
    return np.asarray(Image.fromarray((n*255).astype('u1')).resize((W,H),Image.BICUBIC),dtype='f4')/255
def fbm(): 
    return sum(noise(s,i)*a for i,(s,a) in enumerate([(420,.5),(210,.28),(100,.14),(48,.08)]))/1.0
y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None,:]
top=np.array([8,18,52.]);mid=np.array([16,44,112.]);hor=np.array([34,92,190.])
t=np.clip(y/.78,0,1)[...,None]
sky=top*(1-t)**1.2+mid*(1-abs(t*2-1))*.0 
sky=np.where(t<.6, top+(mid-top)*(t/.6), mid+(hor-mid)*((t-.6)/.4))
sky=np.broadcast_to(sky,(H,W,3)).copy()
c=fbm(); c=np.clip((c-.35)*1.8,0,1)
sky*= (0.55+0.75*c)[...,None]
# light wave streaks on right
yy,xx=np.mgrid[0:H,0:W].astype('f4')
wave=np.zeros((H,W),'f4')
for k,(amp,ph,off,wd) in enumerate([(70,0,.40,5),(90,.6,.43,9),(60,1.2,.47,4),(110,.3,.38,14),(50,2,.45,3)]):
    cy=H*off+amp*np.sin(xx/520+ph)*np.clip((xx/W-.45)*2.2,0,1)-np.clip((xx/W-.55),0,1)*260*(k%3-1)*.4
    wave+=np.exp(-((yy-cy)/wd)**2)*np.clip((xx/W-.5)*3,0,1)*(.9-k*.1)
wave=np.asarray(Image.fromarray(np.clip(wave*255,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(5)),dtype='f4')/255
sky+=wave[...,None]*np.array([90,170,255.])*1.1
# horizon glow
g=np.exp(-((yy-H*.60)/(H*.20))**2)[...,None]*np.array([40,110,230.])*.55
sky+=g
sky+=np.exp(-((yy-H*.58)/(H*.12))**2)[...,None]*np.exp(-((xx-W*.52)/(W*.30))**2)[...,None]*np.array([70,40,10.])*.55
base=Image.fromarray(np.clip(sky,0,255).astype('u1')).convert('RGB')
# silhouette layers
gy=int(H*.62)
BEAC=[]
def layer(seed,hs,ws,gyo,dens,lightp,spacing):
    random.seed(seed)
    sil=Image.new('L',(W,H),0); d=ImageDraw.Draw(sil)
    lt=Image.new('RGB',(W,H),(0,0,0)); ld=ImageDraw.Draw(lt)
    rim=Image.new('L',(W,H),0); rd=ImageDraw.Draw(rim)
    g=gy+gyo
    def lamp(px,py,r=2,col=(190,225,255)):
        if random.random()<lightp:
            ld.ellipse([px-r,py-r,px+r,py+r],fill=col)
            if r>=5 and random.random()<.35: BEAC.append((px,py))
    x0=20
    while x0<W:
        kind=random.choices(['column','stack','lattice','vessel','flare'],[5,3,3,3,1])[0]
        near=0.25<x0/W<0.65
        h=int(random.randint(130,430)*hs*(1.25 if near else 1)); w=int(random.randint(14,44)*ws); top=g-h
        if kind=='column':
            d.rectangle([x0-w//2,top,x0+w//2,g],fill=255); rd.line([x0-w//2,top,x0-w//2,g],fill=255,width=3)
            d.pieslice([x0-w//2,top-w//2,x0+w//2,top+w//2],180,360,fill=255)
            for yy_ in range(top+int(25*ws),g,int(34*ws)+10):
                d.rectangle([x0-w//2-5,yy_,x0+w//2+5,yy_+5],fill=255)
            d.line([x0+w//2+8,top+20,x0+w//2+8,g],fill=255,width=3)
            lamp(x0,top-w//2,4,(255,255,255))
        elif kind=='stack':
            d.polygon([(x0-w//2,g),(x0+w//2,g),(x0+w//5,top),(x0-w//5,top)],fill=255); lamp(x0,top-4,5,(255,255,255))
        elif kind=='vessel':
            hh=h//2; d.rounded_rectangle([x0-w,g-hh,x0+w,g],radius=w//2,fill=255)
            for i in range(0,hh,int(30*ws)+10): d.line([x0-w-8,g-i,x0-w,g-i],fill=255,width=3)
            lamp(x0,g-hh-3,3)
        elif kind=='flare':
            d.rectangle([x0-3,top-60,x0+3,g],fill=255); ld.ellipse([x0-5,top-78,x0+5,top-58],fill=(255,150,50)); ld.ellipse([x0-2,top-72,x0+2,top-62],fill=(255,235,170)); lamp(x0,top-66,6,(255,255,255))
        else:
            for xx_ in (x0-w//2,x0+w//2): d.line([xx_,top,xx_,g],fill=255,width=4)
            for yy_ in range(top,g,26): d.line([x0-w//2,yy_,x0+w//2,yy_+26],fill=255,width=2); d.line([x0+w//2,yy_,x0-w//2,yy_+26],fill=255,width=2)
        for _ in range(int(h*dens/115)): lamp(x0+random.randint(-w//2,w//2),random.randint(top,g-10),random.choice([1,2,2,3]),random.choice([(170,215,255),(255,255,255),(110,190,255),(255,196,120),(255,170,90)]))
        x0+=int(random.randint(spacing//2,spacing)*ws**.5)
    for _ in range(int(40*hs)):  # pipe racks with supports
        py=g-random.randint(40,200); px=random.randint(0,W-500); L=random.randint(250,800)
        d.line([px,py,px+L,py],fill=255,width=random.choice([4,6,9])); d.line([px,py-14,px+L,py-14],fill=255,width=3)
        for i in range(0,L,70): d.line([px+i,py,px+i,g],fill=255,width=3)
    for _ in range(50):
        px=random.randint(0,W); w=random.randint(100,300); h=random.randint(36,90)
        d.rectangle([px,g-h,px+w,g],fill=255); d.pieslice([px,g-h-16,px+w,g-h+16],180,360,fill=255)
    d.rectangle([0,g,W,g+12],fill=255)
    return sil.filter(ImageFilter.GaussianBlur(1.0)),lt,rim.filter(ImageFilter.GaussianBlur(2))
b=np.asarray(base,dtype='f4')
out=b.copy(); Ltot=np.zeros((H,W,3),'f4')
for seed,hs,ws,gyo,dens,lp,sp,col,blur in [(5,.55,.6,-110,.4,.35,40,(26,62,138),4.5),(11,.8,.8,-70,.7,.5,60,(14,38,96),2.5),(23,1.0,1.0,0,1.0,.55,95,(4,9,24),0)]:
    sil,lt,rim=layer(seed,hs,ws,gyo,dens,lp,sp)
    if blur: sil=sil.filter(ImageFilter.GaussianBlur(blur))
    S=np.asarray(sil,dtype='f4')[...,None]/255
    out=out*(1-S)+np.array(col,'f4')*S
    out+=np.asarray(rim,dtype='f4')[...,None]/255*S*np.array([30,90,200.])*(.5 if blur else .9)
    Ltot+=np.asarray(lt,dtype='f4')*(.6 if blur else 1)
lt=Image.fromarray(np.clip(Ltot,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(.7))
bl=np.asarray(lt.filter(ImageFilter.GaussianBlur(12)),dtype='f4'); bl2=np.asarray(lt.filter(ImageFilter.GaussianBlur(38)),dtype='f4')
out+=np.asarray(lt,dtype='f4')+bl*1.5+bl2*2.0
# ground: sparse lights + haze
random.seed(5)
gl=Image.new('RGB',(W,H)); gd=ImageDraw.Draw(gl)
for _ in range(140):
    px,py=random.randint(0,W),random.randint(gy-6,gy+6); gd.ellipse([px-2,py-2,px+2,py+2],fill=random.choice([(170,215,255),(90,170,255)]))
glb=gl.filter(ImageFilter.GaussianBlur(1)); out+=np.asarray(glb,dtype='f4')+np.asarray(gl.filter(ImageFilter.GaussianBlur(16)),dtype='f4')*1.4
m=fbm()[...,None]*np.exp(-((yy-gy+60)/(H*.14))**2)[...,None]*np.array([50,115,225.])*.7
out+=m
# --- water with reflection
R=H-(gy+12)
src=out[gy+11-R:gy+11][::-1].copy()          # mirrored scene
ii=np.arange(R)[:,None]
shift=(np.sin(ii/23.0)*5*(1+ii/R*3)+np.sin(ii/7.0)*2).astype(int)
cols=(np.arange(W)[None,:]+shift)%W
refl=src[np.arange(R)[:,None],cols]
rim_=Image.fromarray(np.clip(refl,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(7))
refl=np.asarray(rim_,dtype='f4')
# stripy ripples
rip=(0.85+0.15*np.sin(ii/40.0+np.arange(W)[None,:]/210.0))
fade=np.exp(-ii/R*1.1)
wt=np.linspace(0,1,R)[:,None,None]
wbase=np.array([6,18,52.])*(1-wt)+np.array([3,8,26.])*wt
water=wbase+refl*(0.85*fade*rip)[...,None]*np.array([0.8,1.0,1.15])
# light glints on water
gl2=np.zeros((R,W),'f4'); rr=np.random.RandomState(9)
for _ in range(500):
    gx=rr.randint(0,W); gyy=rr.randint(0,int(R*.7)); gl2[gyy,gx:gx+rr.randint(20,90)]=rr.rand()*180
gl2=np.asarray(Image.fromarray(np.clip(gl2,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(1.6)),dtype='f4')*np.exp(-ii/R*2.2)
water+=gl2[...,None]*np.array([.5,.8,1.])
edge=np.clip(1-np.arange(R)[:,None]/10,0,1)[...,None]*np.array([40,110,220.])*.5
out[gy+12:]=water+edge

import cv2
lt8=np.clip(Ltot,0,255).astype('u1')
core=np.zeros((H,W,3),'u1')
for (bx,by) in BEAC: cv2.circle(core,(int(bx),int(by)),4,(255,255,255),-1)
star=np.zeros((H,W,3),'f4')
for L,gain,vert in [(121,.5,False),(121,.3,True)]:
    k=(np.hanning(L)**3).astype('f4'); k=k/k.sum()*6
    kern=k.reshape(-1,1) if vert else k.reshape(1,-1)
    star+=cv2.filter2D(core,-1,kern).astype('f4')*gain
out+=star
# long vertical reflections of lights on water
R2=H-(gy+12)
src2=lt8[gy+11-R2:gy+11][::-1]
streak=cv2.blur(src2,(5,121)).astype('f4')
sh=(np.sin(np.arange(R2)[:,None]/3.3)*2).astype(int)
streak=streak[np.arange(R2)[:,None],(np.arange(W)[None,:]+sh)%W]
out[gy+12:]+=streak*np.exp(-np.arange(R2)[:,None,None]/R2*1.4)*1.3
# chromatic aberration + vignette
o8=np.clip(out,0,255).astype('u1')
o8[...,0]=np.roll(o8[...,0],2,axis=1); o8[...,2]=np.roll(o8[...,2],-2,axis=1)
vig=1-0.35*(((xx/W-.5)*1.5)**2+((yy/H-.45)*1.1)**2)
out=o8.astype('f4')*vig[...,None]
out+=np.random.randn(H,W,1)*2.2
rgb=np.clip(out,0,255).astype('u1')
# alpha fades
a=np.ones((H,W),'f4')
a*=np.clip(x/0.22,0,1)[0][None,:]**1.3
a*=np.clip((1-x)/0.04,0,1)[0][None,:]
a*=np.clip((1-y)/0.22,0,1)**1.1
a=np.broadcast_to(a,(H,W))
img=Image.fromarray(np.dstack([rgb,(a*255).astype('u1')]),'RGBA')
img.save('assets/refinery-banner.webp',quality=88,method=6)
img.convert('RGB').save('../banner_preview.png')
