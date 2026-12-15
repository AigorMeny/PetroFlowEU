#!/usr/bin/env python3
"""Baner z prawdziwego zdjęcia rafinerii (assets/refinery-photo-src.jpg): odszumienie, powiększenie, dopasowanie kolorów, wypełnienie nieba w lewo."""
import cv2, numpy as np
W,H=3840,1056
src=cv2.imread('assets/refinery-photo-src.jpg')
src=cv2.fastNlMeansDenoisingColored(src,None,5,5,7,21)
sc=H/src.shape[0]; pw=int(src.shape[1]*sc)
ph=cv2.resize(src,(pw,H),interpolation=cv2.INTER_CUBIC)
bl=cv2.GaussianBlur(ph,(0,0),2.2); ph=cv2.addWeighted(ph,1.7,bl,-0.7,0)     # unsharp
f=ph.astype('f4')/255
# grading: głębsze cienie w granat, delikatnie podbity kontrast i błękit
f=np.clip((f-0.04)*1.12,0,1)**1.08
f[...,0]*=1.04; f[...,2]*=0.97; f*=0.9   # BGR: więcej niebieskiego
# tło po lewej: rozciągnięty profil lewego brzegu zdjęcia
col=f[:,:8].mean(axis=1,keepdims=True); sky=col[:int(H*.35)].mean(axis=0,keepdims=True)
t=np.linspace(0,1,H)[:,None,None]; col=(sky*(1-t*0.5)+np.array([[[.10,.05,.02]]],'f4')*t*0.5)*0.62
left=np.repeat(col,W,axis=1)
rng=np.random.RandomState(4)
nz=cv2.resize(rng.rand(H//60+2,W//60+2).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)
nz=cv2.GaussianBlur(nz,(0,0),30); left=left*(0.9+0.2*nz[...,None])
canvas=left.copy(); x0=W-pw
ramp=np.clip((np.arange(pw)/ (pw*0.38)),0,1)**1.5
canvas[:,x0:]=left[:,x0:]*(1-ramp)[None,:,None]+f*ramp[None,:,None]
# winieta + ziarno
yy,xx=np.mgrid[0:H,0:W].astype('f4')
canvas*= (1-0.25*(((xx/W-.65)*1.3)**2+((yy/H-.45)*0.9)**2))[...,None]
canvas+=rng.randn(H,W,1).astype('f4')*0.012
rgb=np.clip(canvas*255,0,255).astype('u1')[...,::-1]
a=np.ones((H,W),'f4')
a*=np.clip(xx[0]/(W*.24),0,1)[None,:]**1.3
a*=np.clip((W-xx[0])/(W*.02),0,1)[None,:]
a*=np.clip((H-yy[:,0])/(H*.20),0,1)[:,None]**1.1
from PIL import Image
img=Image.fromarray(np.dstack([rgb,(a*255).astype('u1')]),'RGBA')
img.save('assets/refinery-banner.webp',quality=90,method=6)
img.convert('RGB').save('../banner_preview.png')
print('ok',pw)
