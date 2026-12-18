import sqlite3,json,base64,io,contextlib,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def run(name):
    source=Path(name+'.py').read_text(encoding='utf-8-sig')
    with contextlib.redirect_stdout(io.StringIO()) as buf: exec(source,globals())
    return source,buf.getvalue()
clean,quality=run('clean')
kpi,result=run('kpi')
print(metrics,cat,monthly.loc['2024-07':],aov,r.reason.value_counts(),o.city.value_counts().head(),v.warehouse_location.unique())
db=sqlite3.connect(':memory:')
for name,d in tables.items(): d.to_sql(name,db,index=False)
Path('SQL').mkdir(exist_ok=True)
sql=[]
for n,q in enumerate(Path('Analysis.sql').read_text(encoding='utf-8-sig').strip().rstrip(';').split(';'),1):
    data=pd.read_sql_query(q,db)
    data.to_csv(f'SQL/Q{n:02}.csv',index=False)
    sql.append(data)
np.testing.assert_allclose(sql[12].iloc[0],metrics.iloc[[0,1,2,3,4,6,7]],rtol=1e-10)
np.testing.assert_allclose(sql[1].revenue,cat)
np.testing.assert_allclose(sql[0].gmv,monthly.GMV)
db.close()
eda,observations=run('eda')
def notebook(name,cells):
    items=[]
    for cell in cells:
        if isinstance(cell,str): items.append(dict(cell_type='markdown',source=cell,metadata={}))
        else:
            src,txt=cell
            outputs=[dict(output_type='stream',name='stdout',text=txt)] if txt else []
            items.append(dict(cell_type='code',source=src,metadata={},execution_count=1+sum(t['cell_type']=='code' for t in items),outputs=outputs))
    Path(name+'_Jairaj.ipynb').write_text(json.dumps(dict(nbformat=4,nbformat_minor=4,metadata=dict(kernelspec=dict(name='python3',display_name='Python 3',language='python')),cells=items)),encoding='utf8')
intro='\n\nRun from IndiaKart or its parent folder with the eight original CSVs in the parent. Requires Python, pandas, NumPy and Matplotlib.'
qc='''# Data quality review
The eight tables contain 222,200 rows. No duplicate keys, unmatched foreign keys or invalid dates were detected. All 17,501 missing delivery dates correspond to orders outside Delivered. Payment refund dates are entirely blank, so use the returns register for refund timing and verify it separately. No populated delivery date precedes or equals its order date.

The 312 orders above INR 500,000 remain in GMV pending review. Flags.csv identifies them. The 457 customers reporting zero lifetime orders remain in the customer base. Payments show 48,252 successes and 1,748 failures (3.496%). Two products are out of stock.

10,071 orders have no items and 462 linked orders differ from line totals by more than INR 1. Report order revenue separately from category mix. Exclude 10,255 pre-registration orders only from cohort counts. Returns include 1,067 cancelled and 673 shipped orders. A request alone cannot establish a completed return or a defective SKU. See Profile.csv for every column and Checks.csv for individual tests.'''
Path('Quality.md').write_text(qc,encoding='utf8')
notebook('Phase1_DataCleaning',['# 01 / Data cleaning'+intro,(clean,quality),qc])
pages=['# 02 / Exploratory analysis'+intro,(clean,quality),(kpi,''),(eda,observations)]
for j,note in enumerate(notes,1):
    pages.append(f'### {j}. {titles[j-1]}\n\n![Chart](Charts/{j:02}.png)\n\n'+note)
notebook('Phase2_EDA',pages)
notebook('Phase3_KPIs',['# 03 / Business indicators'+intro,(clean,quality),'## Revenue, rates, segment value and registration cohorts\nGMV includes every status. Net revenue and AOV use Delivered. Category share divides recorded delivered item sales by their sum. CLV uses the supplied lifetime spend. The brief defines returns as all requests per 100 delivered orders. The matched measure limits requests to delivered orders.',(kpi,result),'Month 1 includes the registration date through month end. Counts measure orders, including repeats. Blank cells indicate future months. June 2023 and June 2025 are partial, so growth across these boundaries is distorted.'])
print(observations)
