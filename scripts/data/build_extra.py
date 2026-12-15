#!/usr/bin/env python3
"""Dodaje produkty do data/petroflow-data.json z surowych plików IEA MODS.

Użycie: python3 build_extra.py <katalog_z_MOSPRODBAL.csv> <katalog_z_MOSIMPORTS+MOSEXPORTS> data/petroflow-data.json [--check]
--check: tylko porównuje odtworzone wartości istniejących produktów z plikiem (nic nie zapisuje).
"""
import sys, json, csv, calendar, collections
YEARS = list(range(2019, 2026))
ISO = {'AUSTRIA':'AT','BELGIUM':'BE','CZECH':'CZ','DENMARK':'DK','ESTONIA':'EE','FINLAND':'FI','FRANCE':'FR','GERMANY':'DE','GREECE':'GR','HUNGARY':'HU','ICELAND':'IS','IRELAND':'IE','ITALY':'IT','LATVIA':'LV','LITHUANIA':'LT','LUXEMBOURG':'LU','NETHERLANDS':'NL','NORWAY':'NO','POLAND':'PL','PORTUGAL':'PT','SLOVAKIA':'SK','SLOVENIA':'SI','SPAIN':'ES','SWEDEN':'SE','SWITZERLAND':'CH','TURKIYE':'TR','UK':'GB'}
FL = {'REFINOUT':'ref','IMPORTS':'imp','EXPORTS':'exp','TRANSFERS_PPRECPTS':'tr','STCHANAT':'sc','GRDEL_INLAND_OBS':'gd','BUNKERS_MARINE':'bk','STATDIFF_GRDEL':'sd'}
# produkty IEA składające się na jedną pozycję dashboardu
SRC = {'MG':['MOTOR_GASOLINE'],'ON':['GAS_DIESEL_HEAVY_OIL'],'JET':['KEROSENE_JET','KEROSENE_OTHER'],'LPG':['LPG'],
       'AVGAS':['AVIATION_GASOLINE'],'ETH':['ETHANE'],'NGL':['NGL']}
ALLOW_NEW = False
AGG = {'TOTAL','OECD36','OECDAM','OECDAO','OECDEUR','OECDTOT','OECDPAC','NONOECD','WORLD','OECD','EU','NONSPEC_OECD'}
NEW = {'AVGAS':('Benzyna lotnicza',8.9),'ETH':('Etan',17.5),'NGL':('NGL',11.4)}

def load(prodbal, imp, exp, keys):
    P2K = {p:k for k in keys for p in SRC[k]}
    bal = collections.defaultdict(float); seen = set(); dem = collections.defaultdict(float); demm = collections.defaultdict(set)
    cs = {}
    with open(prodbal, encoding='utf-8-sig', newline='') as f:
        for x in csv.DictReader(f):
            c, p = x['COUNTRY'], x['ENERGY_PRODUCT']
            if c not in ISO or p not in P2K or x['OBS_VALUE'] == '': continue
            t = x['TIME_PERIOD']; y = int(t[:4])
            if not 2019 <= y <= 2025: continue
            k = P2K[p]; iso = ISO[c]; fl = x['ENERGY_BALANCE_FLOW']; v = float(x['OBS_VALUE'])
            if fl == 'OMRDEM' and x['UNIT'] == 'KB':
                dem[(k, iso, y)] += v; demm[(k, iso, y)].add(t)
            elif x['UNIT'] == 'KT' and fl in FL:
                bal[(k, iso, y, FL[fl])] += v; seen.add((k, iso, y, FL[fl]))
            elif x['UNIT'] == 'KT' and fl == 'CSNATTER' and t == f'{y}-12':
                cs[(k, iso, y)] = cs.get((k, iso, y), 0) + v
    tr = collections.defaultdict(float)
    for fn, kind in ((imp, 'i'), (exp, 'e')):
        with open(fn, encoding='utf-8-sig', newline='') as f:
            for x in csv.DictReader(f):
                c, p = x['COUNTRY'], x['ENERGY_PRODUCT']
                if c not in ISO or p not in P2K or x['OBS_VALUE'] == '': continue
                y = int(x['TIME_PERIOD'][:4])
                if 2019 <= y <= 2025: tr[(P2K[p], ISO[c], y, kind, x['PARTNER_COUNTRY'])] += float(x['OBS_VALUE'])
    return bal, seen, dem, demm, cs, tr

def build(k, bal, seen, dem, demm, cs, tr, pn_known):
    out = {'bal':{}, 'dem':{}, 'imp':{}, 'exp':{}, 'ip':{}, 'ep':{}}; newp = set()
    for iso in ISO.values():
        b = {}
        for fl in ('ref','tr','sc','bk','sd','gd','imp','exp'):
            b[fl] = [round(bal[(k, iso, y, fl)], 1) if (k, iso, y, fl) in seen else None for y in YEARS]
        b['cs'] = [round(cs[(k, iso, y)], 1) if (k, iso, y) in cs else None for y in YEARS]
        if any(v is not None for a in b.values() for v in a): out['bal'][iso] = b
        arr = []
        for y in YEARS:
            key = (k, iso, y)
            arr.append(round(dem[key] / (366 if calendar.isleap(y) else 365), 2) if key in dem and len(demm[key]) == 12 else None)
        if any(v is not None for v in arr): out['dem'][iso] = arr
        for kind, nm, sn in (('i','ip','imp'), ('e','ep','exp')):
            rows = []; any_ = False
            for y in YEARS:
                pr = sorted(((p, v) for (kk, ii, yy, kd, p), v in tr.items() if kk == k and ii == iso and yy == y and kd == kind), key=lambda t: -t[1])
                pr = [[p, round(v, 1)] for p, v in pr if v > 0 and (p in pn_known or (ALLOW_NEW and p not in AGG and not p.startswith(('OTH_','OECD','TOTAL','NON'))))]
                for p, _ in pr: newp.add(p)
                any_ |= bool(pr); rows.append(pr[:5])
            if any_: out[nm][iso] = rows
            if iso in out['bal'] and any(v is not None for v in out['bal'][iso][sn]): out[sn][iso] = out['bal'][iso][sn]
    return out, newp

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    check = '--check' in sys.argv
    pb, ie, js = args[0] + '/MOSPRODBAL.csv', args[1], args[2]
    D = json.load(open(js, encoding='utf-8'))
    keys = ['MG','ON','JET','LPG'] if check else list(NEW)
    bal, seen, dem, demm, cs, tr = load(pb, ie + '/MOSIMPORTS.csv', ie + '/MOSEXPORTS.csv', keys)
    if check:
        bad = 0; tot = 0
        for k in keys:
            o, _ = build(k, bal, seen, dem, demm, cs, tr, D['pn'])
            for iso, b in o['bal'].items():
                for fl, a in b.items():
                    for i, v in enumerate(a):
                        e = D['bal'][k][iso][fl][i]; tot += 1
                        if v is None and e in (None, 0, 0.0): continue
                        if v is None or e is None or abs(v - e) > 0.11: bad += 1; print('bal', k, iso, fl, YEARS[i], v, e) if bad < 15 else 0
            for iso, a in o['dem'].items():
                for i, v in enumerate(a):
                    e = D['dem'][k].get(iso, [None]*7)[i]; tot += 1
                    if v is None or e is None or abs(v - e) > 0.02: bad += 1; print('dem', k, iso, YEARS[i], v, e) if bad < 15 else 0
            for nm in ('ip', 'ep'):
                for iso, rows in o[nm].items():
                    for i, r in enumerate(rows):
                        e = D[nm][k].get(iso, [[]]*7)[i]; tot += 1
                        if [list(x) for x in r][:4] != [list(x) for x in e][:4] and [x[1] for x in r] != [x[1] for x in e]: bad += 1; print(nm, k, iso, YEARS[i], r, e) if bad < 15 else 0
        print('sprawdzono', tot, 'wartości, rozbieżności:', bad)
    else:
        ALLOW_NEW = True
        allp = set()
        for k, (name, bbl) in NEW.items():
            o, newp = build(k, bal, seen, dem, demm, cs, tr, D['pn']); allp |= newp
            for sec in ('bal','dem','imp','exp','ip','ep'): D[sec][k] = o[sec]
            if not any(p['k'] == k for p in D['prods']): D['prods'].append({'k':k,'n':name,'bbl':bbl})
            print(k, {s: len(o[s]) for s in o})
        print('partnerzy spoza pn:', sorted(p for p in allp if p not in D['pn']))
        json.dump(D, open(js, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
