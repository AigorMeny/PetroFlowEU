#!/usr/bin/env python3
"""Roczne dane Petro Flow Europa -> data/petroflow-data.json
Użycie: python3 build_annual.py <katalog_roboczy_z_dane_ie_gd> <wyjscie.json> <country_details.csv> 2005 2025
Katalog roboczy: dane/MOSPRODBAL.csv, ie/MOSIMPORTS.csv, ie/MOSEXPORTS.csv, gd/GLOBALDEM.csv"""
import pandas as pd, json
import sys,os
WORK=sys.argv[1]; OUT=sys.argv[2]; CD=sys.argv[3]; Y0=int(sys.argv[4]); Y1=int(sys.argv[5])
base=WORK+'/'
YEARS=list(range(Y0,Y1+1))
# Europe: data code -> (iso2, Polish name)
EU={'ALBANIA':('AL','Albania'),'AUSTRIA':('AT','Austria'),'BELARUS':('BY','Białoruś'),'BELGIUM':('BE','Belgia'),'BOSNIAHERZ':('BA','Bośnia i Hercegowina'),'BULGARIA':('BG','Bułgaria'),'CROATIA':('HR','Chorwacja'),'CYPRUS':('CY','Cypr'),'CZECH':('CZ','Czechy'),'DENMARK':('DK','Dania'),'ESTONIA':('EE','Estonia'),'FINLAND':('FI','Finlandia'),'FRANCE':('FR','Francja'),'GERMANY':('DE','Niemcy'),'GREECE':('GR','Grecja'),'HUNGARY':('HU','Węgry'),'ICELAND':('IS','Islandia'),'IRELAND':('IE','Irlandia'),'ITALY':('IT','Włochy'),'KOSOVO':('XK','Kosowo'),'LATVIA':('LV','Łotwa'),'LITHUANIA':('LT','Litwa'),'LUXEMBOURG':('LU','Luksemburg'),'MALTA':('MT','Malta'),'MOLDOVA':('MD','Mołdawia'),'MONTENEGRO':('ME','Czarnogóra'),'NETHERLANDS':('NL','Holandia'),'NORTHMACED':('MK','Macedonia Płn.'),'NORWAY':('NO','Norwegia'),'POLAND':('PL','Polska'),'PORTUGAL':('PT','Portugalia'),'ROMANIA':('RO','Rumunia'),'SERBIA':('RS','Serbia'),'SLOVAKIA':('SK','Słowacja'),'SLOVENIA':('SI','Słowenia'),'SPAIN':('ES','Hiszpania'),'SWEDEN':('SE','Szwecja'),'SWITZERLAND':('CH','Szwajcaria'),'UK':('GB','Wielka Brytania'),'UKRAINE':('UA','Ukraina'),'TURKIYE':('TR','Turcja')}
# extra partner names (Polish)
PL={'USA':'USA','RUSSIA':'Rosja','CHINA':'Chiny','INDIA':'Indie','SAUDIARABIA':'Arabia Saudyjska','KOREA':'Korea Płd.','JAPAN':'Japonia','CANADA':'Kanada','AUSTRALIA':'Australia','NEWZEALAND':'Nowa Zelandia','MEXICO':'Meksyk','ISRAEL':'Izrael','CHILE':'Chile','EGYPT':'Egipt','ALGERIA':'Algieria','LIBYA':'Libia','NIGERIA':'Nigeria','KAZAKHSTAN':'Kazachstan','AZERBAIJAN':'Azerbejdżan','UAE':'ZEA','KUWAIT':'Kuwejt','QATAR':'Katar','OMAN':'Oman','BAHRAIN':'Bahrajn','IRAQ':'Irak','IRAN':'Iran','SINGAPORE':'Singapur','TAIPEI':'Tajwan','BRAZIL':'Brazylia','ARGENTINA':'Argentyna','COLOMBIA':'Kolumbia','VENEZUELA':'Wenezuela','TRINIDAD':'Trynidad i Tobago','MOROCCO':'Maroko','TUNISIA':'Tunezja','SOUTHAFRICA':'RPA','ANGOLA':'Angola','GHANA':'Ghana','CURACAO':'Curaçao','PANAMA':'Panama','GEORGIA':'Gruzja','ARMENIA':'Armenia','UZBEKISTAN':'Uzbekistan','TURKMENIST':'Turkmenistan','TURKMENISTAN':'Turkmenistan','BRUNEI':'Brunei','MALAYSIA':'Malezja','THAILAND':'Tajlandia','INDONESIA':'Indonezja','VIETNAM':'Wietnam','PHILIPPINES':'Filipiny','PAKISTAN':'Pakistan','SYRIA':'Syria','LEBANON':'Liban','JORDAN':'Jordania','YEMEN':'Jemen','ECUADOR':'Ekwador','PERU':'Peru','CUBA':'Kuba','GIBRALTAR':'Gibraltar','FAROE':'Wyspy Owcze','GREENLAND':'Grenlandia','EQGUINEA':'Gwinea Równikowa','GABON':'Gabon','CAMEROON':'Kamerun','SENEGAL':'Senegal','COTEIVOIRE':'Wybrzeże Kości Słoniowej','CONGO_REPUB':'Kongo','CONGO_DRC':'DR Konga','MAURITANIA':'Mauretania','SUDAN':'Sudan','NONSPEC':'Nieokreślone','HONGKONG':'Hongkong','BAHAMAS':'Bahamy','PAPUANG':'Papua-Nowa Gwinea','CSFR':'Czechosłowacja','KYRGYZSTAN':'Kirgistan','TAJIKISTAN':'Tadżykistan','MONGOLIA':'Mongolia','BANGLADESH':'Bangladesz','SRILANKA':'Sri Lanka','MYANMAR':'Mjanma','CAMBODIA':'Kambodża','JAMAICA':'Jamajka','GUYANA':'Gujana','SURINAME':'Surinam','BARBADOS':'Barbados','BERMUDA':'Bermudy','DOMINICANR':'Dominikana','DOMINICANREP':'Dominikana','GUATEMALA':'Gwatemala','HONDURAS':'Honduras','NICARAGUA':'Nikaragua','COSTARICA':'Kostaryka','ELSALVADOR':'Salwador','URUGUAY':'Urugwaj','PARAGUAY':'Paragwaj','BOLIVIA':'Boliwia','KENYA':'Kenia','TANZANIA':'Tanzania','ETHIOPIA':'Etiopia','MOZAMBIQUE':'Mozambik','ZAMBIA':'Zambia','ZIMBABWE':'Zimbabwe','NAMIBIA':'Namibia','BOTSWANA':'Botswana','TOGO':'Togo','BENIN':'Benin','GAMBIA':'Gambia','CHAD':'Czad','NIGER':'Niger','MALI':'Mali','MAURITIUS':'Mauritius','ERITREA':'Erytrea','NEPAL':'Nepal','NEUTRALZONE':None,'PALESTINE':'Palestyna','AFGHANIS':'Afganistan','KOREADPR':'Korea Płn.'}
cd=pd.read_csv(CD,dtype=str)
iso=dict(zip(cd.COUNTRY_CODE,cd.ISO_ALPHA_2)); eng=dict(zip(cd.COUNTRY_CODE,cd.COUNTRY_NAME))
iso.update({'LUXEMBOURG':'LU','NETHERLANDS':'NL','SWITZERLAND':'CH','NORTHMACED':'MK','AUSTRALIA':'AU','NEWZEALAND':'NZ','SAUDIARABIA':'SA','SOUTHAFRICA':'ZA','PHILIPPINES':'PH','CONGO_DRC':'CD','CONGO_REPUB':'CG','TURKMENISTAN':'TM','DOMINICANREP':'DO','BAHAMAS':'BS','PAPUANG':'PG','NONSPEC':'--'})
AGG={'TOTAL','OECD36','F_USSR_X_OECD','OPEC','OTHER_F_USSR','BENELUX','SCANDINAVIA','NEUTRALZONE','NEUTRALZON','USA_50','USA_TERRITORIES'}
def pname(k):
    if k in EU: return EU[k][1]
    if k in PL and PL[k]: return PL[k]
    return eng.get(k,k.title())
def is_country(k): return (k in iso) and not k.startswith('OTH') and k not in AGG
PRODS=[('MG','Benzyna','MOTOR_GASOLINE',['MOTOR_GASOLINE'],8.45),('ON','Olej napędowy (ON)','GAS_DIESEL_OIL',['GAS_DIESEL_HEAVY_OIL'],7.46),('JET','Paliwo lotnicze i nafta','KEROSENE',['KEROSENE_JET','KEROSENE_OTHER'],7.90),('LPG','LPG','LPG_ETHANE',['LPG'],11.6)]
# demand
g=pd.read_csv(base+'gd/GLOBALDEM.csv',usecols=['COUNTRY','ENERGY_PRODUCT','FREQUENCY','TIME_PERIOD','OBS_VALUE'])
g=g[(g.FREQUENCY=='A')&g.COUNTRY.isin(EU)]
g['y']=g.TIME_PERIOD.astype(int)
dem={}
for k,_,dp,_,_ in PRODS:
    s=g[(g.ENERGY_PRODUCT==dp)&g.y.isin(YEARS)]
    dem[k]={}
    for c,grp in s.groupby('COUNTRY'):
        m=dict(zip(grp.y,grp.OBS_VALUE)); dem[k][EU[c][0]]=[round(m[y],2) if y in m else None for y in YEARS]
# trade
cols=['COUNTRY','ENERGY_PRODUCT','PARTNER_COUNTRY','TIME_PERIOD','OBS_VALUE']
trade={}; reporters=set(); pnames={}
for flow,fn in [('imp','MOSIMPORTS'),('exp','MOSEXPORTS')]:
    d=pd.read_csv(base+f'ie/{fn}.csv',usecols=cols)
    d=d[d.COUNTRY.isin(EU)]
    d['y']=d.TIME_PERIOD.astype(str).str[:4].astype(int); d=d[d.y.isin(YEARS)]
    reporters|=set(d.COUNTRY)
    for k,_,_,tp,_ in PRODS:
        s=d[d.ENERGY_PRODUCT.isin(tp)]
        tot=s[s.PARTNER_COUNTRY=='TOTAL'].groupby(['COUNTRY','y']).OBS_VALUE.sum()
        ps=s[s.PARTNER_COUNTRY.map(is_country)].groupby(['COUNTRY','PARTNER_COUNTRY','y']).OBS_VALUE.sum().reset_index()
        T={};P={}
        for c in set(s.COUNTRY):
            T[EU[c][0]]=[round(float(tot.get((c,y),0)),1) for y in YEARS]
            sc=ps[ps.COUNTRY==c]; per=[]
            for y in YEARS:
                r=sc[(sc.y==y)&(sc.OBS_VALUE>0)].sort_values('OBS_VALUE',ascending=False).head(5)
                per.append([[p,round(float(v),1)] for p,v in zip(r.PARTNER_COUNTRY,r.OBS_VALUE)])
                for p in r.PARTNER_COUNTRY: pnames[p]=[iso.get(p,'--'),pname(p)]
            P[EU[c][0]]=per
        trade[(flow,k)]=(T,P)
out={'years':YEARS,'prods':[{'k':k,'n':n,'bbl':b} for k,n,_,_,b in PRODS],
 'ctry':{EU[c][0]:{'n':EU[c][1],'t':1 if c in reporters else 0} for c in EU},
 'dem':dem,'imp':{k:trade[('imp',k)][0] for k,*_ in PRODS},'exp':{k:trade[('exp',k)][0] for k,*_ in PRODS},
 'ip':{k:trade[('imp',k)][1] for k,*_ in PRODS},'ep':{k:trade[('exp',k)][1] for k,*_ in PRODS},'pn':pnames}
D=out

ISO_OECD={'AUSTRIA':'AT','BELGIUM':'BE','CZECH':'CZ','DENMARK':'DK','ESTONIA':'EE','FINLAND':'FI','FRANCE':'FR','GERMANY':'DE','GREECE':'GR','HUNGARY':'HU','ICELAND':'IS','IRELAND':'IE','ITALY':'IT','LATVIA':'LV','LITHUANIA':'LT','LUXEMBOURG':'LU','NETHERLANDS':'NL','NORWAY':'NO','POLAND':'PL','PORTUGAL':'PT','SLOVAKIA':'SK','SLOVENIA':'SI','SPAIN':'ES','SWEDEN':'SE','SWITZERLAND':'CH','TURKIYE':'TR','UK':'GB'}
ISO=ISO_OECD
PM={'MG':['MOTOR_GASOLINE'],'ON':['GAS_DIESEL_HEAVY_OIL'],'JET':['KEROSENE_JET','KEROSENE_OTHER'],'LPG':['LPG']}
FL={'ref':'REFINOUT','tr':'TRANSFERS_PPRECPTS','sc':'STCHANAT','bk':'BUNKERS_MARINE','sd':'STATDIFF_GRDEL','gd':'GRDEL_INLAND_OBS','imp':'IMPORTS','exp':'EXPORTS'}
d=pd.read_csv(base+'dane/MOSPRODBAL.csv',usecols=['COUNTRY','ENERGY_PRODUCT','ENERGY_BALANCE_FLOW','UNIT','TIME_PERIOD','OBS_VALUE'])
d=d[(d.UNIT=='KT')&d.COUNTRY.isin(ISO)&d.ENERGY_BALANCE_FLOW.isin(FL.values())]
d['y']=d.TIME_PERIOD.astype(str).str[:4].astype(int); d=d[d.y.isin(YEARS)]
bal={}; issues=[]; ISO=ISO_OECD
for k,prods in PM.items():
    s=d[d.ENERGY_PRODUCT.isin(prods)]
    bal[k]={}
    g=s.groupby(['COUNTRY','ENERGY_BALANCE_FLOW','y']).OBS_VALUE.sum()
    cnt=s.groupby(['COUNTRY','ENERGY_BALANCE_FLOW','y']).TIME_PERIOD.nunique()
    for c,iso in ISO.items():
        rec={}
        for key,fl in FL.items():
            arr=[]
            for y in YEARS:
                if (c,fl,y) in g.index: arr.append(round(float(g[(c,fl,y)]),1))
                else: arr.append(None if key=='gd' else 0.0)
            rec[key]=arr
        bal[k][iso]=rec
        # replace trade totals by balance totals so everything is consistent
        D['imp'][k][iso]=rec['imp']; D['exp'][k][iso]=rec['exp']
        for i,y in enumerate(YEARS):
            if rec['gd'][i] is None: continue
            run=rec['ref'][i]+rec['imp'][i]+rec['tr'][i]-rec['sc'][i]-rec['exp'][i]-rec['bk'][i]-rec['sd'][i]
            res=rec['gd'][i]-run
            if abs(res)>max(5,0.02*rec['gd'][i]): issues.append((k,iso,y,round(rec['gd'][i]),round(res)))
        # months coverage for gd in 2025
        for i,y in enumerate(YEARS):
            n=cnt.get((c,'GRDEL_INLAND_OBS',y))
            if n is not None and n<12:
                issues.append((k,iso,y,'gd months',int(n)))
D['bal']=bal
print('closure issues (prod,country,year,gd,residual):',len(issues)); print(issues[:40])


d3=pd.read_csv(base+'dane/MOSPRODBAL.csv',usecols=['COUNTRY','ENERGY_PRODUCT','ENERGY_BALANCE_FLOW','UNIT','TIME_PERIOD','OBS_VALUE'])
d=d3[(d3.UNIT=='KT')&(d3.ENERGY_BALANCE_FLOW=='CSNATTER')&d3.COUNTRY.isin(ISO)].copy()
d['t']=d.TIME_PERIOD.astype(str)
miss=0
for k,prods in PM.items():
    s=d[d.ENERGY_PRODUCT.isin(prods)]
    g=s.groupby(['COUNTRY','t']).OBS_VALUE.sum()
    for c,iso in ISO.items():
        arr=[]
        for y in YEARS:
            key=(c,f'{y}-12')
            arr.append(round(float(g[key]),1) if key in g.index else None)
        if arr[-1] is None: miss+=1
        D['bal'][k][iso]['cs']=arr

json.dump(D,open(OUT,'w'),ensure_ascii=False,separators=(',',':'))
print('KB',os.path.getsize(OUT)/1024,'years',YEARS[0],YEARS[-1],'issues',len(issues)); print(issues[:30])
