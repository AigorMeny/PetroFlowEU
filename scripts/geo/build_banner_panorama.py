#!/usr/bin/env python3
"""Baner z panoramy rafinerii (assets/refinery-panorama-src.png): korekta kolorów do motywu, mgła, wypełnienie nieba po lewej."""
import cv2, numpy as np
from PIL import Image
W,H=3840,1056
src=cv2.imread('assets/refinery-panorama-src.png')
sc=H/src.shape[0]; pw=int(src.shape[1]*sc)
ph=cv2.resize(src,(pw,H),interpolation=cv2.INTER_LANCZOS4)
bl=cv2.GaussianBlur(ph,(0,0),1.6); ph=cv2.addWeighted(ph,1.35,bl,-0.35,0)
f=ph.astype('f4')/255
# korekta: chłodniejsze, mniej pomarańczu, granatowe cienie zgodne z dashboardem (BGR)
f[...,2]*=0.80; f[...,1]*=0.97; f[...,0]*=1.10
lum=f.mean(axis=2,keepdims=True)
f=f+(np.array([[[0.06,0.02,0.0]]],'f4'))*(1-lum)               # granat w cieniach
f=np.clip((f-0.02)*1.05,0,1)
rng=np.random.RandomState(11)
Y,X=np.mgrid[0:H,0:pw].astype('f4')
def fbm(sx,sy,seed):
    r=np.random.RandomState(seed); n=np.zeros((H,pw),'f4')
    for k,(a,c) in enumerate([(1,1),(0.5,2),(0.25,4)]):
        g=cv2.resize(r.rand(H//int(sy/c)+2,pw//int(sx/c)+2).astype('f4'),(pw,H),interpolation=cv2.INTER_CUBIC); n+=a*g
    n=cv2.GaussianBlur(n,(0,0),sigmaX=sx/6,sigmaY=sy/9); return (n-n.min())/(n.max()-n.min())
HOR=int(H*0.775)                                   # linia brzegu w kadrze
# mgła 1: pas nad brzegiem, nieregularny, rozciągnięty poziomo
n1=fbm(520,90,1)
band=np.exp(-((Y-(HOR-30))/85.0)**2)
fog1=(0.35+0.9*n1)*band
# mgła 2: delikatna zawiesina w całym niebie, gęstsza nisko
n2=fbm(700,200,2)
fog2=np.clip(n2-0.35,0,1)*np.exp(-np.clip(Y-HOR,0,None)/60.0)*(0.25+0.75*(Y/HOR).clip(0,1)**1.5)
# mgła 3: unosząca się nad wodą tuż przy brzegu
n3=fbm(420,60,3)
fog3=np.exp(-np.clip(Y-HOR,0,None)/55.0)*(Y>HOR-8)*(0.3+0.8*n3)
fogc=np.array([[[0.62,0.40,0.24]]],'f4')            # BGR: jasny błękitny odcień
f=f*(1-np.clip(fog1*0.66+fog2*0.55+fog3*0.62,0,0.78)[...,None])+fogc*np.clip(fog1*0.66+fog2*0.55+fog3*0.62,0,0.78)[...,None]
# lekki glow od świateł
hi=np.clip(f.max(axis=2)-0.72,0,1)[...,None]*f
f+=cv2.GaussianBlur(hi,(0,0),18)*0.9
# lewa strona: rozciągnięcie lewego brzegu panoramy
col=cv2.GaussianBlur(f[:,:6].mean(axis=1,keepdims=True),(0,0),sigmaX=1,sigmaY=45)
left=np.repeat(col,W,axis=1)*0.78
nz=cv2.GaussianBlur(cv2.resize(rng.rand(H//70+2,W//70+2).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),30)
left*=(0.9+0.2*nz[...,None])
canvas=left.copy(); x0=W-pw
ramp=np.clip(np.arange(pw)/(pw*0.30),0,1)**1.6
canvas[:,x0:]=left[:,x0:]*(1-ramp)[None,:,None]+f*ramp[None,:,None]
YY,XX=np.mgrid[0:H,0:W].astype('f4')
canvas*=(1-0.20*(((XX/W-.62)*1.25)**2+((YY/H-.42)*0.9)**2))[...,None]
canvas+=rng.randn(H,W,1).astype('f4')*0.009
rgb=np.clip(canvas*255,0,255).astype('u1')[...,::-1]
a=np.ones((H,W),'f4')
a*=np.clip(XX[0]/(W*.20),0,1)[None,:]**1.3
a*=np.clip((W-XX[0])/(W*.015),0,1)[None,:]
a*=np.clip((H-YY[:,0])/(H*.12),0,1)[:,None]**1.0
img=Image.fromarray(np.dstack([rgb,(a*255).astype('u1')]),'RGBA')
img.save('assets/refinery-banner.webp',quality=90,method=6)
img.convert('RGB').save('../banner_preview.png')
print('ok',pw)
