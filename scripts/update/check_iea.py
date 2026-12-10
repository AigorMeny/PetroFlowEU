#!/usr/bin/env python3
"""Sprawdza, czy na stronie IEA Monthly Oil Statistics pojawiło się nowe wydanie danych.
Zapisuje status.json (czyta go dzwoneczek w raporcie). Punkt odniesienia: data/iea-baseline.txt.
Aby zatwierdzić wgrane nowe dane:  python3 scripts/update/check_iea.py --accept"""
import re, sys, json, hashlib, datetime, pathlib, urllib.request

URL = 'https://www.iea.org/data-and-statistics/data-product/monthly-oil-statistics'
BASE = pathlib.Path('data/iea-baseline.txt')

def main():
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%d.%m.%Y %H:%M UTC')
    try:
        req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0 PetroFlowEU-bot'})
        page = urllib.request.urlopen(req, timeout=40).read().decode('utf-8', 'ignore')
    except Exception as e:
        old = json.load(open('status.json')) if pathlib.Path('status.json').exists() else {}
        old.update({'checked': now, 'note': 'Nie udało się połączyć ze stroną IEA (%s).' % type(e).__name__})
        json.dump(old, open('status.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); return
    page = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', page, flags=re.S | re.I)
    text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', page))
    # fragmenty z datami wydania / aktualizacji / najnowszym okresem danych
    pats = re.findall(r'(?:last updated|updated|release[d]?|latest data|data (?:up )?to|covers?)[^.]{0,80}?(?:20\d\d)[^.]{0,30}', text, flags=re.I)
    pats = sorted(set(p.strip() for p in pats))[:12]
    stamp = hashlib.sha256('|'.join(pats).encode()).hexdigest()[:16] if pats else ''
    if '--accept' in sys.argv and stamp:
        BASE.write_text(stamp); print('Zatwierdzono punkt odniesienia', stamp)
    base = BASE.read_text().strip() if BASE.exists() else ''
    if stamp and not base:
        BASE.write_text(stamp); base = stamp
    st = {'checked': now, 'url': URL, 'stamp': stamp, 'newData': bool(stamp and base and stamp != base),
          'note': '' if pats else 'Nie znaleziono na stronie daty wydania danych - sprawdzenie niewiarygodne.'}
    json.dump(st, open('status.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(st)

if __name__ == '__main__':
    main()
