"""Wyciąga skrypt z app/Main.dc.html do lib_comp.js (uruchamialny w Node), żeby testować logikę bez przeglądarki.
Użycie: python tests/make_lib.py   (z katalogu głównego repozytorium)"""
import re
s = open('app/Main.dc.html', encoding='utf-8').read()
js = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', s, re.S).group(1)
open('tests/lib_comp.js', 'w').write(
    "class DCLogic{constructor(){this.state={}} setState(o){Object.assign(this.state,o)}}\n" + js + "\nmodule.exports=Component;")
print('OK: tests/lib_comp.js')
