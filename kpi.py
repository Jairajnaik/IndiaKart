monthly=o.groupby('month').agg(Orders=('order_id','size'),GMV=('final_amount','sum'))
monthly['MoM_pct']=monthly.GMV.pct_change()*100
monthly['YoY_pct']=monthly.GMV.pct_change(12)*100
cat=sold.groupby('category').total_price.sum().sort_values(ascending=False)
share=cat/cat.sum()
clv=c.groupby('segment').total_spent.mean()
aov=x[x.status=='Delivered'].groupby('segment').final_amount.mean()
metrics=pd.Series({'GMV INR':o.final_amount.sum(),'Delivered revenue INR':o.loc[deliv,'final_amount'].sum(),'Delivered AOV INR':o.loc[deliv,'final_amount'].mean(),'Cancellation %':100*o.status.eq('Cancelled').mean(),'Requests per 100 delivered':100*len(r)/deliv.sum(),'Top category %':100*share.iloc[0],'Payment failure %':100*p.status.eq('Failed').mean(),'Fill %':100*v.status.eq('In Stock').mean(),'Delivered with request %':100*o.loc[deliv,'requested'].mean()})
x['cohort']=x.registration_date.dt.strftime('%Y-%m')
x['offset']=(x.order_date.dt.year-x.registration_date.dt.year)*12+x.order_date.dt.month-x.registration_date.dt.month
valid=x[(x.order_date>=x.registration_date)&x.offset.between(0,2)]
cohort=pd.crosstab(valid.cohort,valid.offset).reindex(index=sorted(c.registration_date.dt.strftime('%Y-%m').unique()),columns=[0,1,2],fill_value=0)
for m in cohort.index:
    for k in cohort:
        if pd.Period(m,'M')+k>pd.Period(o.order_date.max(),'M'): cohort.loc[m,k]=np.nan
cohort.columns=['Registration month','Month 2','Month 3']
cohort.insert(0,'Registrations',c.registration_date.dt.strftime('%Y-%m').value_counts())
segments=pd.DataFrame({'CLV':clv,'AOV':aov})
for label,data in [('KPIs',metrics),('Monthly',monthly),('Segments',segments),('Cohorts',cohort),('CategoryShare',share)]:
    data.to_csv(out/(label+'.csv'))
    print(label,data.round(3).to_string())
