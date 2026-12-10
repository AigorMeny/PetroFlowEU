"""Buduje samodzielny index.html z app/Main.dc.html (do GitHub Pages).
Użycie (z katalogu głównego repozytorium):  python scripts/web/build_standalone.py"""
import re, pathlib
root = pathlib.Path(__file__).resolve().parents[2]
src = (root / 'app' / 'Main.dc.html').read_text(encoding='utf-8')
title = re.search(r'<title>(.*?)</title>', src, re.S).group(1)
helmet = re.search(r'<helmet>(.*?)</helmet>', src, re.S).group(1)
tpl = src[src.index('</helmet>') + len('</helmet>'):src.index('</x-dc>')]
script = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', src, re.S).group(1)
MAP = {
    '/_blob/ed5725cc25c96abaf174776a8869c27a': 'data/petroflow-data.json',
    '/_blob/40a2a410ff60e2354be81a7b2eeb5ac9': 'assets/europe-geo.json',
    '/_blob/0c5d868e1dfc4cc9c4ee5ab0b7a04fd7': 'assets/refinery-banner.svg',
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
runtime = (root / 'scripts' / 'web' / 'runtime.js').read_text(encoding='utf-8')
html = f'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="PetroFlowEU: rynek produktów naftowych w Europie (IEA MODS) - konsumpcja, bilans, przepływy handlowe.">
{helmet}
{MOBILE}
</head>
<body>
<div id="app"></div>
<script id="tpl" type="text/html">{tpl}</script>
<script>{runtime}</script>
<script>{script}</script>
<script>dcStart(document.getElementById('tpl').textContent, document.getElementById('app'), Component);</script>
</body>
</html>
'''
(root / 'index.html').write_text(html, encoding='utf-8')
print('OK index.html', len(html), 'bajtów')
