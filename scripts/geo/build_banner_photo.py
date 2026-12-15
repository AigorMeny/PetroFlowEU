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
# dół zdjęcia lekko ciemnieje (brzeg), bez twardego pasa
bank=np.clip((np.arange(SHORE)-(SHORE-44))/44,0,1)[:,None,None]**1.4
land=land*(1-bank*0.55)+np.array([[[.04,.025,.012]]],'f4')*bank*0.55
# ---- rzeka: fale z perspektywą + odbicie
R=H-SHORE
Y2,X2=np.mgrid[0:R,0:W].astype('f4')
pp=(Y2+14)/R                                   # 0 przy horyzoncie, 1 na dole
u=X2/(70+520*pp)
v=np.log(Y2+10)*15.0
wave=(0.55*np.sin(v+0.9*np.sin(u*1.1+v*0.35))+0.30*np.sin(v*1.9+u*0.7+2.0)+0.15*np.sin(v*3.4-u*1.6))   # ok. -1..1
wave+=0.25*np.sin(X2/310.0+Y2/70.0)
nzw=cv2.GaussianBlur(cv2.resize(rng.rand(R//5+2,W//90+2).astype('f4'),(W,R),interpolation=cv2.INTER_CUBIC),(0,0),sigmaX=26,sigmaY=5)
nzw=(nzw-nzw.mean())/nzw.std()
wave=wave*(0.55+0.45*np.clip(nzw+0.6,0,1.6))+0.35*nzw*np.clip(pp*2,0,1)       # przerywane, nieregularne grzbiety
refl=land[SHORE-R:SHORE][::-1].copy()
shift=(wave*(3+9*pp)).astype(int)
refl=refl[np.arange(R)[:,None],(np.arange(W)[None,:]+shift)%W]
refl=cv2.GaussianBlur(refl,(0,0),sigmaX=2.2,sigmaY=4.0)
streak=cv2.blur(np.where(refl>0.5,refl,0).astype('f4'),(3,71))
yy=np.arange(R)[:,None]
fade=np.exp(-yy/R*1.35)[...,None]
wt=np.linspace(0,1,R)[:,None,None]
wbase0=np.array([[[.15,.065,.024]]],'f4')*(1-wt)+np.array([[[.07,.026,.01]]],'f4')*wt
top=land[SHORE-1:SHORE]                       # kolor nieba na horyzoncie, per kolumna
t1=np.clip(np.arange(R)/90.0,0,1)[:,None,None]
wbase=top*(1-t1)*0.95+wbase0*t1
water=wbase+refl*0.85*fade+streak*0.65*fade
light=np.clip((wave+1)/2,0,1)[...,None]
water*= (0.78+0.55*light)                      # jasne i ciemne grzbiety fal
crest=np.clip(wave-0.35,0,1)[...,None]**1.6
glow_x=np.exp(-((X2/W-0.74)/0.30)**2)[...,None]*0.8+0.25   # więcej odblasku pod rafinerią
water+=crest*np.array([[[1.0,.62,.30]]],'f4')*0.55*glow_x*(0.5+0.5*np.exp(-Y2/R*2.0))[...,None]
# mgła na styku brzeg/woda - miękkie przejście
mist=np.exp(-Y2/30.0)[...,None]*np.array([[[.30,.15,.06]]],'f4')*0.6*glow_x
water+=mist
mistland=np.exp(-((np.arange(SHORE)[::-1])/46.0))[:,None,None]*np.array([[[.30,.15,.06]]],'f4')*0.5*(np.exp(-((np.arange(W)/W-0.74)/0.30)**2)[None,:,None]*0.8+0.2)
land=land+mistland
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
