"""Buduje samodzielny index.html z app/Main.dc.html (do GitHub Pages).
Użycie (z katalogu głównego repozytorium):  python scripts/web/build_standalone.py"""
import re, pathlib, os, base64, sys, datetime
BUILD = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).strftime('%d.%m %H:%M')
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
PASS = os.environ.get('PFE_PASSWORD')
assert PASS, 'ustaw zmienną PFE_PASSWORD (hasło do raportu)'
ITER = 200000
def enc(src, dst):
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(hashes.SHA256(), 32, salt, ITER).derive(PASS.encode())
    ct = AESGCM(key).encrypt(iv, (root / src).read_bytes(), None)
    (root / dst).write_text(base64.b64encode(salt + iv + ct).decode())

root = pathlib.Path(__file__).resolve().parents[2]
src = (root / 'app' / 'Main.dc.html').read_text(encoding='utf-8')
title = re.search(r'<title>(.*?)</title>', src, re.S).group(1)
helmet = re.search(r'<helmet>(.*?)</helmet>', src, re.S).group(1)
tpl = src[src.index('</helmet>') + len('</helmet>'):src.index('</x-dc>')]
script = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', src, re.S).group(1)
enc('data/petroflow-data.json','data/petroflow-data.enc'); enc('assets/europe-geo.json','assets/europe-geo.enc'); enc('data/crude.json','data/crude.enc')
MAP = {
    '/_blob/ed5725cc25c96abaf174776a8869c27a': 'data/petroflow-data.enc',
    '/_blob/40a2a410ff60e2354be81a7b2eeb5ac9': 'assets/europe-geo.enc',
    '/_blob/0c5d868e1dfc4cc9c4ee5ab0b7a04fd7': 'assets/refinery-banner.webp',
}
for k, v in MAP.items():
    tpl = tpl.replace(k, v); script = script.replace(k, v)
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
GATE = r'''
(function(){
  var ITER=%d, app=document.getElementById('app');
  var box=document.createElement('div');
  box.style.cssText='position:fixed;inset:0;display:flex;align-items:center;justify-content:center;background:#070d1c;z-index:99;font-family:Manrope,system-ui,sans-serif';
  box.innerHTML='<form style="background:#0e1830;border:1px solid #1c2b4d;border-radius:18px;padding:28px;width:min(340px,86vw);display:flex;flex-direction:column;gap:14px;color:#e6eeff"><div style="font-size:22px;font-weight:800">PetroFlowEU</div><div style="font-size:13px;color:#a9b9d6">Raport chroniony hasłem. Podaj hasło, aby wejść.</div><input id="pw" type="password" autocomplete="current-password" placeholder="Hasło" style="height:46px;padding:0 14px;border-radius:12px;border:1px solid #1c3166;background:#0b1530;color:#e6eeff;font-size:16px"><button style="height:46px;border:0;border-radius:12px;background:#2f7bff;color:#fff;font-size:15px;font-weight:700;cursor:pointer">Wejdź</button><div id="pwe" style="font-size:13px;color:#ff8a8a;min-height:16px"></div></form>';
  document.body.appendChild(box);
  function b64(t){var s=atob(t.trim()),a=new Uint8Array(s.length);for(var i=0;i<s.length;i++)a[i]=s.charCodeAt(i);return a;}
  async function dec(url,pw){
    var r=await fetch(url); if(!r.ok) throw new Error('http');
    var d=b64(await r.text()), salt=d.slice(0,16), iv=d.slice(16,28), ct=d.slice(28);
    var km=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
    var key=await crypto.subtle.deriveKey({name:'PBKDF2',salt:salt,iterations:ITER,hash:'SHA-256'},km,{name:'AES-GCM',length:256},false,['decrypt']);
    return new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:iv},key,ct));
  }
  var form=box.querySelector('form'), err=box.querySelector('#pwe');
  form.addEventListener('submit',async function(e){
    e.preventDefault(); err.textContent='';
    var pw=box.querySelector('#pw').value, files=['data/petroflow-data.enc','assets/europe-geo.enc','data/crude.enc'], out={};
    try{ for(var f of files) out[f]=await dec(f,pw); }catch(x){ err.textContent='Nieprawidłowe hasło.'; return; }
    var of=window.fetch.bind(window);
    window.fetch=function(u,o){ for(var f in out){ if(String(u).indexOf(f)>=0) return Promise.resolve(new Response(out[f],{status:200,headers:{'Content-Type':'application/json'}})); } return of(u,o); };
    box.remove(); dcStart(document.getElementById('tpl').textContent, app, Component);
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
<meta property="og:title" content="PetroFlow - rynek produktów naftowych">
<meta property="og:image" content="assets/icon-512.png">
<meta name="description" content="PetroFlowEU: rynek produktów naftowych w Europie (IEA MODS) - konsumpcja, bilans, przepływy handlowe.">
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
(root / 'index.html').write_text(html, encoding='utf-8')
print('OK index.html', len(html), 'bajtów')
