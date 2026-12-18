from pathlib import Path
import pandas as pd, numpy as np
root=Path.cwd()
if not (root/'orders DA.csv').exists(): root=root.parent
out=root/'IndiaKart'
out.mkdir(exist_ok=True)
tables={}
profile=[]
checks={}
for name in 'customers inventory orders order_items payments products returns suppliers'.split():
    d=pd.read_csv(root/(name+' DA.csv'),dtype={'pincode':'string','phone':'string'})
    checks[name+' duplicate rows']=d.duplicated().sum()
    checks[name+' duplicate keys']=d.iloc[:,0].duplicated().sum()
    d=d.drop_duplicates().copy()
    for c in d:
        if d[c].dtype=='object': d[c]=d[c].str.strip().replace('',np.nan)
        if c.endswith('_date'):
            parsed=pd.to_datetime(d[c],format='%d-%m-%Y',errors='coerce')
            checks[name+'.'+c+' invalid']=(parsed.isna() & d[c].notna()).sum()
            d[c]=parsed
        if c.endswith(('amount','price','cost','charge','spent','value')): d[c]=pd.to_numeric(d[c],errors='raise')
        profile.append([name,len(d),len(d.columns),c,str(d[c].dtype),d[c].isna().sum(),round(100*d[c].isna().mean(),3)])
    tables[name]=d
profile=pd.DataFrame(profile,columns=['table','rows','columns','field','type','missing','missing_pct'])
o,c,i,r,p,v=tables['orders'],tables['customers'],tables['order_items'],tables['returns'],tables['payments'],tables['inventory']
for name,d in tables.items():
    for parent,other in tables.items():
        key=other.columns[0]
        if name!=parent and key in d: checks[name+' unmatched '+key]=(~d[key].isin(other[key])).sum()
o['month']=o.order_date.dt.strftime('%Y-%m')
o['requested']=o.order_id.isin(r.order_id)
o['high_value']=o.final_amount>500000
o['date_flag']=o.delivered_date.le(o.order_date)
x=o.merge(c[['customer_id','segment','registration_date']],validate='many_to_one')
lines=i.merge(o[['order_id','status','requested','month']],validate='many_to_one')
deliv=o.status.eq('Delivered')
sold=lines[lines.status=='Delivered']
checks.update({'above 5 lakh':o.high_value.sum(),'delivery on or before order':o.date_flag.sum(),'zero lifetime orders':c.total_orders.eq(0).sum(),'before registration':(x.order_date<x.registration_date).sum(),'out of stock':v.status.eq('Out of Stock').sum(),'orders without items':(~o.order_id.isin(i.order_id)).sum(),'line totals differ by >1 INR':(i.groupby('order_id').total_price.sum()-o.set_index('order_id').final_amount).abs().gt(1).sum()})
profile.to_csv(out/'Profile.csv',index=False)
pd.Series(checks).to_csv(out/'Checks.csv',header=['count'])
o.loc[o.high_value|o.date_flag,['order_id','high_value','date_flag']].to_csv(out/'Flags.csv',index=False)
print(profile[profile.missing>0].to_string(index=False))
print({k:int(a) for k,a in checks.items() if a},p.status.value_counts().to_dict(),p.status.eq('Failed').mean(),o.order_date.min(),o.order_date.max())
