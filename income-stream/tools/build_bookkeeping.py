"""Builds the Small Business Bookkeeping & Tax System spreadsheets (generic + niche editions).
Usage: python3 build_bookkeeping.py <output_dir>"""
import sys, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule
from openpyxl.chart import BarChart, Reference

NAVY="1F3A4D"; TEAL="2E7D7A"; CREAM="F7F5F0"; LIGHT="E3EFEE"; GOLD="C9A54C"
WHITE=PatternFill("solid",fgColor="FFFFFF"); BG=PatternFill("solid",fgColor=CREAM)
HFILL=PatternFill("solid",fgColor=TEAL); TOT=PatternFill("solid",fgColor=LIGHT)
HFONT=Font(bold=True,color="FFFFFF"); BOLD=Font(bold=True,color=NAVY)
thin=Side(style="thin",color="D3DCDB"); BOX=Border(left=thin,right=thin,top=thin,bottom=thin)
MONEY='"$"#,##0.00'; DATE="mm/dd/yyyy"

BASE_CATS=[("Advertising & Marketing","Line 8"),("Car & Truck (actual expenses)","Line 9"),
("Commissions & Platform Fees","Line 10"),("Contract Labor","Line 11"),("Equipment (Section 179)","Line 13"),
("Insurance (business)","Line 15"),("Interest (business loans/cards)","Line 16b"),("Legal & Professional Services","Line 17"),
("Office Expenses","Line 18"),("Rent - Equipment","Line 20a"),("Rent - Space / Booth","Line 20b"),
("Repairs & Maintenance","Line 21"),("Supplies","Line 22"),("Taxes & Licenses","Line 23"),("Travel","Line 24a"),
("Business Meals (50%)","Line 24b"),("Utilities","Line 25"),("Wages","Line 26"),("Cost of Goods / Inventory","Part III"),
("Software & Subscriptions","Line 27a"),("Phone & Internet (business %)","Line 27a"),("Bank & Payment Fees","Line 27a"),
("Education & Training","Line 27a"),("Shipping & Postage","Line 27a"),("Home Office","Line 30")]

EDITIONS={
 "Small-Business-Bookkeeping-and-Tax-System":dict(title="Small Business Bookkeeping & Tax System",who="freelancers & small business owners",rename={},extra=[],src="Client / Platform"),
 "Etsy-Seller-Bookkeeping-and-Tax-System":dict(title="Etsy Seller Bookkeeping & Tax System",who="Etsy & online shop sellers",
   rename={"Commissions & Platform Fees":"Etsy / Marketplace Fees","Cost of Goods / Inventory":"Materials & Inventory (COGS)","Advertising & Marketing":"Etsy Ads & Marketing"},
   extra=[("Packaging Supplies","Line 22"),("Product Photography","Line 27a")],src="Shop / Platform"),
 "Hair-Stylist-Bookkeeping-and-Tax-System":dict(title="Hair Stylist & Beauty Pro Bookkeeping System",who="hair stylists, barbers, nail & lash techs",
   rename={"Rent - Space / Booth":"Booth / Chair / Suite Rent","Cost of Goods / Inventory":"Retail Products for Resale (COGS)","Supplies":"Color, Products & Supplies","Education & Training":"Classes & Continuing Ed"},
   extra=[("Tools (shears, dryers, etc.)","Line 22"),("Laundry & Towels","Line 27a"),("Booking App Fees","Line 27a")],src="Client / Service"),
 "Rideshare-Driver-Bookkeeping-and-Tax-System":dict(title="Rideshare & Delivery Driver Bookkeeping System",who="Uber, Lyft, DoorDash & delivery drivers",
   rename={"Commissions & Platform Fees":"Platform Service Fees","Phone & Internet (business %)":"Phone & Data Plan (business %)"},
   extra=[("Tolls & Parking","Line 9 / 27a"),("Car Washes & Cleaning","Line 27a"),("Phone Mount, Chargers, Bags","Line 22")],src="App / Platform"),
}

def mk(wb,name,first=False,rows=60,cols=12):
    ws=wb.active if first else wb.create_sheet(); ws.title=name
    ws.sheet_view.showGridLines=False; ws.sheet_properties.tabColor=TEAL
    for r in range(1,rows+1):
        for c in range(1,cols+1): ws.cell(r,c).fill=BG
    ws.column_dimensions["A"].width=3; return ws
def head(ws,t,s):
    ws["B2"]=t; ws["B2"].font=Font(name="Georgia",bold=True,size=20,color=NAVY)
    ws["B3"]=s; ws["B3"].font=Font(italic=True,size=10,color="5E6E6D")
def hdr(ws,row,labels,start=2):
    for i,t in enumerate(labels):
        c=ws.cell(row,start+i,t); c.font=HFONT; c.fill=HFILL; c.border=BOX
        c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True)
def widths(ws,ws_w):
    for k,v in ws_w.items(): ws.column_dimensions[k].width=v
def inputs(ws,r1,r2,c1,c2,fmt={}):
    for r in range(r1,r2+1):
        for c in range(c1,c2+1):
            x=ws.cell(r,c); x.fill=WHITE; x.border=BOX
            if c in fmt: x.number_format=fmt[c]

def build(path,ed,sample=False):
    cats=[(ed["rename"].get(n,n),l) for n,l in BASE_CATS]+ed["extra"]
    wb=Workbook()
    # ---- Start Here
    ws=mk(wb,"Start Here",True); widths(ws,{"B":100})
    head(ws,ed["title"],f"Made for {ed['who']}. Type in WHITE cells only. Everything else calculates itself.")
    lines=["QUICK START (10 minutes)",
    "1.  Settings: enter your business name, tax year, the IRS mileage rate, and your estimated tax rates.",
    "2.  Income: log every payment you receive (date, who paid, amount).",
    "3.  Expenses: log every business purchase and pick a category. Categories match IRS Schedule C lines.",
    "4.  Mileage: log business trips. The deduction is calculated for you.",
    "5.  Quarterly Taxes: see how much to set aside and pay each quarter, and when it's due.",
    "6.  Dashboard: your profit and loss by month and by category. Hand this to your tax preparer at year end.",
    "7.  Invoice: fill in and print or save as PDF to bill a client.","",
    "GOOD HABITS",
    "•  Log expenses weekly. Save a photo of every receipt in a folder named by month.",
    "•  Vehicle: use EITHER the mileage log OR actual car expenses, never both. Your tax preparer can help you choose.",
    "•  Business meals are generally only 50% deductible; phone, internet and home office only for the business-use share.",
    "•  New year? File > Save a copy, change the tax year in Settings, and clear the white cells.","",
    "WORKS IN: Microsoft Excel, Google Sheets (File > Import > Upload), Apple Numbers, LibreOffice.","",
    "IMPORTANT: This is a record-keeping tool. Tax figures are rough estimates using the rates YOU enter,",
    "and are not tax, legal or financial advice. Check current IRS rules and talk to a tax professional before filing."]
    for i,t in enumerate(lines):
        c=ws.cell(5+i,2,t); c.font=Font(bold=t.isupper() and t!="",size=12 if t.isupper() else 11,color=NAVY)
    # ---- Settings
    ws=mk(wb,"Settings"); widths(ws,{"B":40,"C":28,"D":55})
    head(ws,"Settings","Fill these in once. Every other tab uses them.")
    hdr(ws,5,["Setting","Your value","Notes"])
    rows=[("Business name","Your Business Name",None,"Shown on the dashboard and invoices"),
          ("Your name","",None,"Optional, for invoices"),
          ("Business email / phone","",None,"For invoices"),
          ("Business address","",None,"For invoices"),
          ("Tax year",2027,"0","Only entries dated in this year are counted"),
          ("IRS standard mileage rate ($/mile)",0.70,'"$"0.000',"EXAMPLE VALUE. Look up this year's rate on irs.gov and replace it"),
          ("Est. federal income tax rate",0.12,"0%","Your expected bracket. Ask your tax preparer if unsure"),
          ("Est. state income tax rate",0.05,"0%","Enter 0% if your state has no income tax"),
          ("Self-employment tax rate",0.153,"0.0%","Social Security + Medicare for the self-employed"),]
    for i,(a,b,f,n) in enumerate(rows):
        r=6+i; ws.cell(r,2,a).border=BOX; c=ws.cell(r,3,b); c.fill=WHITE; c.border=BOX
        if f: c.number_format=f
        ws.cell(r,4,n).font=Font(italic=True,size=9,color="5E6E6D")
    ws["C11"].fill=PatternFill("solid",fgColor="FFF4D6")
    hdr(ws,17,["Expense category (rename or add your own)","Schedule C line"])
    C0=18; CN=C0+31
    for i in range(32):
        r=C0+i; inputs(ws,r,r,2,3)
        if i<len(cats): ws.cell(r,2,cats[i][0]); ws.cell(r,3,cats[i][1])
    S="Settings!"; YEAR=f"{S}$C$10"; RATE=f"{S}$C$11"; FED=f"{S}$C$12"; ST=f"{S}$C$13"; SE=f"{S}$C$14"
    CATR=f"Settings!$B${C0}:$B${CN}"
    # ---- Income
    N=505
    ws=mk(wb,"Income",rows=N,cols=10); widths(ws,{"B":13,"C":24,"D":32,"E":11,"F":14,"G":16,"H":24})
    head(ws,"Income","Every payment you receive. Gross amount (before platform fees; log fees under Expenses).")
    hdr(ws,5,["Date",ed["src"],"Description","Invoice #","Amount","Paid via","Notes"])
    inputs(ws,6,N,2,8,{2:DATE,6:MONEY}); ws.freeze_panes="B6"
    dv=DataValidation(type="list",formula1='"Cash,Check,Card,Bank Transfer,PayPal,Venmo,Zelle,Cash App,Platform Payout,Other"',allow_blank=True); ws.add_data_validation(dv); dv.add(f"G6:G{N}")
    ws["J5"]="Total this year"; ws["J5"].font=BOLD; ws.column_dimensions["J"].width=16
    ws["J6"]=f'=SUMIFS(F6:F{N},B6:B{N},">="&DATE({YEAR},1,1),B6:B{N},"<"&DATE({YEAR}+1,1,1))'; ws["J6"].number_format=MONEY; ws["J6"].font=BOLD
    # ---- Expenses
    ws=mk(wb,"Expenses",rows=N,cols=11); widths(ws,{"B":13,"C":22,"D":30,"E":30,"F":14,"G":15,"H":11})
    head(ws,"Expenses","Every business purchase. Pick a category so it lands on the right Schedule C line.")
    hdr(ws,5,["Date","Vendor","Description","Category","Amount","Paid with","Receipt?"])
    inputs(ws,6,N,2,8,{2:DATE,6:MONEY}); ws.freeze_panes="B6"
    dv=DataValidation(type="list",formula1=CATR,allow_blank=True); ws.add_data_validation(dv); dv.add(f"E6:E{N}")
    dv2=DataValidation(type="list",formula1='"Yes,No"',allow_blank=True); ws.add_data_validation(dv2); dv2.add(f"H6:H{N}")
    ws.conditional_formatting.add(f"H6:H{N}",CellIsRule(operator="equal",formula=['"No"'],font=Font(color="B5473A",bold=True)))
    ws["J5"]="Total this year"; ws["J5"].font=BOLD; ws.column_dimensions["J"].width=16
    ws["J6"]=f'=SUMIFS(F6:F{N},B6:B{N},">="&DATE({YEAR},1,1),B6:B{N},"<"&DATE({YEAR}+1,1,1))'; ws["J6"].number_format=MONEY; ws["J6"].font=BOLD
    # ---- Mileage
    M=405
    ws=mk(wb,"Mileage",rows=M,cols=10); widths(ws,{"B":13,"C":30,"D":20,"E":20,"F":10,"G":14})
    head(ws,"Mileage Log","Business trips only (not your regular commute). Deduction = miles x the rate in Settings.")
    hdr(ws,5,["Date","Purpose / Client","From","To","Miles","Deduction"])
    inputs(ws,6,M,2,6,{2:DATE,6:"0.0"}); ws.freeze_panes="B6"
    for r in range(6,M+1):
        c=ws.cell(r,7,f'=IF(F{r}="","",F{r}*{RATE})'); c.number_format=MONEY; c.border=BOX
    ws["I5"]="Miles this year"; ws["I5"].font=BOLD; ws.column_dimensions["I"].width=18; ws.column_dimensions["J"].width=14
    ws["J5"]=f'=SUMIFS(F6:F{M},B6:B{M},">="&DATE({YEAR},1,1),B6:B{M},"<"&DATE({YEAR}+1,1,1))'
    ws["I6"]="Deduction this year"; ws["I6"].font=BOLD; ws["J6"]=f"=J5*{RATE}"; ws["J6"].number_format=MONEY
    def rng(sheet,valcol,datecol,last,start,end):
        return f'SUMIFS({sheet}!${valcol}$6:${valcol}${last},{sheet}!${datecol}$6:${datecol}${last},">="&{start},{sheet}!${datecol}$6:${datecol}${last},"<"&{end})'
    inc=lambda s,e: rng("Income","F","B",N,s,e)
    exp=lambda s,e: rng("Expenses","F","B",N,s,e)
    mil=lambda s,e: rng("Mileage","G","B",M,s,e)
    # ---- Quarterly Taxes
    ws=mk(wb,"Quarterly Taxes"); widths(ws,{"B":34,"C":16,"D":16,"E":16,"F":16,"G":16})
    head(ws,"Quarterly Estimated Taxes","How much to set aside each quarter. A conservative estimate using the rates in Settings.")
    hdr(ws,5,["","Q1","Q2","Q3","Q4","YEAR TOTAL"])
    qs=[("1,1","4,1","Jan 1 - Mar 31","4,15",0),("4,1","6,1","Apr 1 - May 31","6,15",0),("6,1","9,1","Jun 1 - Aug 31","9,15",0),("9,1","1,1","Sep 1 - Dec 31","1,15",1)]
    labels=["Period","Payment due (approx.)","Income","Expenses","Mileage deduction","Net profit","Self-employment tax","Federal income tax (est.)","State income tax (est.)","TOTAL TO SET ASIDE","Amount you paid","Date paid","Still owed"]
    for i,l in enumerate(labels):
        c=ws.cell(6+i,2,l); c.border=BOX; c.font=BOLD if l.isupper() or l=="Net profit" else Font(color=NAVY)
    for j,(s,e,lab,due,ny) in enumerate(qs):
        col=3+j; L=ws.cell(5,col).column_letter
        sd=f"DATE({YEAR},{s})"; ed_=f"DATE({YEAR}+{ny},{e})" if j==3 else f"DATE({YEAR},{e})"
        ws.cell(6,col,lab); ws.cell(7,col,f"=DATE({YEAR}+{ny},{due})").number_format="mmm d, yyyy"
        ws.cell(8,col,"="+inc(sd,ed_)); ws.cell(9,col,"="+exp(sd,ed_)); ws.cell(10,col,"="+mil(sd,ed_))
        ws.cell(11,col,f"={L}8-{L}9-{L}10"); ws.cell(12,col,f"=MAX({L}11,0)*0.9235*{SE}")
        ws.cell(13,col,f"=MAX({L}11-{L}12/2,0)*{FED}"); ws.cell(14,col,f"=MAX({L}11,0)*{ST}")
        ws.cell(15,col,f"=SUM({L}12:{L}14)"); ws.cell(18,col,f"=MAX({L}15-{L}16,0)")
        for r in range(6,19):
            x=ws.cell(r,col); x.border=BOX; x.alignment=Alignment(horizontal="center")
            if r in (8,9,10,11,12,13,14,15,16,18): x.number_format=MONEY
        for r in (16,17): ws.cell(r,col).fill=WHITE
        ws.cell(17,col).number_format=DATE
    for r in (8,9,10,11,12,13,14,15,16,18):
        c=ws.cell(r,7,f"=SUM(C{r}:F{r})"); c.number_format=MONEY; c.border=BOX; c.font=BOLD
    for c in range(2,8): ws.cell(15,c).fill=TOT; ws.cell(15,c).font=BOLD
    ws["B20"]="Tip: set aside this % of every payment you receive:"; ws["B20"].font=BOLD
    ws["C20"]='=IFERROR(G15/G8,0)'; ws["C20"].number_format="0%"; ws["C20"].font=Font(bold=True,size=14,color=TEAL)
    notes=["How this is estimated: self-employment tax = net profit x 92.35% x the SE tax rate. Income tax = (net profit - half of SE tax) x your rate.",
           "This ignores the standard deduction, credits, other income and withholding, so it usually OVERESTIMATES, which is the safe direction for saving.",
           "Due dates move to the next business day if they land on a weekend or holiday. Pay federal estimates at irs.gov/payments. Not tax advice."]
    for i,t in enumerate(notes): ws.cell(22+i,2,t).font=Font(italic=True,size=9,color="5E6E6D")
    # ---- Dashboard
    ws=mk(wb,"Dashboard",rows=80); widths(ws,{"B":32,"C":15,"D":15,"E":15,"F":15,"G":3,"H":34,"I":12,"J":15})
    ws["B2"]="=Settings!C6&\"  |  Profit & Loss \"&Settings!C10"; ws["B2"].font=Font(name="Georgia",bold=True,size=20,color=NAVY)
    ws["B3"]="Everything here updates automatically. Print or save as PDF for your tax preparer."; ws["B3"].font=Font(italic=True,size=10,color="5E6E6D")
    Y0=f"DATE({YEAR},1,1)"; Y1=f"DATE({YEAR}+1,1,1)"
    kpis=[("GROSS INCOME","="+inc(Y0,Y1)),("EXPENSES","="+exp(Y0,Y1)),("MILEAGE DEDUCTION","="+mil(Y0,Y1)),("NET PROFIT","=C6-D6-E6")]
    for i,(l,f) in enumerate(kpis):
        a=ws.cell(5,3+i,l); a.font=Font(bold=True,size=9,color="FFFFFF"); a.fill=PatternFill("solid",fgColor=NAVY); a.alignment=Alignment(horizontal="center")
        b=ws.cell(6,3+i,f); b.number_format=MONEY; b.font=Font(bold=True,size=14,color=NAVY); b.fill=WHITE; b.alignment=Alignment(horizontal="center"); b.border=BOX
    ws["B5"]="THIS YEAR"; ws["B5"].font=BOLD; ws["B6"]="Est. taxes to set aside:"; ws["B7"]="='Quarterly Taxes'!G15"; ws["B7"].number_format=MONEY; ws["B7"].font=Font(bold=True,size=13,color=GOLD)
    ws.row_dimensions[6].height=26
    hdr(ws,9,["Month","Income","Expenses","Mileage","Net Profit"])
    months=["January","February","March","April","May","June","July","August","September","October","November","December"]
    for i,m in enumerate(months):
        r=10+i; s=f"DATE({YEAR},{i+1},1)"; e=f"DATE({YEAR},{i+2},1)"
        ws.cell(r,2,m); ws.cell(r,3,"="+inc(s,e)); ws.cell(r,4,"="+exp(s,e)); ws.cell(r,5,"="+mil(s,e)); ws.cell(r,6,f"=C{r}-D{r}-E{r}")
        for c in range(2,7):
            x=ws.cell(r,c); x.border=BOX; x.fill=WHITE
            if c>2: x.number_format=MONEY
    ws.cell(22,2,"TOTAL")
    for c,L in zip(range(3,7),"CDEF"): ws.cell(22,c,f"=SUM({L}10:{L}21)")
    for c in range(2,7):
        x=ws.cell(22,c); x.fill=TOT; x.font=BOLD; x.border=BOX
        if c>2: x.number_format=MONEY
    ws.conditional_formatting.add("F10:F22",CellIsRule(operator="lessThan",formula=["0"],font=Font(color="B5473A",bold=True)))
    ch=BarChart(); ch.type="col"; ch.title="Income vs. Expenses by Month"; ch.height=8; ch.width=17
    ch.add_data(Reference(ws,min_col=3,max_col=4,min_row=9,max_row=21),titles_from_data=True)
    ch.set_categories(Reference(ws,min_col=2,min_row=10,max_row=21)); ws.add_chart(ch,"B25")
    hdr(ws,9,["Expense category","Sched. C","Total"],start=8)
    for i in range(32):
        r=10+i; cr=C0+i
        ws.cell(r,8,f'=IF(Settings!B{cr}="","",Settings!B{cr})'); ws.cell(r,9,f'=IF(Settings!B{cr}="","",Settings!C{cr})')
        ws.cell(r,10,f'=IF(Settings!B{cr}="","",SUMIFS(Expenses!$F$6:$F${N},Expenses!$E$6:$E${N},Settings!B{cr},Expenses!$B$6:$B${N},">="&{Y0},Expenses!$B$6:$B${N},"<"&{Y1}))')
        for c in (8,9,10): ws.cell(r,c).border=BOX; ws.cell(r,c).fill=WHITE
        ws.cell(r,10).number_format=MONEY
    ws.cell(42,8,"Mileage (standard rate)"); ws.cell(42,9,"Line 9"); ws.cell(42,10,"=E6")
    ws.cell(43,8,"Uncategorized"); ws.cell(43,9,"check!")
    ws.cell(43,10,"=ROUND(D6-SUM(J10:J41),2)")
    ws.cell(44,8,"TOTAL DEDUCTIONS"); ws.cell(44,10,"=SUM(J10:J43)")
    for r in (42,43,44):
        for c in (8,9,10): ws.cell(r,c).border=BOX; ws.cell(r,c).fill=TOT; ws.cell(r,c).font=BOLD
        ws.cell(r,10).number_format=MONEY
    ws.conditional_formatting.add("J43",CellIsRule(operator="notEqual",formula=["0"],font=Font(color="B5473A",bold=True)))
    ws.page_setup.orientation="landscape"; ws.page_setup.fitToWidth=1; ws.sheet_properties.pageSetUpPr.fitToPage=True
    # ---- Invoice
    ws=mk(wb,"Invoice",rows=45,cols=8); widths(ws,{"B":40,"C":10,"D":14,"E":16})
    ws["B2"]="=Settings!C6"; ws["B2"].font=Font(name="Georgia",bold=True,size=22,color=NAVY)
    ws["B3"]="=Settings!C7"; ws["B4"]="=Settings!C9"; ws["B5"]="=Settings!C8"
    ws["E2"]="INVOICE"; ws["E2"].font=Font(bold=True,size=22,color=TEAL); ws["E2"].alignment=Alignment(horizontal="right")
    for i,l in enumerate(["Invoice #","Date","Due date"]):
        ws.cell(3+i,4,l).font=BOLD; c=ws.cell(3+i,5); c.fill=WHITE; c.border=BOX
    ws["E4"].number_format=DATE; ws["E5"].number_format=DATE; ws["E5"]='=IF(E4="","",E4+14)'
    ws["B8"]="BILL TO"; ws["B8"].font=BOLD
    for r in range(9,12): ws.cell(r,2).fill=WHITE; ws.cell(r,2).border=BOX
    hdr(ws,13,["Description","Qty","Rate","Amount"])
    for r in range(14,26):
        for c in (2,3,4): ws.cell(r,c).fill=WHITE; ws.cell(r,c).border=BOX
        ws.cell(r,4).number_format=MONEY
        a=ws.cell(r,5,f'=IF(C{r}="","",C{r}*D{r})'); a.number_format=MONEY; a.border=BOX
    ws["D27"]="Subtotal"; ws["E27"]="=SUM(E14:E25)"; ws["D28"]="Tax rate"; ws["E28"]=0; ws["E28"].fill=WHITE; ws["E28"].number_format="0.00%"
    ws["D29"]="Tax"; ws["E29"]="=E27*E28"; ws["D30"]="TOTAL DUE"; ws["E30"]="=E27+E29"
    for r in (27,29,30): ws.cell(r,5).number_format=MONEY
    for r in (27,28,29,30): ws.cell(r,4).font=BOLD; ws.cell(r,5).border=BOX
    ws["D30"].fill=TOT; ws["E30"].fill=TOT; ws["E30"].font=Font(bold=True,size=13,color=NAVY)
    ws["B33"]="Payment options / notes:"; ws["B33"].font=BOLD; ws["B34"].fill=WHITE; ws["B34"].border=BOX
    ws["B37"]="Thank you for your business!"; ws["B37"].font=Font(italic=True,color=TEAL,size=12)
    ws["B39"]="Tip: after you send it, log the payment on the Income tab when it arrives."; ws["B39"].font=Font(italic=True,size=9,color="5E6E6D")
    ws.print_area="A1:F38"; ws.page_setup.fitToWidth=1; ws.sheet_properties.pageSetUpPr.fitToPage=True
    if sample:
        import datetime as d, random
        random.seed(4)
        wi,we,wm=wb["Income"],wb["Expenses"],wb["Mileage"]
        for i in range(60):
            dt=d.date(2027,1+i//5,1+(i*3)%27)
            wi.cell(6+i,2,dt); wi.cell(6+i,3,"Client "+str(i%6)); wi.cell(6+i,6,round(random.uniform(200,900),2))
            we.cell(6+i,2,dt); we.cell(6+i,5,cats[i%8][0]); we.cell(6+i,6,round(random.uniform(20,250),2))
            wm.cell(6+i,2,dt); wm.cell(6+i,6,round(random.uniform(5,40),1))
        we.cell(70,2,d.date(2027,3,3)); we.cell(70,6,10)  # uncategorized
        wi.cell(70,2,d.date(2026,12,20)); wi.cell(70,6,99999)  # wrong year: must be ignored
    wb.active=0; wb.save(path)

if __name__=="__main__":
    out=sys.argv[1]; sample="--sample" in sys.argv
    for fn,ed in EDITIONS.items():
        os.makedirs(out,exist_ok=True); build(os.path.join(out,fn+".xlsx"),ed,sample)
        print("built",fn)
