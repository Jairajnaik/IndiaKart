import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
charts=out/'Charts'
charts.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10,'text.color':'#193551','axes.spines.top':False,'axes.spines.right':False})
age=pd.cut(c.age,[0,19,29,39,49,59,200],labels=['Under 20','20-29','30-39','40-49','50-59','60+']).value_counts(sort=False)
series=[monthly.Orders,monthly.GMV/1e7,share*100,o.status.value_counts(),o.state.value_counts().head(10),c.segment.value_counts(),o.payment_method.value_counts(),age,r.reason.value_counts(),aov.sort_values(ascending=False)]
titles=['Orders by month','Gross merchandise value by month | INR crore','Delivered item sales by category | %','Order status','Top delivery states | orders','Registered customers by segment','Payment method | orders','Customer age | registered profiles','Return requests by reason','Delivered order value by segment | INR']
notes=[]
for j,(title,s) in enumerate(zip(titles,series),1):
    fig,ax=plt.subplots(figsize=(10,4.7),layout='constrained')
    colors=['#067e79','#35598e','#e3933b','#936395','#809cb2']
    if j<3:
        ax.bar(range(len(s)),s,color=['#e3933b' if t[-2:] in ['10','11'] else '#067e79' for t in s.index])
        ax.set_xticks(range(len(s)),s.index,rotation=55,ha='right')
        ax.set_xlabel('Orange marks October and November. Both endpoint months are partial.')
        note=['January 2025 led with 2,239 orders. October and November 2024 together drew only 41 more orders than a year earlier.','October 2024 GMV rose 0.8% year over year, while November fell 8.0%. The two months give little support for a broad festive stock increase.'][j-1]
    elif j in (4,6):
        ax.pie(s,labels=s.index,autopct='%1.1f%%',colors=colors,wedgeprops={'width':.48 if j==4 else 1},pctdistance=.76,textprops={'color':'#142638'},startangle=90)
        for t in ax.texts[2-1::2]: t.set_color('white')
        note='Delivered orders account for about 65% of volume. Cancellations exceed the 10% target.' if j==4 else f"Regular customers number {s.Regular:,}, compared with {s.Premium:,} Premium and {s.Budget:,} Budget customers. These counts include customers with no orders."
    elif j==8:
        bars=ax.bar(s.index.astype(str),s,color='#067e79')
        ax.bar_label(bars)
        ax.margins(y=.15)
        note=f'The largest registration group is {s.idxmax()} with {s.max():,} profiles. The distribution measures the customer base, so purchase frequency needs a separate order analysis.'
    else:
        bars=ax.barh(s.index[::-1],s.values[::-1],color=['#42719a']*(len(s)-1)+['#067e79'])
        ax.bar_label(bars,labels=[f'{a:,.2f}' if j==3 else f'{a:,.0f}' for a in s[::-1]],padding=5)
        ax.margins(x=.18)
        ax.xaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
        note=f'{s.index[0]} leads at {s.iloc[0]:,.2f}'+('%' if j==3 else '')+'. '+{3:'Books has the smallest share among recorded delivered items.',5:'Maharashtra ranks second with 8,179 orders.',7:f'The two leading methods cover {s.iloc[:2].sum()/len(o):.1%} of orders.',9:'Changed Mind trails by only 46 requests, so test multiple interventions.',10:'Premium customers spend less per delivered order than Regular customers.'}[j]
    ax.set_title(title,loc='left',weight='bold',fontsize=15,pad=16)
    fig.savefig(charts/f'{j:02}.png',dpi=135)
    plt.close(fig)
    notes.append(note)
    print(title,note)
