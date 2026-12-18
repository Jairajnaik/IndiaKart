from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
from pathlib import Path
import os,pandas as pd
os.chdir(Path(__file__).resolve().parent)
m=pd.read_csv('KPIs.csv',index_col=0).iloc[:,0]
pdf=Canvas('Phase4_Report_Jairaj.pdf',pagesize=(612,792))
pdf.setTitle('IndiaKart | CEO business review')
navy='#163451';teal='#00776D';grey='#486177'
def text(x,y,s,size=11,color=navy,b=False):
    pdf.setFillColor(HexColor(color));pdf.setFont('Helvetica-Bold' if b else 'Helvetica',size);pdf.drawString(x,y,s)
def start(n,title):
    pdf.setFillColor(HexColor(teal));pdf.rect(44,746,524,4,fill=1,stroke=0)
    text(44,722,'INDIAKART    /    CEO BUSINESS REVIEW',10,teal,True)
    text(396,722,'24 JUN 2023   -   23 JUN 2025',10,grey)
    text(44,680,title,24,navy,True)
    text(44,32,'Prepared by Jairaj    /    IndiaKart analytics                                          Management review     0'+str(n)+'  /  02',10,grey)
def block(y,title,body):
    text(44,y,title,14,teal,True)
    y-=21
    for line in simpleSplit(body,'Helvetica',11.5,518):
        text(44,y,line,11.5);y-=16
    return y-16
start(1,'Where order value falls away')
for j,(a,b) in enumerate([('GROSS ORDER VALUE',f'INR {m.iloc[0]/1e7:.2f} cr'),('DELIVERED VALUE',f'INR {m.iloc[1]/1e7:.2f} cr'),('AVG. DELIVERED ORDER',f'INR {m.iloc[2]:,.0f}')]):
    x=44+j*177
    pdf.setFillColor(HexColor('#E9F5F2'));pdf.rect(x,590,169,65,fill=1,stroke=0)
    text(x+9,634,a,9,grey,True);text(x+9,605,b,18,navy,True)
y=block(558,'Executive summary','IndiaKart delivered 32,499 of 50,000 orders. Delivered orders accounted for 65.3% of gross order value, with the balance spread across cancelled, returned and unfinished orders. Cancellations and failed payments both exceeded their targets. Electronics generated most recorded item revenue, so stock gaps there deserve close attention. Before expanding festive purchases, address checkout failures and establish which returns actually reached a warehouse.')
y=block(y,'01    Cancellations and payment failures need separate fixes','Customers or operations cancelled 5,996 orders (11.99% against a target below 10%). Payments failed on 1,748 attempts (3.50% against a target below 2%). The files contain no cancellation reason. They cannot establish how many cancellations a payment fix would prevent.')
y=block(y,'02    Electronics leads, but item coverage is incomplete','Electronics contributed 57.74% of recorded delivered item sales, below the 60% concentration threshold. Godrej Camera Elite led products at INR 2.78 crore. Books ranked last. Because 10,071 orders lack item rows, use these rankings for assortment reviews and reconcile the missing lines before allocating budgets.')
y=block(y,'03    Premium customers have higher lifetime spend','Premium profiles averaged INR 532,735 in lifetime spend, 1.47 times Regular profiles, below the threefold goal. Premium delivered orders averaged INR 61,692 versus INR 63,458 for Regular. Test repeat-purchase incentives before offering larger basket discounts.')
text(44,65,'Sources    KPIs.csv, Segments.csv and SQL results 02, 04, 06 and 13. One crore equals INR 10 million.',9,grey)
print(y);pdf.showPage()
start(2,'Priorities for the next quarter')
y=block(643,'Resolve the returns discrepancy first','The brief divides 10,000 requests by 32,499 delivered orders, giving 30.77 requests per 100 deliveries. Only 4,327 delivered orders have a request (13.31%). The remainder link to 3,933 returned, 1,067 cancelled and 673 shipped orders. Both ratios exceed the 8% benchmark, but neither measures confirmed refunds. Payment refund dates are entirely blank.')
y=block(y,'Within 30 days   /   Operations and finance','Match request IDs to warehouse receipts and refunds. Add a product ID to each return line. Size issues account for 1,196 requests, only 46 ahead of changed minds. Test sizing guidance on eligible items and track confirmed returns by product. Avoid penalising suppliers based on mixed baskets.')
y=block(y,'Within 30 days   /   Checkout team','Add reason codes at cancellation and record gateway errors. UPI accounts for 624 failed payments, the largest count. Pilot a retry option there and compare completed orders with a control group. Review weekly against the 2% failure and 10% cancellation thresholds.')
y=block(y,'Within 60 days   /   Inventory and merchandising','Only 922 of 1,000 products are in stock. Replenish the two unavailable products and review the 76 low-stock items by warehouse. Moving 29 more products into stock would exceed 95%. October and November 2024 gross value fell 3.7% year over year despite 41 more orders. Use weekly product demand to guide festive buys.')
y=block(y,'Within 90 days   /   Customer growth','Uttar Pradesh and Maharashtra together account for 35.4% of orders. Test a second-purchase offer in these markets and compare repeat orders and margin with a holdout group. Correct the 10,255 orders dated before registration before using cohorts to evaluate retention.')
text(44,76,'Scope    June 2023 and June 2025 are partial. Delivered value includes tax and is a sales proxy, before costs.',9,grey)
text(44,60,'Sources    Checks.csv, Monthly.csv, Charts 09 and SQL results 04, 05, 07, 08, 12 and 15.',9,grey)
print(y);pdf.save()
