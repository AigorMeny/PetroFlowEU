#!/usr/bin/env python3
"""Sprawdza, czy na stronie IEA Monthly Oil Statistics pojawiło się nowe wydanie danych.
Zapisuje status.json (czyta go dzwoneczek w raporcie). Punkt odniesienia: data/iea-baseline.txt.
Aby zatwierdzić wgrane nowe dane:  python3 scripts/update/check_iea.py --accept
Punkt odniesienia to data wydania, z którego pochodzą wgrane dane (np. edition:2026-11-13). Wydanie bierzemy z harmonogramu
na stronie IEA (wiersze 'dd/mm/rrrr ... Latest/Past/Scheduled ... Miesiąc rrrr'); najnowsze wydanie z datą <= dziś."""
import re, sys, json, hashlib, datetime, pathlib, urllib.request

URL = 'https://www.iea.org/data-and-statistics/data-product/monthly-oil-statistics'
BASE = pathlib.Path('data/iea-baseline.txt')

def latest_release(text, today):
    best = None
    for d, mon in re.findall(r'(\d{2}/\d{2}/20\d\d)\s*(?:Latest|Past|Scheduled)?\s*([A-Za-z]+ 20\d\d)', text):
        dt = datetime.datetime.strptime(d, '%d/%m/%Y').date()
        if dt <= today and (best is None or dt > best[0]):
            best = (dt, mon)
    return best

def main():
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%d.%m.%Y %H:%M UTC')
    try:
        req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36', 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9'})
        page = urllib.request.urlopen(req, timeout=40).read().decode('utf-8', 'ignore')
    except Exception as e:
        old = json.load(open('status.json')) if pathlib.Path('status.json').exists() else {}
        old.update({'checked': now, 'note': 'Nie udało się połączyć ze stroną IEA (%s %s) — poprzedni status zachowany.' % (type(e).__name__, getattr(e, 'code', ''))})
        json.dump(old, open('status.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); return
    page = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', page, flags=re.S | re.I)
    text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', page))
    # fragmenty z datami wydania / aktualizacji / najnowszym okresem danych
    pats = re.findall(r'(?:last updated|updated|release[d]?|latest data|data (?:up )?to|covers?)[^.]{0,80}?(?:20\d\d)[^.]{0,30}', text, flags=re.I)
    pats = sorted(set(p.strip() for p in pats))[:12]
    stamp = hashlib.sha256('|'.join(pats).encode()).hexdigest()[:16] if pats else ''
    if '--accept' in sys.argv and stamp:
        BASE.write_text(stamp); print('Zatwierdzono punkt odniesienia', stamp)
    rel = latest_release(text, datetime.datetime.now(datetime.timezone.utc).date())
    base = BASE.read_text().strip() if BASE.exists() else ''
    if rel and base.startswith('edition:'):
        loaded = datetime.date.fromisoformat(base.split(':', 1)[1])
        st = {'checked': now, 'url': URL, 'stamp': 'edition:' + rel[0].isoformat(), 'newData': rel[0] > loaded,
              'edition': rel[1], 'released': rel[0].isoformat(), 'url2': 'https://www.iea.org/data-and-statistics/data-product/monthly-oil-data-service-mods-full-service', 'note': 'Najnowsze wydanie IEA: %s (z %s). Wgrane dane pochodzą z wydania z %s.' % (rel[1], rel[0].strftime('%d.%m.%Y'), loaded.strftime('%d.%m.%Y'))}
        if '--accept' in sys.argv:
            BASE.write_text(st['stamp']); st['newData'] = False
        json.dump(st, open('status.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(st); return
    if stamp and not base:
        BASE.write_text(stamp); base = stamp
    st = {'checked': now, 'url': URL, 'stamp': stamp, 'newData': bool(stamp and base and stamp != base),
          'note': '' if pats else 'Nie znaleziono na stronie daty wydania danych - sprawdzenie niewiarygodne.'}
    json.dump(st, open('status.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(st)

if __name__ == '__main__':
    main()
