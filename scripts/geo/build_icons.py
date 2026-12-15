#!/usr/bin/env python3
"""Ikony strony (favicon, apple-touch, og) = kółko z logo Petro Flow Europa (gradient stożkowy + ciemny środek)."""
import numpy as np, base64, io
from PIL import Image
STOPS=[(0,(0x4d,0xa3,0xff)),(1/3,(0x2d,0xd4,0xbf)),(2/3,(0xb4,0x8c,0xff)),(1,(0x4d,0xa3,0xff))]
def col(t):
    out=np.zeros(t.shape+(3,),'f4')
    for (a,ca),(b,cb) in zip(STOPS[:-1],STOPS[1:]):
        m=(t>=a)&(t<=b); w=((t-a)/(b-a))[...,None]
        out=np.where(m[...,None],np.array(ca,'f4')*(1-w)+np.array(cb,'f4')*w,out)
    return out
def render(n,pad=0.04,radius=0.22,bg=None):
    S=4; N=n*S
    y,x=np.mgrid[0:N,0:N].astype('f4'); cx=cy=(N-1)/2
    dx,dy=x-cx,y-cy; r=np.hypot(dx,dy)/(N/2)
    R=1-2*pad                                     # promień zewnętrzny pierścienia (ułamek połowy kadru)
    ang=(np.degrees(np.arctan2(dx,-dy))%360)       # od góry, zgodnie z ruchem wskazówek
    t=((ang-210)%360)/360
    ring=(r<=R)&(r>=R*26/40)
    img=np.zeros((N,N,4),'f4')
    # tło: zaokrąglony kwadrat
    k=radius*N; qx=np.abs(dx)-(N/2-k); qy=np.abs(dy)-(N/2-k)
    inside=(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0))<=k
    if bg is not None:
        img[...,:3]=np.array(bg,'f4'); img[...,3]=inside*255
    c=col(t)
    if bg is None:
        img[...,:3]=c; img[...,3]=ring*255      # kolor wszędzie: brak ciemnej obwódki po wygładzeniu
    else:
        img[ring,:3]=c[ring]
    im=Image.fromarray(np.clip(img,0,255).astype('u1'),'RGBA').resize((n,n),Image.LANCZOS)
    return im
for n,name,kw in [(512,'assets/icon-512.png',{}),(180,'assets/apple-touch-icon.png',{'radius':0.0,'pad':0.16,'bg':(0x0b,0x15,0x30)}),(32,'assets/favicon-32.png',{'pad':0.03}),(64,'assets/favicon-64.png',{'pad':0.03})]:
    render(n,**kw).save(name)
b=io.BytesIO(); render(256,pad=0.03).save(b,'PNG')
open('assets/favicon.svg','w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256"><image width="256" height="256" href="data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()+'"/></svg>')
print('ok')
