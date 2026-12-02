import pandas as pd, json
base='/tmp/claude-0/-home-claude/713d7434-bc54-53d5-a442-be0e7de93ba2/scratchpad/'
YEARS=list(range(2019,2026))
ISO={'AUSTRIA':'AT','BELGIUM':'BE','CZECH':'CZ','DENMARK':'DK','ESTONIA':'EE','FINLAND':'FI','FRANCE':'FR','GERMANY':'DE','GREECE':'GR','HUNGARY':'HU','ICELAND':'IS','IRELAND':'IE','ITALY':'IT','LATVIA':'LV','LITHUANIA':'LT','LUXEMBOURG':'LU','NETHERLANDS':'NL','NORWAY':'NO','POLAND':'PL','PORTUGAL':'PT','SLOVAKIA':'SK','SLOVENIA':'SI','SPAIN':'ES','SWEDEN':'SE','SWITZERLAND':'CH','TURKIYE':'TR','UK':'GB'}
PM={'MG':['MOTOR_GASOLINE'],'ON':['GAS_DIESEL_HEAVY_OIL'],'JET':['KEROSENE_JET','KEROSENE_OTHER'],'LPG':['LPG']}
d=pd.read_csv(base+'dane/MOSPRODBAL.csv',usecols=['COUNTRY','ENERGY_PRODUCT','ENERGY_BALANCE_FLOW','UNIT','TIME_PERIOD','OBS_VALUE'])
d=d[(d.UNIT=='KT')&(d.ENERGY_BALANCE_FLOW=='CSNATTER')&d.COUNTRY.isin(ISO)]
d['t']=d.TIME_PERIOD.astype(str)
D=json.load(open(base+'data2.json'))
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
json.dump(D,open(base+'data3.json','w'),ensure_ascii=False,separators=(',',':'))
import os; print('KB',os.path.getsize(base+'data3.json')/1024,'missing Dec-2025 stocks',miss)
print({k:v for k,v in D['bal']['MG']['PL'].items() if k in('cs','sc')})
