import json,zlib,base64,os
import pandas as pd
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
base=Path('PowerBI')
report=base/'IndiaKart.Report'
model=base/'IndiaKart.SemanticModel'
def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2),encoding='utf8')
save(base/'Phase4_Dashboard_Jairaj.pbip',dict(version='1.0',artifacts=[dict(report=dict(path=report.name))],settings=dict(enableAutoRecovery=True)))
save(report/'definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../'+model.name))))
save(model/'definition.pbism',dict(version='1.0',settings={}))
def schema(key,v='1.0.0',**kwargs):
    return {'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'+key+'/'+v+'/schema.json',**kwargs}
rd=report/'definition'
save(rd/'version.json',schema('versionMetadata',version='2.0.0'))
save(rd/'report.json',schema('report','2.0.0',themeCollection=dict(baseTheme=dict(name='CY24SU10',reportVersionAtImport='5.59',type='SharedResources'))))
def read(n): return pd.read_csv('../'+n+' DA.csv')
o=read('orders')
o['Month']=pd.to_datetime(o.order_date,format='%d-%m-%Y').dt.strftime('%Y-%m')
r=read('returns')
o['Reason']=o.order_id.map(r.set_index('order_id').reason).fillna('No request')
o['Delivered']=o.status.eq('Delivered').astype(int)
o['Net']=o.final_amount*o.Delivered
o['Cancelled']=o.status.eq('Cancelled').astype(int)
o['Orders']=1
o['Requests']=o.Reason.ne('No request').astype(int)
o=o.rename(columns={'status':'Status','channel':'Channel','payment_method':'Method','final_amount':'Amount'})
dims=['Month','Channel','Status','Method','Reason']
sales=o.groupby(dims,as_index=False)[['Amount','Orders','Net','Cancelled','Delivered','Requests']].sum()
c=read('customers')
c['Registration']=pd.to_datetime(c.registration_date,format='%d-%m-%Y').dt.strftime('%Y-%m')
c['Segment']=c.segment
c['Region']=c.state.where(c.state.isin(o.state.value_counts().head(10).index))
cust=c.groupby(['Segment','Registration'],as_index=False).size()
geo=o.merge(c[['customer_id','Segment']]).groupby(['Segment','state'],as_index=False).size()
geo=geo[geo.state.isin(o.state.value_counts().head(10).index)].copy()
geo['Location']=geo.state+', India'
cat=pd.read_csv('SQL/Q02.csv').merge(pd.read_csv('SQL/Q05.csv'))
prod=pd.read_csv('SQL/Q06.csv').merge(read('products')[['product_id','category']])
stock=read('inventory').merge(read('products')[['product_id','product_name','category']])
stock['SKU']=stock.product_id+' | '+stock.product_name
stock['Alert']=stock.SKU.where(stock.status!='In Stock','')
stock['Risk']=stock.status.ne('In Stock').astype(int)
tabs=[];measures=set()
def table(name,df,ms):
    cols=[];types=[]
    for k,t in df.dtypes.items():
        typ='string' if t.kind=='O' else 'int64' if t.kind in 'iu' else 'double'
        col=dict(name=k,dataType=typ,sourceColumn=k,summarizeBy='none')
        if k=='Location':col['dataCategory']='Place'
        cols.append(col)
        types.append('{"'+k+'", '+dict(string='type text',int64='Int64.Type',double='type number')[typ]+'}')
    raw=base64.b64encode(zlib.compress(df.to_json(orient='values',double_precision=4).encode(),9)[2:-4]).decode()
    expr='Table.TransformColumnTypes(Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("'+raw+'", BinaryEncoding.Base64), Compression.Deflate)), '+json.dumps(list(df)).replace('[','{').replace(']','}')+'), {'+', '.join(types)+'})'
    mm=[]
    for k,f in ms.items():
        measures.add((name,k))
        mm.append(dict(name=k,expression=f,formatString='0.00%' if '%' in k else '#,0.00' if 'INR' in k else '#,0'))
    tabs.append(dict(name=name,columns=cols,measures=mm,partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))]))
table('Sales',sales,{'Order count':'SUM(Sales[Orders])','GMV INR':'SUM(Sales[Amount])','AOV INR':'DIVIDE(SUM(Sales[Net]),SUM(Sales[Delivered]))','Cancelled %':'DIVIDE(SUM(Sales[Cancelled]),[Order count])','Return requests':'CALCULATE(SUM(Sales[Requests]),Sales[Requests]>0)'})
table('Mix',cat,{'Revenue INR':'SUM(Mix[revenue])','Exposure %':'DIVIDE(SUM(Mix[requests]),SUM(Mix[delivered]))'})
table('Leaders',prod,{'Sales INR':'SUM(Leaders[revenue])'})
table('Customers',cust,{'Profiles':'SUM(Customers[size])'})
table('Markets',geo[['Segment','Location','size']],{'Volume':'SUM(Markets[size])'})
table('Stock',stock[['warehouse_location','status','category','Alert','Risk','quantity_available']],{'Products':'COUNTROWS(Stock)','Units at risk':'CALCULATE(SUM(Stock[quantity_available]),Stock[Risk]=1)'})
rels=[dict(name='b2170121-6614-4129-9891-5db371abbbed',fromTable='Leaders',fromColumn='category',toTable='Mix',toColumn='category')]
table('Groups',pd.DataFrame({'Segment':sorted(c.Segment.unique())}),{})
for j,t in enumerate(['Customers','Markets']):
    rels.append(dict(name='3d8721f1-2a81-4c03-883b-5dd17353aae'+str(j),fromTable=t,fromColumn='Segment',toTable='Groups',toColumn='Segment'))
save(model/'model.bim',dict(compatibilityLevel=1567,model=dict(culture='en-US',tables=tabs,relationships=rels,defaultPowerBIDataSourceVersion='powerBI_V3')))
pages=[]
def literal(t):return dict(expr=dict(Literal=dict(Value="'"+t.replace("'","''")+"'")))
def visual(kind,x,y,w,h,title,tab=None,**roles):
    global idx
    idx+=1
    name=f'{len(pages)*100+idx:020x}'
    v=dict(visualType=kind)
    if kind=='textbox':
        v['objects']=dict(general=[dict(properties=dict(paragraphs=[dict(textRuns=[dict(value=title,textStyle=dict(fontSize='19pt' if y<40 else '13pt',color='#124867',fontFamily='Segoe UI Semibold'))])]))])
    else:
        qs={}
        for role,field in roles.items():
            assert any(t['name']==tab and field in [a['name'] for a in t['columns']+t['measures']] for t in tabs)
            f={'Measure' if (tab,field) in measures else 'Column':dict(Expression=dict(SourceRef=dict(Entity=tab)),Property=field)}
            qs[role]=dict(projections=[dict(field=f,queryRef=tab+'.'+field,nativeQueryRef=field)])
        v['query']=dict(queryState=qs)
        v['visualContainerObjects']=dict(title=[dict(properties=dict(show=dict(expr=dict(Literal=dict(Value='true'))),text=literal(title)))])
    save(folder/'visuals'/name/'visual.json',schema('visualContainer','2.1.0',name=name,position=dict(x=x,y=y,width=w,height=h,z=idx,tabOrder=idx),visual=v))
def page(title,insight,tab,field):
    global folder,idx
    idx=0
    name=f'{len(pages)+1:020x}'
    pages.append(name)
    folder=rd/'pages'/name
    save(folder/'page.json',schema('page','2.0.0',name=name,displayName=title,displayOption='FitToPage',width=1280,height=720))
    visual('textbox',20,10,1010,58,'INDIAKART     /     0'+str(len(pages))+'     '+title)
    visual('textbox',20,645,1010,70,'Full period   |   '+insight)
    visual('slicer',1045,75,220,520,'Filter by '+field,tab,Values=field)
def chart(kind,pos,title,tab,col,val):
    visual(kind,*pos,title,tab,Category=col,Y=val)
left=(20,75,495,275);right=(530,75,495,275);bottom=(20,365,1005,265)
bar='clusteredBarChart'
page('Revenue overview','Cancellations reached 11.99%. June 2023 and June 2025 cover partial months.','Sales','Channel')
for j,k in enumerate(['Order count','AOV INR','Cancelled %']):visual('card',20+j*335,75,325,125,k,'Sales',Values=k)
chart('lineChart',(20,215,1005,205),'Gross merchandise value | INR','Sales','Month','GMV INR')
chart('clusteredColumnChart',(20,435,1005,195),'Monthly orders','Sales','Month','Order count')
page('Category performance','Electronics earned 57.74% of recorded delivered item sales. Requests identify orders only.','Mix','category')
chart(bar,left,'Delivered items | INR','Mix','category','Revenue INR')
chart(bar,right,'Delivered orders with requests | %','Mix','category','Exposure %')
chart(bar,bottom,'Top ten products overall | delivered sales in INR','Leaders','product_name','Sales INR')
page('Customer insights','Uttar Pradesh leads with 9,507 orders. Regular customers make up 40.26% of profiles.','Groups','Segment')
chart('donutChart',left,'Customer mix','Customers','Segment','Profiles')
visual('map',*right,'Ten largest states by orders','Markets',Category='Location',Size='Volume')
chart('clusteredColumnChart',bottom,'Registrations by month','Customers','Registration','Profiles')
page('Operations','Size Issue leads with 1,196 requests. Status counts describe separate outcomes.','Sales','Channel')
chart('funnel',left,'Orders by status','Sales','Status','Order count')
chart(bar,right,'Orders by payment method','Sales','Method','Order count')
chart(bar,bottom,'Requests by reason','Sales','Reason','Return requests')
page('Inventory alert','76 products are low and two are out of stock. Review replenishment by warehouse.','Stock','warehouse_location')
chart('donutChart',left,'Stock status','Stock','status','Products')
chart(bar,right,'SKUs by warehouse','Stock','warehouse_location','Products')
chart(bar,bottom,'Low and out-of-stock products | available units','Stock','Alert','Units at risk')
save(rd/'pages'/'pages.json',schema('pagesMetadata',pageOrder=pages,activePageName=pages[0]))
