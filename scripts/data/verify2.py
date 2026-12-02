import csv, json, collections
base='/tmp/claude-0/-home-claude/713d7434-bc54-53d5-a442-be0e7de93ba2/scratchpad/'
D=json.load(open(base+'data3.json')); Y=D['years']
ISO={'AUSTRIA':'AT','BELGIUM':'BE','CZECH':'CZ','DENMARK':'DK','ESTONIA':'EE','FINLAND':'FI','FRANCE':'FR','GERMANY':'DE','GREECE':'GR','HUNGARY':'HU','ICELAND':'IS','IRELAND':'IE','ITALY':'IT','LATVIA':'LV','LITHUANIA':'LT','LUXEMBOURG':'LU','NETHERLANDS':'NL','NORWAY':'NO','POLAND':'PL','PORTUGAL':'PT','SLOVAKIA':'SK','SLOVENIA':'SI','SPAIN':'ES','SWEDEN':'SE','SWITZERLAND':'CH','TURKIYE':'TR','UK':'GB'}
P2K={'MOTOR_GASOLINE':'MG','GAS_DIESEL_HEAVY_OIL':'ON','KEROSENE_JET':'JET','KEROSENE_OTHER':'JET','LPG':'LPG'}
ms=collections.defaultdict(set)
with open(base+'dane/MOSPRODBAL.csv',encoding='utf-8-sig',newline='') as f:
    for x in csv.DictReader(f):
        c=x['COUNTRY']
        if c in ISO and x['ENERGY_PRODUCT'] in P2K and x['UNIT']=='KT' and x['ENERGY_BALANCE_FLOW']=='GRDEL_INLAND_OBS':
            y=int(x['TIME_PERIOD'][:4])
            if 2019<=y<=2025: ms[(P2K[x['ENERGY_PRODUCT']],ISO[c],y)].add(x['TIME_PERIOD'])
inc=sorted((k,len(v)) for k,v in ms.items() if len(v)<12)
print('GRDEL (consumption) series with <12 months:',len(inc),'of',len(ms)); print(inc)
# consumption series completely missing (no GRDEL at all) per year
miss=[(k,iso,Y[i]) for k in ('MG','ON','JET','LPG') for iso in ISO.values() for i in range(7) if D['bal'][k][iso]['gd'][i] is None]
print('consumption missing entirely:',miss)
# biggest trade-file vs balance differences
rows=[]
for k in ('MG','ON','JET','LPG'):
    for iso in ISO.values():
        i=6
        pass
