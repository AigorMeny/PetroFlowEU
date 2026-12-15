"""Buduje samodzielny index.html z app/Main.dc.html (do GitHub Pages).
Użycie (z katalogu głównego repozytorium):  python scripts/web/build_standalone.py"""
import re, pathlib, os, base64, sys, datetime, gzip
BUILD = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).strftime('%d.%m %H:%M')
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
PASS = os.environ.get('PFE_PASSWORD')
assert PASS, 'ustaw zmienną PFE_PASSWORD (hasło do raportu)'
ITER = 1000000
def enc(src, dst):
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(hashes.SHA256(), 32, salt, ITER).derive(PASS.encode())
    ct = AESGCM(key).encrypt(iv, gzip.compress((root / src).read_bytes(), 9, mtime=0), None)
    (root / dst).write_text(base64.b64encode(salt + iv + ct).decode())

root = pathlib.Path(__file__).resolve().parents[2]
src = (root / 'app' / 'Main.dc.html').read_text(encoding='utf-8')
title = re.search(r'<title>(.*?)</title>', src, re.S).group(1)
helmet = re.search(r'<helmet>(.*?)</helmet>', src, re.S).group(1)
tpl = src[src.index('</helmet>') + len('</helmet>'):src.index('</x-dc>')]
script = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', src, re.S).group(1)
enc('data/petroflow-data.json','data/petroflow-data.enc'); enc('assets/europe-geo.json','assets/europe-geo.enc'); enc('data/crude.json','data/crude.enc'); enc('data/monthly.json','data/monthly.enc')
MAP = {
    '/_blob/ed5725cc25c96abaf174776a8869c27a': 'data/petroflow-data.enc',
    '/_blob/40a2a410ff60e2354be81a7b2eeb5ac9': 'assets/europe-geo.enc',
    '/_blob/relief000000000000000000000000000a': 'assets/relief.webp',
    '/_blob/0c5d868e1dfc4cc9c4ee5ab0b7a04fd7': 'assets/refinery-banner.webp',
}
import hashlib, shutil, glob
def ver(path):
    # nazwa z hashem treści: przeglądarka i CDN nie pokażą starej wersji obrazka
    h = hashlib.md5((root / path).read_bytes()).hexdigest()[:8]
    new = re.sub(r'\.webp$', '.' + h + '.webp', path)
    for old in glob.glob(str(root / re.sub(r'\.webp$', '.*.webp', path))):
        if old != str(root / new): os.remove(old)
    shutil.copyfile(root / path, root / new)
    return new
BANNER = ver('assets/refinery-banner.webp')
MAP['/_blob/0c5d868e1dfc4cc9c4ee5ab0b7a04fd7'] = BANNER
MAP['/_blob/relief000000000000000000000000000a'] = ver('assets/relief.webp')
for k, v in MAP.items():
    tpl = tpl.replace(k, v); script = script.replace(k, v)
MAP_BANNER_USED = True
assert '/_blob/' not in tpl + script, 'zostały adresy /_blob/'
MOBILE = '''<style>
@media (max-width:760px){
  html,body{overflow-x:hidden;max-width:100vw}
  #app,#app > *{max-width:100vw;min-width:0 !important}
  main{min-width:0 !important;max-width:100vw}
  aside{flex:1 1 100% !important;padding:12px 12px 8px !important;gap:10px !important;border-right:0 !important;border-bottom:1px solid #16264a;flex-direction:row !important;flex-wrap:wrap;align-items:center}
  aside{min-width:0 !important;width:100% !important;max-width:100vw !important;box-sizing:border-box}
  aside nav{min-width:0;max-width:100%}
  aside > div:first-child{padding:0 !important}
  aside > div:last-child{display:none !important}
  aside nav{flex:1 1 100%;flex-direction:row !important;overflow-x:auto;gap:6px !important;padding-bottom:4px}
  aside nav button{width:auto !important;white-space:nowrap;padding:9px 12px !important;font-size:14px !important}
  main{padding:16px 14px 20px !important}
  h1{font-size:26px !important}
}
</style>'''
MOBILE += '<style>body{background:url(' + BANNER + ') right top/max(100%,1500px) auto no-repeat,linear-gradient(180deg,#0d2250 0,#0b1b42 380px,#09142f 900px,#070f24 1600px) #070f24}</style>'
GATE = r'''
(function(){
  var ITER=%d, app=document.getElementById('app');
  var css=document.createElement('style');
  css.textContent=`
  @keyframes pfspin{to{transform:rotate(360deg)}}
  @keyframes pfshake{10%%,90%%{transform:translateX(-2px)}20%%,80%%{transform:translateX(4px)}30%%,50%%,70%%{transform:translateX(-7px)}40%%,60%%{transform:translateX(7px)}}
  @keyframes pfglow{0%%,100%%{opacity:.55;transform:scale(1)}50%%{opacity:.9;transform:scale(1.08)}}
  @keyframes pfscan{from{left:-4%%}to{left:104%%}}
  @keyframes pfwipe{from{clip-path:inset(0 0 0 0)}to{clip-path:inset(0 0 0 100%%)}}
  @keyframes pfrise{from{opacity:0;transform:translateY(22px) scale(.985)}to{opacity:1;transform:none}}
  @keyframes pfbar{from{width:0}to{width:100%%}}
  @keyframes pfdrift{from{background-position:0 0,0 0}to{background-position:120px 60px,0 0}}
  #pfgate{position:fixed;inset:0;z-index:99;display:flex;align-items:center;justify-content:center;padding-top:min(14vh,150px);box-sizing:border-box;font-family:Inter,system-ui,sans-serif;color:#e6eeff;
    background:radial-gradient(900px 520px at 78%% 8%%,rgba(47,123,255,.28),transparent 60%%),radial-gradient(700px 500px at 12%% 92%%,rgba(124,92,255,.18),transparent 60%%),#060c1c}
  #pfgate:before{content:"";position:absolute;inset:0;background:url(assets/refinery-banner.webp) center top/max(100%%,1100px) auto no-repeat;-webkit-mask-image:linear-gradient(180deg,#000 0,#000 52%%,transparent 92%%);mask-image:linear-gradient(180deg,#000 0,#000 52%%,transparent 92%%);opacity:.95;pointer-events:none}
  #pfgate:after{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(79,140,255,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(79,140,255,.06) 1px,transparent 1px);background-size:44px 44px;mask-image:radial-gradient(circle at 50%% 50%%,#000,transparent 75%%);pointer-events:none}
  #pfcard{position:relative;z-index:2;width:min(380px,88vw);padding:30px 28px 26px;border-radius:22px;background:rgba(11,21,48,.78);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border:1px solid rgba(79,140,255,.28);box-shadow:0 30px 80px rgba(0,0,0,.6),0 0 0 1px rgba(255,255,255,.03) inset,0 0 60px rgba(47,123,255,.12);display:flex;flex-direction:column;gap:16px;transition:border-color .4s,box-shadow .4s}
  #pfcard.bad{animation:pfshake .5s}
  #pfcard.ok{border-color:rgba(45,212,191,.7);box-shadow:0 30px 80px rgba(0,0,0,.6),0 0 70px rgba(45,212,191,.25)}
  .pflogo{position:relative;width:52px;height:52px;flex:0 0 52px}
  .pflogo i{position:absolute;inset:0;border-radius:50%%;background:conic-gradient(from 210deg,#4da3ff,#2dd4bf,#b48cff,#4da3ff)}
  .pflogo b{position:absolute;inset:8px;border-radius:50%%;background:#0a1226}
  .pflogo:before{content:"";position:absolute;inset:-8px;border-radius:50%%;background:radial-gradient(circle,rgba(77,163,255,.5),transparent 68%%);animation:pfglow 3s ease-in-out infinite}
  #pfcard.ok .pflogo i{animation:pfspin .9s linear infinite}
  #pfcard input{height:48px;padding:0 16px;border-radius:13px;border:1px solid #1c3166;background:rgba(7,14,32,.85);color:#e6eeff;font-size:16px;outline:0;transition:border-color .2s,box-shadow .2s}
  #pfcard input:focus{border-color:#2f7bff;box-shadow:0 0 0 3px rgba(47,123,255,.25)}
  #pfcard button{height:48px;border:0;border-radius:13px;background:linear-gradient(90deg,#1f5fe0,#2f7bff);color:#fff;font-size:15px;font-weight:800;cursor:pointer;letter-spacing:.02em;position:relative;overflow:hidden}
  #pfcard button:disabled{opacity:.7;cursor:default}
  #pfbar{height:3px;border-radius:2px;background:rgba(255,255,255,.08);overflow:hidden;opacity:0;transition:opacity .3s}
  #pfcard.ok #pfbar,#pfcard.load #pfbar{opacity:1}
  #pfbar i{display:block;height:100%%;width:0;background:linear-gradient(90deg,#2f7bff,#2dd4bf)}
  #pfcard.ok #pfbar i{animation:pfbar .9s ease-out forwards}
  #pfscan{position:fixed;top:0;bottom:0;width:3px;z-index:101;left:-4%%;background:linear-gradient(180deg,transparent,#6fb1ff 20%%,#2dd4bf 80%%,transparent);box-shadow:0 0 40px 14px rgba(77,163,255,.55),0 0 120px 40px rgba(45,212,191,.25);pointer-events:none}
  .pf-in #app > * > aside{animation:pfrise .6s both}
  .pf-in #app section,.pf-in #app article,.pf-in #app h2,.pf-in #app [role=tab]{animation:pfrise .7s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--pfi,0) * 55ms + 250ms)}
  @media (prefers-reduced-motion:reduce){#pfgate *,.pf-in *{animation:none !important}}`;
  document.head.appendChild(css);
  var box=document.createElement('div'); box.id='pfgate';
  box.innerHTML='<form id="pfcard"><div style="display:flex;align-items:center;gap:16px"><div class="pflogo"><i></i><b></b></div><div style="display:flex;flex-direction:column;line-height:1.15"><span style="font-size:23px;font-weight:800;letter-spacing:.01em;white-space:nowrap">Petro Flow Europa</span><span style="font-size:12.5px;color:#a9b9d6;margin-top:3px">Rynek produktów naftowych · IEA MODS</span></div></div><div id="pfmsg" style="font-size:13.5px;color:#a9b9d6;line-height:1.5">Raport chroniony hasłem. Podaj hasło, aby wejść.</div><input id="pw" type="password" autocomplete="current-password" placeholder="Hasło" aria-label="Hasło"><button id="pfgo">Wejdź</button><div id="pfbar"><i></i></div><div id="pwe" style="font-size:13px;color:#ff8a8a;min-height:16px"></div></form>';
  document.body.appendChild(box);
  function b64(t){var s=atob(t.trim()),a=new Uint8Array(s.length);for(var i=0;i<s.length;i++)a[i]=s.charCodeAt(i);return a;}
  async function dec(url,pw){
    var r=await fetch(url); if(!r.ok) throw new Error('http');
    var d=b64(await r.text()), salt=d.slice(0,16), iv=d.slice(16,28), ct=d.slice(28);
    var km=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
    var key=await crypto.subtle.deriveKey({name:'PBKDF2',salt:salt,iterations:ITER,hash:'SHA-256'},km,{name:'AES-GCM',length:256},false,['decrypt']);
    var buf=await crypto.subtle.decrypt({name:'AES-GCM',iv:iv},key,ct);
    return await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
  }
  var card=box.querySelector('#pfcard'), err=box.querySelector('#pwe'), msg=box.querySelector('#pfmsg'), go=box.querySelector('#pfgo');
  function stagger(){
    var els=app.querySelectorAll('section,article,h2,[role=tab]'), i=0;
    els.forEach(function(e){ e.style.setProperty('--pfi', Math.min(i++,14)); });
  }
  card.addEventListener('submit',async function(e){
    e.preventDefault(); err.textContent=''; card.classList.remove('bad');
    var pw=box.querySelector('#pw').value, files=['data/petroflow-data.enc','assets/europe-geo.enc','data/crude.enc','data/monthly.enc'], out={};
    go.disabled=true; go.textContent='Sprawdzam…'; card.classList.add('load');
    try{ var rs=await Promise.all(files.map(function(f){return dec(f,pw);})); files.forEach(function(f,i){out[f]=rs[i];}); }catch(x){
      card.classList.remove('load'); go.disabled=false; go.textContent='Wejdź';
      err.textContent='Nieprawidłowe hasło.'; void card.offsetWidth; card.classList.add('bad'); return; }
    card.classList.remove('load'); card.classList.add('ok'); msg.textContent='Dostęp przyznany. Ładuję dane IEA…'; go.textContent='Witaj ✓';
    var of=window.fetch.bind(window);
    window.fetch=function(u,o){ for(var f in out){ if(String(u).indexOf(f)>=0) return Promise.resolve(new Response(out[f],{status:200,headers:{'Content-Type':'application/json'}})); } return of(u,o); };
    dcStart(document.getElementById('tpl').textContent, app, Component);
    document.body.classList.add('pf-in'); stagger();
    setTimeout(function(){
      var sc=document.createElement('div'); sc.id='pfscan'; sc.style.animation='pfscan .95s cubic-bezier(.65,0,.35,1) forwards'; document.body.appendChild(sc);
      box.style.animation='pfwipe .95s cubic-bezier(.65,0,.35,1) forwards';
      setTimeout(function(){ box.remove(); sc.remove(); },1000);
      setTimeout(function(){ document.body.classList.remove('pf-in'); },2600);
    },850);
  });
  box.querySelector('#pw').focus();
})();
''' % ITER
runtime = (root / 'scripts' / 'web' / 'runtime.js').read_text(encoding='utf-8')
html = f'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="assets/favicon-32.png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<meta name="theme-color" content="#0b1530">
<meta property="og:title" content="Petro Flow Europa">
<meta property="og:image" content="assets/icon-512.png">
<meta name="description" content="Petro Flow Europa: rynek produktów naftowych w Europie (IEA MODS) - konsumpcja, bilans, przepływy handlowe.">
{helmet}
{MOBILE}
</head>
<body>
<div id="app"></div>
<div style="position:fixed;left:8px;bottom:4px;z-index:5;font:11px system-ui,sans-serif;color:#5d6f93;pointer-events:none">wersja {BUILD}</div>
<script id="tpl" type="text/html">{tpl}</script>
<script>{runtime}</script>
<script>{script}</script>
<script>{GATE}</script>
</body>
</html>
'''
html = html.replace('assets/refinery-banner.webp', BANNER)
for _ic in ('favicon.svg', 'favicon-32.png', 'apple-touch-icon.png', 'icon-512.png'):
    _h = hashlib.md5((root / 'assets' / _ic).read_bytes()).hexdigest()[:8]
    html = html.replace('assets/' + _ic, 'assets/' + _ic + '?v=' + _h)
(root / 'index.html').write_text(html, encoding='utf-8')
print('OK index.html', len(html), 'bajtów')
