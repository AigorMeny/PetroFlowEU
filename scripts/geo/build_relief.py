#!/usr/bin/env python3
"""Stylizowany relief (cieniowanie wzniesień) dla map - nakładka PNG/WebP w układzie współrzędnych geo.json.
Pasma górskie zadane ręcznie jako linie lon/lat (nie jest to model wysokościowy DEM). Maskowane do lądu (kształty państw)."""
import json, math, sys, subprocess, numpy as np, cv2
from PIL import Image
g = json.load(open('assets/europe-geo.json'))
VBW, VBH = g['vb'][2], g['vb'][3]
S = 2.4                       # px na jednostkę mapy
W, H = int(VBW * S), int(VBH * S)
lon0, lat0 = math.radians(15), math.radians(52)
def proj(lon, lat):
    l, p = math.radians(lon), math.radians(lat)
    k = math.sqrt(2 / (1 + math.sin(lat0) * math.sin(p) + math.cos(lat0) * math.cos(p) * math.cos(l - lon0)))
    return k * math.cos(p) * math.sin(l - lon0), -k * (math.cos(lat0) * math.sin(p) - math.sin(lat0) * math.cos(p) * math.cos(l - lon0))
Wn = (-25, 48, 34, 71)
pts = [proj(lo, la) for lo in [Wn[0] + i * (Wn[1] - Wn[0]) / 40 for i in range(41)] for la in (Wn[2], Wn[3])] + [proj(lo, la) for la in [Wn[2] + i * (Wn[3] - Wn[2]) / 40 for i in range(41)] for lo in (Wn[0], Wn[1])]
x0 = min(p[0] for p in pts); x1 = max(p[0] for p in pts); y0 = min(p[1] for p in pts)
K = 1000 / (x1 - x0)
def P(lon, lat):
    x, y = proj(lon, lat); return ((x - x0) * K * S, (y - y0) * K * S)
# 1° szerokości ~ w pikselach
deg = math.dist(P(15, 52), P(15, 53))
R = [  # (siła, szerokość w stopniach, punkty lon/lat)
 (1.00, 1.3, [(6.5,44.2),(7,45.8),(8.5,46.3),(10.5,46.6),(12.5,47),(14.5,47),(16,47.6)]),
 (0.80, 0.7, [(-1.8,43),(0,42.7),(3,42.4)]),
 (0.45, 0.7, [(-8,43),(-5,43),(-2,42.9)]),
 (0.55, 0.7, [(7.8,44.3),(10.5,44),(12.5,42.6),(14,41.8),(16,40),(16,38.3)]),
 (0.60, 0.9, [(17.5,49.2),(19.5,49.4),(22,49.2),(24.5,48.2),(25.5,47),(25.5,46),(24,45.5),(22.5,45.3),(21.5,44.7)]),
 (0.60, 0.9, [(14,45.8),(16.5,44),(18.5,42.8),(20.5,41.5),(21.5,40),(22.5,38.5)]),
 (0.50, 0.6, [(22.5,43.2),(25,42.8),(28,42.8)]),
 (0.45, 0.5, [(23,41.7),(25.5,41.5)]),
 (0.80, 1.0, [(5.5,59.5),(7,61),(9,62.5),(12,64),(14.5,66),(17.5,68),(21,69.3),(25,70)]),
 (0.35, 0.5, [(14.5,50.9),(17,50.4)]),
 (0.35, 0.6, [(2.5,45.5),(3.5,44.5)]),
 (0.30, 0.4, [(7,47.5),(7.5,48.3),(8.2,48.5)]),
 (0.95, 0.9, [(37,44.5),(40,43.3),(44,42.5),(47,41.8)]),
 (0.45, 0.6, [(59,51),(59.5,55),(60.5,60),(61,64)]),
 (0.70, 0.9, [(30,37),(34,37),(37,37.5),(42,38)]),
 (0.45, 0.7, [(31,41),(36,41),(40,40.5),(42,40.7)]),
 (0.45, 0.5, [(-5.5,57.5),(-4,57),(-3.5,56.5)]),
 (0.25, 0.4, [(-2.3,55),(-2,53.5)]),
 (0.40, 0.8, [(-19,64.8),(-17,64.8)]),
 (0.55, 0.5, [(-3.5,37),(-2.5,37.1)]),
 (0.30, 0.6, [(-3,41.5),(0,40.5)]),
 (0.40, 1.2, [(33,38.5),(36,38.8)]),
]
rng = np.random.default_rng(11)
def noise(scale, amp):
    n = rng.random((max(2, int(H / scale)), max(2, int(W / scale)))).astype(np.float32)
    return cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) * amp
Hh = np.zeros((H, W), np.float32)
for st, wd, line in R:
    c = np.zeros((H, W), np.float32)
    pp = np.array([P(*q) for q in line], np.float32).reshape(-1, 1, 2)
    cv2.polylines(c, [pp.astype(np.int32)], False, st, thickness=2, lineType=cv2.LINE_AA)
    c = cv2.GaussianBlur(c, (0, 0), wd * deg * 0.55)
    c /= max(c.max(), 1e-6) / st
    Hh = np.maximum(Hh, c)
rough = noise(14, 1) * 0.55 + noise(6, 1) * 0.30 + noise(2.5, 1) * 0.15
Hh = Hh * (0.55 + 0.9 * rough) + 0.05 * noise(40, 1)
Hh = cv2.GaussianBlur(Hh, (0, 0), 1.1)
gx = cv2.Sobel(Hh, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Hh, cv2.CV_32F, 0, 1, ksize=3)
shade = np.clip((-gx * 0.70 - gy * 0.70) * 9.0, -1, 1)          # światło z NW
hi = np.clip(Hh, 0, 1)
white = np.clip(shade, 0, 1) * 0.55 + hi * 0.10
black = np.clip(-shade, 0, 1) * 0.60
alpha = np.clip(white + black, 0, 0.85)
rgb = np.where((white >= black)[..., None], np.array([225, 238, 255]), np.array([2, 6, 20])).astype(np.uint8)
# maska lądu z kształtów państw
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="%d" height="%d"><rect width="100%%" height="100%%" fill="#000"/>%s</svg>' % (VBW, VBH, W, H, ''.join('<path d="%s" fill="#fff"/>' % s['d'] for s in g['shapes'].values()))
open('/tmp/_land.svg', 'w').write(svg)
open('/tmp/_land.js', 'w').write("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:%d,height:%d}});await p.setContent(require('fs').readFileSync('/tmp/_land.svg','utf8'));await p.screenshot({path:'/tmp/_land.png'});await b.close()})()" % (W, H))
subprocess.check_call(['node', '/tmp/_land.js'])
land = cv2.imread('/tmp/_land.png', 0).astype(np.float32) / 255
land = cv2.GaussianBlur(land, (0, 0), 0.8)
alpha = alpha * land
out = np.dstack([rgb, (alpha * 255).astype(np.uint8)])
Image.fromarray(out, 'RGBA').save('assets/relief.webp', quality=82, method=6)
print(W, H, 'ok')
