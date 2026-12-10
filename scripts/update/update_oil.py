#!/usr/bin/env python3
"""Pobiera dzienne ceny spot ropy Brent i WTI (EIA przez FRED, bez klucza API) do oil.json."""
import json, sys, urllib.request, datetime
SERIES = {'brent': 'DCOILBRENTEU', 'wti': 'DCOILWTICO'}
SINCE = '2015-01-01'

def get(sid):
    url = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=' + sid
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 PetroFlowEU-bot'})
    rows = []
    for line in urllib.request.urlopen(req, timeout=40).read().decode().splitlines()[1:]:
        d, _, v = line.partition(',')
        if d >= SINCE and v.strip() not in ('', '.'):
            rows.append([d, round(float(v), 2)])
    return rows

try:
    out = {k: get(s) for k, s in SERIES.items()}
except Exception as e:
    print('BŁĄD', e, file=sys.stderr); sys.exit(0)
if min(len(v) for v in out.values()) < 100:
    print('Za mało danych - pomijam', file=sys.stderr); sys.exit(0)
out['updated'] = datetime.datetime.now(datetime.timezone.utc).strftime('%d.%m.%Y %H:%M UTC')
json.dump(out, open('oil.json', 'w'), separators=(',', ':'))
print('oil.json', {k: len(v) for k, v in out.items() if k != 'updated'})
