#!/usr/bin/env python3
"""Dane MIESIĘCZNE z surowych plików IEA MODS -> data/monthly.json (kraje OECD, 2005-2026; 2026 niepełny).

Użycie: python3 build_monthly.py <katalog_z_MOSPRODBAL.csv> <katalog_z_MOSIMPORTS+MOSEXPORTS> data/petroflow-data.json data/monthly.json
Format: b[k][iso][pole] = 84 wartości (miesiąc = (rok-2005)*12 + m-1), pola: ref,imp,exp,tr,sc,gd,bk,sd,cs (kt)
        ip/ep[k][iso][miesiąc] = [[partner, kt] x max 5]
"""
import sys, json, csv, collections
Y0, Y1 = 2005, 2026
YEARS = list(range(Y0, Y1 + 1)); N = 12 * len(YEARS)
ISO = {'AUSTRIA':'AT','BELGIUM':'BE','CZECH':'CZ','DENMARK':'DK','ESTONIA':'EE','FINLAND':'FI','FRANCE':'FR','GERMANY':'DE','GREECE':'GR','HUNGARY':'HU','ICELAND':'IS','IRELAND':'IE','ITALY':'IT','LATVIA':'LV','LITHUANIA':'LT','LUXEMBOURG':'LU','NETHERLANDS':'NL','NORWAY':'NO','POLAND':'PL','PORTUGAL':'PT','SLOVAKIA':'SK','SLOVENIA':'SI','SPAIN':'ES','SWEDEN':'SE','SWITZERLAND':'CH','TURKIYE':'TR','UK':'GB'}
FL = {'REFINOUT':'ref','IMPORTS':'imp','EXPORTS':'exp','TRANSFERS_PPRECPTS':'tr','STCHANAT':'sc','GRDEL_INLAND_OBS':'gd','BUNKERS_MARINE':'bk','STATDIFF_GRDEL':'sd','CSNATTER':'cs'}
SRC = {'MG':['MOTOR_GASOLINE'],'ON':['GAS_DIESEL_HEAVY_OIL'],'JET':['KEROSENE_JET','KEROSENE_OTHER'],'LPG':['LPG']}
P2K = {p: k for k, ps in SRC.items() for p in ps}
def idx(t):
    y, m = int(t[:4]), int(t[5:7])
    return (y - Y0) * 12 + m - 1 if Y0 <= y <= Y1 else None
pb, ie, pjs, out = sys.argv[1] + '/MOSPRODBAL.csv', sys.argv[2], sys.argv[3], sys.argv[4]
pn = json.load(open(pjs, encoding='utf-8'))['pn']
bal = collections.defaultdict(float); seen = set()
with open(pb, encoding='utf-8-sig', newline='') as f:
    for x in csv.DictReader(f):
        c, p, fl = x['COUNTRY'], x['ENERGY_PRODUCT'], x['ENERGY_BALANCE_FLOW']
        if c not in ISO or p not in P2K or fl not in FL or x['UNIT'] != 'KT' or x['OBS_VALUE'] == '': continue
        i = idx(x['TIME_PERIOD'])
        if i is None: continue
        key = (P2K[p], ISO[c], FL[fl], i); bal[key] += float(x['OBS_VALUE']); seen.add(key)
tr = collections.defaultdict(float)
for fn, kind in ((ie + '/MOSIMPORTS.csv', 'ip'), (ie + '/MOSEXPORTS.csv', 'ep')):
    with open(fn, encoding='utf-8-sig', newline='') as f:
        for x in csv.DictReader(f):
            c, p, q = x['COUNTRY'], x['ENERGY_PRODUCT'], x['PARTNER_COUNTRY']
            if c not in ISO or p not in P2K or q not in pn or x['OBS_VALUE'] == '': continue
            i = idx(x['TIME_PERIOD'])
            if i is not None: tr[(P2K[p], ISO[c], kind, i, q)] += float(x['OBS_VALUE'])
res = {'b': {}, 'ip': {}, 'ep': {}}
for k in SRC:
    res['b'][k] = {}; res['ip'][k] = {}; res['ep'][k] = {}
    for iso in ISO.values():
        b = {}
        for fl in FL.values():
            a = [round(bal[(k, iso, fl, i)], 1) if (k, iso, fl, i) in seen else None for i in range(N)]
            if any(v is not None for v in a): b[fl] = a
        if b.get('gd') or b.get('imp'): res['b'][k][iso] = {fl: b.get(fl, [None] * N) for fl in FL.values()}
        for kind in ('ip', 'ep'):
            per = collections.defaultdict(list)
            for (kk, ii, kd, i, q), v in tr.items():
                if kk == k and ii == iso and kd == kind and v > 0: per[i].append([q, round(v, 1)])
            if per: res[kind][k][iso] = [sorted(per.get(i, []), key=lambda t: -t[1])[:5] for i in range(N)]
    print(k, len(res['b'][k]), 'krajów')
# ostatni miesiąc z danymi bilansu (konsumpcja krajowa) - do obsługi niepełnego roku
lastI = max((i for k in res['b'] for iso in res['b'][k] for i, v in enumerate(res['b'][k][iso]['gd']) if v is not None), default=N - 1)
res['meta'] = {'y0': Y0, 'y1': Y1, 'ly': Y0 + lastI // 12, 'lm': lastI % 12 + 1}
print('ostatni miesiąc danych:', res['meta'])
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
import os; print('KB', os.path.getsize(out) // 1024)
