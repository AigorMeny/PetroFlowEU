import csv, json, collections
b='/tmp/claude-0/-home-claude/713d7434-bc54-53d5-a442-be0e7de93ba2/scratchpad/'
D=json.load(open(b+'data3.json'))
ISO={'AUSTRIA':'AT','BELGIUM':'BE','CZECH':'CZ','DENMARK':'DK','ESTONIA':'EE','FINLAND':'FI','FRANCE':'FR','GERMANY':'DE','GREECE':'GR','HUNGARY':'HU','ICELAND':'IS','IRELAND':'IE','ITALY':'IT','LATVIA':'LV','LITHUANIA':'LT','LUXEMBOURG':'LU','NETHERLANDS':'NL','NORWAY':'NO','POLAND':'PL','PORTUGAL':'PT','SLOVAKIA':'SK','SLOVENIA':'SI','SPAIN':'ES','SWEDEN':'SE','SWITZERLAND':'CH','TURKIYE':'TR','UK':'GB'}
P2K={'MOTOR_GASOLINE':'MG','GAS_DIESEL_HEAVY_OIL':'ON','KEROSENE_JET':'JET','KEROSENE_OTHER':'JET','LPG':'LPG'}
FL={'REFINOUT':'ref','IMPORTS':'imp','EXPORTS':'exp','TRANSFERS_PPRECPTS':'tr','STCHANAT':'sc','GRDEL_INLAND_OBS':'gd','BUNKERS_MARINE':'bk','STATDIFF_GRDEL':'sd'}
bal=collections.defaultdict(float)
with open(b+'dane/MOSPRODBAL.csv',encoding='utf-8-sig',newline='') as f:
    for x in csv.DictReader(f):
        c=x['COUNTRY']
        if c in ISO and x['ENERGY_PRODUCT'] in P2K and x['UNIT']=='KT' and x['ENERGY_BALANCE_FLOW'] in FL and x['OBS_VALUE']!='':
            y=int(x['TIME_PERIOD'][:4])
            if 2019<=y<=2025: bal[(P2K[x['ENERGY_PRODUCT']],ISO[c],y,FL[x['ENERGY_BALANCE_FLOW']])]+=float(x['OBS_VALUE'])
partners=set(D['pn'].keys())
tr=collections.defaultdict(float)
for fn,kind in (('ie/MOSIMPORTS.csv','i'),('ie/MOSEXPORTS.csv','e')):
    with open(b+fn,encoding='utf-8-sig',newline='') as f:
        for x in csv.DictReader(f):
            c=x['COUNTRY']
            if c in ISO and x['ENERGY_PRODUCT'] in P2K and x['PARTNER_COUNTRY'] in partners and x['OBS_VALUE']!='':
                y=int(x['TIME_PERIOD'][:4])
                if 2019<=y<=2025: tr[(P2K[x['ENERGY_PRODUCT']],ISO[c],y,kind,x['PARTNER_COUNTRY'])]+=float(x['OBS_VALUE'])
out={'bal':{'|'.join(map(str,k)):v for k,v in bal.items()},'tr':{'|'.join(map(str,k)):v for k,v in tr.items()}}
json.dump(out,open(b+'raw_expect.json','w'))
print(len(bal),len(tr))
print('partner keys excluded sample ok; partners:',len(partners))
