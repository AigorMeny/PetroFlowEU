import json, math
src='/home/claude/nvkelso/natural-earth-vector/geojson/ne_50m_admin_0_countries.geojson'
out='/tmp/claude-0/-home-claude/713d7434-bc54-53d5-a442-be0e7de93ba2/scratchpad/geo/geo.json'
D=json.load(open('/tmp/claude-0/-home-claude/713d7434-bc54-53d5-a442-be0e7de93ba2/scratchpad/data3.json'))
DATA=set(D['ctry'].keys())
A3={'FRA':'FR','NOR':'NO','KOS':'XK','CYP':'CY'}
gj=json.load(open(src))
lon0,lat0=math.radians(15),math.radians(52)
def proj(lon,lat):
    l,p=math.radians(lon),math.radians(lat)
    k=math.sqrt(2/(1+math.sin(lat0)*math.sin(p)+math.cos(lat0)*math.cos(p)*math.cos(l-lon0)))
    return k*math.cos(p)*math.sin(l-lon0), -k*(math.cos(lat0)*math.sin(p)-math.sin(lat0)*math.cos(p)*math.cos(l-lon0))
# view window
W=(-25,48,34,71)
pts=[proj(lo,la) for lo in [W[0]+i*(W[1]-W[0])/40 for i in range(41)] for la in (W[2],W[3])]+[proj(lo,la) for la in [W[2]+i*(W[3]-W[2])/40 for i in range(41)] for lo in (W[0],W[1])]
x0=min(p[0] for p in pts); x1=max(p[0] for p in pts); y0=min(p[1] for p in pts); y1=max(p[1] for p in pts)
S=1000/(x1-x0)
def P(lon,lat):
    x,y=proj(lon,lat); return ((x-x0)*S,(y-y0)*S)
VB=[0,0,round((x1-x0)*S,1),round((y1-y0)*S,1)]
print('viewBox',VB)
# Sutherland-Hodgman clip in lon/lat to rect
CL=(-30,54,28,76)
def clip(ring):
    def inside(p,e):
        return (p[0]>=CL[0]) if e==0 else (p[0]<=CL[1]) if e==1 else (p[1]>=CL[2]) if e==2 else (p[1]<=CL[3])
    def inter(a,b,e):
        if e in(0,1):
            X=CL[e]; t=(X-a[0])/(b[0]-a[0]); return (X,a[1]+t*(b[1]-a[1]))
        Y=CL[e]; t=(Y-a[1])/(b[1]-a[1]); return (a[0]+t*(b[0]-a[0]),Y)
    for e in range(4):
        if not ring: break
        new=[]; prev=ring[-1]
        for cur in ring:
            if inside(cur,e):
                if not inside(prev,e): new.append(inter(prev,cur,e))
                new.append(cur)
            elif inside(prev,e): new.append(inter(prev,cur,e))
            prev=cur
        ring=new
    return ring
def dp(pts,tol):
    if len(pts)<3: return pts
    keep=[False]*len(pts); keep[0]=keep[-1]=True; st=[(0,len(pts)-1)]
    while st:
        a,b=st.pop(); ax,ay=pts[a]; bx,by=pts[b]; dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy) or 1e-9
        md=0; mi=-1
        for i in range(a+1,b):
            d=abs(dy*(pts[i][0]-ax)-dx*(pts[i][1]-ay))/L
            if d>md: md,mi=d,i
        if md>tol: keep[mi]=True; st.append((a,mi)); st.append((mi,b))
    return [p for p,k in zip(pts,keep) if k]
def dp_ring(pts,tol):
    if pts and pts[0]==pts[-1]: pts=pts[:-1]
    if len(pts)<4: return pts
    m=max(range(len(pts)),key=lambda i:(pts[i][0]-pts[0][0])**2+(pts[i][1]-pts[0][1])**2)
    a=dp(pts[:m+1],tol); b=dp(pts[m:]+[pts[0]],tol)
    return a[:-1]+b[:-1]
def area(r): return abs(sum(r[i][0]*r[(i+1)%len(r)][1]-r[(i+1)%len(r)][0]*r[i][1] for i in range(len(r))))/2
def centroid(r):
    a=0;cx=0;cy=0
    for i in range(len(r)):
        x1,y1=r[i]; x2,y2=r[(i+1)%len(r)]; c=x1*y2-x2*y1; a+=c; cx+=(x1+x2)*c; cy+=(y1+y2)*c
    if abs(a)<1e-9: return r[0]
    return (cx/(3*a),cy/(3*a))
shapes={}; cent={}; bg=[]; unmatched=[]
for f in gj['features']:
    pr=f['properties']; iso=pr.get('ISO_A2_EH') or pr.get('ISO_A2')
    if iso in (None,'-99','-1'): iso=A3.get(pr.get('ADM0_A3'),'--')
    g=f['geometry']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    # centroid from largest unclipped polygon
    big=max(polys,key=lambda p:area(p[0])); cx,cy=centroid(big[0]); cent[iso]=[round(v,1) for v in P(cx,cy)] if iso!='--' else None
    d=[]
    for poly in polys:
        ring=clip([tuple(p) for p in poly[0]])
        if len(ring)<3: continue
        pp=[P(lo,la) for lo,la in ring]
        mina=0.12 if iso in DATA else 0.9
        if area(pp)<mina: continue
        pp=dp_ring(pp,0.30 if iso in DATA else 0.5)
        if len(pp)<3: continue
        d.append('M'+'L'.join('%.1f %.1f'%p for p in pp)+'Z')
    if not d: continue
    ds=''.join(d)
    if iso=='--': bg.append(ds); continue
    shapes[iso]={'d':ds}
miss=[c for c in DATA if c not in shapes]; print('data countries without shape:',miss)
for k in list(cent):
    if cent[k] is None: del cent[k]
for k,v in shapes.items(): v['c']=cent.get(k)
res={'vb':VB,'shapes':shapes,'bg':bg,'cent':cent}
json.dump(res,open(out,'w'),separators=(',',':'))
import os; print('KB',os.path.getsize(out)/1024,'shapes',len(shapes),'cent',len(cent))
print({k:cent.get(k) for k in ['PL','DE','RU','US','SA','NO','LT','CZ','SK','SE']})
