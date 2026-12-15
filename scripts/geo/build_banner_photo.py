#!/usr/bin/env python3
"""Baner ze zdjęcia rafinerii (assets/refinery-photo-src.jpg): odszumienie, powiększenie, dopasowanie kolorów,
wypełnienie nieba w lewo i RZEKA z odbiciem u dołu."""
import cv2, numpy as np
from PIL import Image
W,H=3840,1056; SHORE=730            # linia brzegu; poniżej woda
src=cv2.imread('assets/refinery-photo-src.jpg')
src=cv2.fastNlMeansDenoisingColored(src,None,5,5,7,21)
src=src[:int(src.shape[0]*0.865)]    # ucinamy dolny pas z asfaltem i gaśnicami
sc=SHORE/src.shape[0]; pw=int(src.shape[1]*sc)
ph=cv2.resize(src,(pw,SHORE),interpolation=cv2.INTER_LANCZOS4)
bl=cv2.GaussianBlur(ph,(0,0),2.0); ph=cv2.addWeighted(ph,1.6,bl,-0.6,0)
f=ph.astype('f4')/255
f=np.clip((f-0.04)*1.12,0,1)**1.08
f[...,0]*=1.05; f[...,2]*=0.97; f*=0.92
rng=np.random.RandomState(4)
# niebo po lewej: pionowy profil lewego brzegu zdjęcia
col=f[:,:8].mean(axis=1,keepdims=True); sky=col[:int(SHORE*.4)].mean(axis=0,keepdims=True)
t=np.linspace(0,1,SHORE)[:,None,None]
col=(sky*(1-t*.55)+np.array([[[.10,.05,.02]]],'f4')*t*.55)*0.64
land=np.repeat(col,W,axis=1)
nz=cv2.GaussianBlur(cv2.resize(rng.rand(SHORE//60+2,W//60+2).astype('f4'),(W,SHORE),interpolation=cv2.INTER_CUBIC),(0,0),30)
land*=(0.9+0.2*nz[...,None])
x0=W-pw
ramp=np.clip(np.arange(pw)/(pw*0.34),0,1)**1.5
land[:,x0:]=land[:,x0:]*(1-ramp)[None,:,None]+f*ramp[None,:,None]
# dół zdjęcia wtapia się w ciemny brzeg
bank=np.clip((np.arange(SHORE)-(SHORE-70))/70,0,1)[:,None,None]
land=land*(1-bank*0.85)+np.array([[[.03,.02,.01]]],'f4')*bank*0.85
# ---- rzeka: odbicie lustrzane + zmarszczki
R=H-SHORE
refl=land[SHORE-R:SHORE][::-1].copy()                       # odbicie
yy=np.arange(R)[:,None]
shift=(np.sin(yy/5.5)*3+np.sin(yy/23.0)*5*(1+yy/R)).astype(int)
cols=(np.arange(W)[None,:]+shift)%W
refl=refl[np.arange(R)[:,None],cols]
refl=cv2.GaussianBlur(refl,(0,0),sigmaX=2.0,sigmaY=5.0)
streak=cv2.blur(np.where(refl>0.5,refl,0).astype('f4'),(3,71))   # długie pionowe smugi świateł
fade=np.exp(-yy/R*1.5)[...,None]
wt=np.linspace(0,1,R)[:,None,None]
wbase=np.array([[[.16,.07,.02]]],'f4')*(1-wt)+np.array([[[.07,.025,.01]]],'f4')*wt   # BGR: ciemny granat
rip=(0.85+0.15*np.sin(yy/38.0+np.arange(W)[None,:]/190.0))[...,None]
water=wbase+refl*0.9*fade*rip+streak*0.7*fade
# poziome błyski
gl=np.zeros((R,W),'f4'); rr=np.random.RandomState(9)
for _ in range(450):
    gl[rr.randint(0,int(R*.8)),rr.randint(0,W-100):][:rr.randint(25,110)]=0
    yy0=rr.randint(0,int(R*.8)); xx0=rr.randint(0,W-120); gl[yy0,xx0:xx0+rr.randint(25,110)]=rr.rand()*0.5
gl=cv2.GaussianBlur(gl,(0,0),1.5)*np.exp(-np.arange(R)/R*2.0)[:,None]
water+=gl[...,None]*np.array([[[1.0,.75,.45]]],'f4')
edge=np.clip(1-yy/8,0,1)[...,None]*np.array([[[.9,.5,.2]]],'f4')*0.35
water+=edge
canvas=np.vstack([land,water])
# winieta + ziarno
Y,X=np.mgrid[0:H,0:W].astype('f4')
canvas*=(1-0.22*(((X/W-.65)*1.3)**2+((Y/H-.4)*0.9)**2))[...,None]
canvas+=rng.randn(H,W,1).astype('f4')*0.011
rgb=np.clip(canvas*255,0,255).astype('u1')[...,::-1]
a=np.ones((H,W),'f4')
a*=np.clip(X[0]/(W*.22),0,1)[None,:]**1.3
a*=np.clip((W-X[0])/(W*.02),0,1)[None,:]
a*=np.clip((H-Y[:,0])/(H*.22),0,1)[:,None]**1.1
img=Image.fromarray(np.dstack([rgb,(a*255).astype('u1')]),'RGBA')
img.save('assets/refinery-banner.webp',quality=90,method=6)
img.convert('RGB').save('../banner_preview.png')
print('ok',pw)
