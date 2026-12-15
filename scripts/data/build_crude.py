#!/usr/bin/env python3
"""Dane o ropie naftowej z IEA MODS -> data/crude.json
Użycie: python3 build_crude.py MOSIMPORTS.csv MOSEXPORTS.csv MOSSTOCKS.csv data/crude.json
Zawartość: miesięczny import/eksport ropy (kt), zapasy ropy (kb, łącznie), kierunki importu/eksportu (kt) - 27 krajów OECD, lata 2005-2026 (2026 niepełny)."""
import sys, json, pandas as pd
imp_f, exp_f, st_f, out_f = sys.argv[1:5]
YEARS = list(range(2005, 2027))
ISO = {'AUSTRIA':'AT','BELGIUM':'BE','CZECH':'CZ','DENMARK':'DK','ESTONIA':'EE','FINLAND':'FI','FRANCE':'FR','GERMANY':'DE','GREECE':'GR','HUNGARY':'HU','ICELAND':'IS','IRELAND':'IE','ITALY':'IT','LATVIA':'LV','LITHUANIA':'LT','LUXEMBOURG':'LU','NETHERLANDS':'NL','NORWAY':'NO','POLAND':'PL','PORTUGAL':'PT','SLOVAKIA':'SK','SLOVENIA':'SI','SPAIN':'ES','SWEDEN':'SE','SWITZERLAND':'CH','TURKIYE':'TR','UK':'GB'}
AGG = {'TOTAL','OPEC','OECD36','F_USSR_X_OECD'}
PL = {'SAUDIARABIA':'Arabia Saudyjska','NORWAY':'Norwegia','GUYANA':'Gujana','UK':'Wielka Brytania','NIGERIA':'Nigeria','USA':'USA','ALGERIA':'Algieria','KAZAKHSTAN':'Kazachstan','IRAQ':'Irak','LIBYA':'Libia','AZERBAIJAN':'Azerbejdżan','RUSSIA':'Rosja','BRAZIL':'Brazylia','CANADA':'Kanada','MEXICO':'Meksyk','ANGOLA':'Angola','EGYPT':'Egipt','KUWAIT':'Kuwejt','UAE':'ZEA','IRAN':'Iran','GHANA':'Ghana','CAMEROON':'Kamerun','GABON':'Gabon','EQGUINEA':'Gwinea Równikowa','CONGO_REPUB':'Kongo','CONGO_DRC':'DR Konga','COLOMBIA':'Kolumbia','ECUADOR':'Ekwador','VENEZUELA':'Wenezuela','ARGENTINA':'Argentyna','PERU':'Peru','TRINIDAD':'Trynidad i Tobago','OMAN':'Oman','QATAR':'Katar','BAHRAIN':'Bahrajn','YEMEN':'Jemen','SYRIA':'Syria','TUNISIA':'Tunezja','GEORGIA':'Gruzja','BELARUS':'Białoruś','UKRAINE':'Ukraina','ROMANIA':'Rumunia','CROATIA':'Chorwacja','GERMANY':'Niemcy','POLAND':'Polska','FRANCE':'Francja','ITALY':'Włochy','SPAIN':'Hiszpania','PORTUGAL':'Portugalia','NETHERLANDS':'Holandia','BELGIUM':'Belgia','DENMARK':'Dania','SWEDEN':'Szwecja','FINLAND':'Finlandia','CZECH':'Czechy','SLOVAKIA':'Słowacja','HUNGARY':'Węgry','AUSTRIA':'Austria','GREECE':'Grecja','IRELAND':'Irlandia','LITHUANIA':'Litwa','LATVIA':'Łotwa','ESTONIA':'Estonia','ICELAND':'Islandia','SWITZERLAND':'Szwajcaria','TURKIYE':'Turcja','JAPAN':'Japonia','KOREA':'Korea Płd.','CHINA':'Chiny','INDIA':'Indie','SINGAPORE':'Singapur','AUSTRALIA':'Australia','NEWZEALAND':'Nowa Zelandia','MALAYSIA':'Malezja','INDONESIA':'Indonezja','BRUNEI':'Brunei','VIETNAM':'Wietnam','PAPUANG':'Papua-Nowa Gwinea','ISRAEL':'Izrael','CURACAO':'Curaçao','BAHAMAS':'Bahamy','HONGKONG':'Hongkong','NEUTRALZONE':'Strefa neutralna','OTHER_F_USSR':'Inne b. ZSRR','OTH_NON_OECDAFR':'Inne – Afryka','OTH_NON_OECDAM':'Inne – Ameryka','OTH_NON_OECDAO':'Inne – Azja i Oceania','OTH_NON_OECDEUR':'Inne – Europa','OTH_NON_OECDME':'Inne – Bliski Wschód','NONSPEC':'Nieokreślone'}
ISO2 = {'SAUDIARABIA':'SA','NORWAY':'NO','GUYANA':'GY','UK':'GB','NIGERIA':'NG','USA':'US','ALGERIA':'DZ','KAZAKHSTAN':'KZ','IRAQ':'IQ','LIBYA':'LY','AZERBAIJAN':'AZ','RUSSIA':'RU','BRAZIL':'BR','CANADA':'CA','MEXICO':'MX','ANGOLA':'AO','EGYPT':'EG','KUWAIT':'KW','UAE':'AE','IRAN':'IR','CAMEROON':'CM','GABON':'GA','EQGUINEA':'GQ','CONGO_REPUB':'CG','CONGO_DRC':'CD','COLOMBIA':'CO','ECUADOR':'EC','VENEZUELA':'VE','ARGENTINA':'AR','PERU':'PE','TRINIDAD':'TT','OMAN':'OM','QATAR':'QA','BAHRAIN':'BH','YEMEN':'YE','SYRIA':'SY','TUNISIA':'TN','GEORGIA':'GE','BELARUS':'BY','UKRAINE':'UA','ROMANIA':'RO','CROATIA':'HR','CHINA':'CN','INDIA':'IN','JAPAN':'JP','KOREA':'KR','SINGAPORE':'SG','AUSTRALIA':'AU','NEWZEALAND':'NZ','MALAYSIA':'MY','INDONESIA':'ID','BRUNEI':'BN','VIETNAM':'VN','PAPUANG':'PG','ISRAEL':'IL','CURACAO':'CW','BAHAMAS':'BS','HONGKONG':'HK','TURKIYE':'TR','NEUTRALZONE':'KW'}
ISO2.update(ISO)
def trade(path, col):
    d = pd.read_csv(path, usecols=['COUNTRY','ENERGY_PRODUCT','PARTNER_COUNTRY','TIME_PERIOD','OBS_VALUE'])
    d = d[(d.ENERGY_PRODUCT == 'CRUDE_OIL') & d.COUNTRY.isin(ISO)].copy()
    d['y'] = d.TIME_PERIOD.astype(str).str[:4].astype(int); d['m'] = d.TIME_PERIOD.astype(str).str[5:7].astype(int)
    return d[d.y.isin(YEARS)]
imp, exp = trade(imp_f, 'o'), trade(exp_f, 'd')
st = pd.read_csv(st_f, usecols=['COUNTRY','ENERGY_PRODUCT','STOCKS_CATEGORY','TIME_PERIOD','OBS_VALUE'])
st = st[(st.ENERGY_PRODUCT == 'CRUDE_OIL') & (st.STOCKS_CATEGORY == 'TOTAL') & st.COUNTRY.isin(ISO)].copy()
st['y'] = st.TIME_PERIOD.astype(str).str[:4].astype(int); st['m'] = st.TIME_PERIOD.astype(str).str[5:7].astype(int); st = st[st.y.isin(YEARS)]
def monthly(df, y):
    a = [None] * 12
    for m, v in zip(df[df.y == y].m, df[df.y == y].OBS_VALUE): a[m - 1] = round(float(v), 1)
    return a
out = {'years': YEARS, 'pl': PL, 'iso': ISO2, 'c': {}}
for cn, iso in ISO.items():
    rec = {'imp': {}, 'exp': {}, 'st': {}, 'orig': {}, 'dest': {}}
    for y in YEARS:
        for key, df, pk in (('imp', imp, 'orig'), ('exp', exp, 'dest')):
            s = df[(df.COUNTRY == cn)]
            rec[key][y] = monthly(s[s.PARTNER_COUNTRY == 'TOTAL'], y)
            p = s[(s.y == y) & ~s.PARTNER_COUNTRY.isin(AGG)].groupby('PARTNER_COUNTRY').OBS_VALUE.sum()
            rec[pk][y] = {k: round(float(v), 1) for k, v in p.items() if v > 0.5}
        rec['st'][y] = monthly(st[st.COUNTRY == cn], y)
    out['c'][iso] = rec
json.dump(out, open(out_f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
pl = out['c']['PL']; print('PL 2025 import kt', sum(v or 0 for v in pl['imp'][2025]), 'origins', pl['orig'][2025])
