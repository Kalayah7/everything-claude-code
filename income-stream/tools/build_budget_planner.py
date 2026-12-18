import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import DataBarRule, CellIsRule
from openpyxl.chart import PieChart, Reference

out = sys.argv[1]
SAGE="7A9E7E"; CREAM="FAF6EE"; DARK="2F3E36"; BLUSH="E8C6B8"; LIGHT="E4EDE5"
hfont=Font(name="Calibri",bold=True,color="FFFFFF",size=11)
title=Font(name="Georgia",bold=True,size=20,color=DARK)
sub=Font(name="Calibri",italic=True,size=10,color="6B7B70")
hfill=PatternFill("solid",fgColor=SAGE); cfill=PatternFill("solid",fgColor=CREAM)
inp=PatternFill("solid",fgColor="FFFFFF"); tot=PatternFill("solid",fgColor=LIGHT)
thin=Side(style="thin",color="D5DDD6"); box=Border(left=thin,right=thin,top=thin,bottom=thin)
money='"$"#,##0.00'

wb=Workbook()
def sheet(name,first=False):
    ws=wb.active if first else wb.create_sheet()
    ws.title=name; ws.sheet_view.showGridLines=False
    ws.sheet_properties.tabColor=SAGE
    for r in range(1,80):
        for c in range(1,12): ws.cell(r,c).fill=cfill
    ws.column_dimensions["A"].width=3
    return ws
def header(ws,row,cols,start=2):
    for i,t in enumerate(cols):
        c=ws.cell(row,start+i,t); c.font=hfont; c.fill=hfill; c.alignment=Alignment(horizontal="center"); c.border=box
def heading(ws,t,s):
    ws["B2"]=t; ws["B2"].font=title; ws["B3"]=s; ws["B3"].font=sub

# Start Here
ws=sheet("Start Here",True)
heading(ws,"Budget & Debt Freedom Planner","Your money, on one page. Type in the WHITE cells only — everything else calculates itself.")
ws.column_dimensions["B"].width=95
steps=["HOW TO USE",
"1.  Monthly Budget → type your income sources and planned amount for each category.",
"2.  Expense Tracker → log each purchase. Pick a category from the dropdown. 'Actual' on the budget fills in automatically.",
"3.  Debt Payoff → list your debts. See how many months until each is paid off and the total interest.",
"4.  Savings Goals → set goals and watch the progress bars fill up.",
"5.  Start a new month: File → Save a copy, then clear the white cells in the Expense Tracker.",
"",
"WORKS IN: Microsoft Excel, Google Sheets (File → Import), Apple Numbers, LibreOffice.",
"TIP: Rename categories on the Monthly Budget sheet — the dropdown in the tracker updates with them.",
"",
"Personal use only. This planner is a budgeting tool, not financial advice."]
for i,s in enumerate(steps):
    c=ws.cell(5+i,2,s); c.font=Font(bold=(s in("HOW TO USE",)),size=12 if s=="HOW TO USE" else 11,color=DARK)

# Monthly Budget
ws=sheet("Monthly Budget")
heading(ws,"Monthly Budget","Month: ________   Planned vs. actual, side by side.")
for col,w in zip("BCDEF",[26,15,15,15,4]): ws.column_dimensions[col].width=w
header(ws,5,["INCOME","Expected","Received"])
for r in range(6,11):
    ws.cell(r,2,["Paycheck 1","Paycheck 2","Side income","Other",""][r-6])
    for c in(2,3,4): ws.cell(r,c).fill=inp; ws.cell(r,c).border=box
    for c in(3,4): ws.cell(r,c).number_format=money
ws["B11"]="Total income"; ws["C11"]="=SUM(C6:C10)"; ws["D11"]="=SUM(D6:D10)"
cats=["Rent / Mortgage","Utilities","Phone & Internet","Groceries","Dining Out","Gas / Transport","Insurance","Subscriptions","Debt Payments","Savings","Personal Care","Entertainment","Clothing","Gifts / Giving","Kids / Pets","Miscellaneous"]
header(ws,13,["EXPENSES","Budgeted","Actual","Left"])
s=14
for i,cat in enumerate(cats):
    r=s+i; ws.cell(r,2,cat).fill=inp; ws.cell(r,3).fill=inp
    ws.cell(r,4,f"=SUMIFS('Expense Tracker'!$E:$E,'Expense Tracker'!$D:$D,B{r})")
    ws.cell(r,5,f"=C{r}-D{r}")
    for c in(2,3,4,5): ws.cell(r,c).border=box
    for c in(3,4,5): ws.cell(r,c).number_format=money
e=s+len(cats)-1; t=e+1
ws.cell(t,2,"Total expenses"); ws.cell(t,3,f"=SUM(C{s}:C{e})"); ws.cell(t,4,f"=SUM(D{s}:D{e})"); ws.cell(t,5,f"=C{t}-D{t}")
for r in(11,t):
    for c in(2,3,4,5):
        ws.cell(r,c).fill=tot; ws.cell(r,c).font=Font(bold=True,color=DARK); ws.cell(r,c).number_format=money
ws.conditional_formatting.add(f"E{s}:E{t}",CellIsRule(operator="lessThan",formula=["0"],font=Font(color="B5473A",bold=True)))
# summary
ws.column_dimensions["G"].width=24; ws.column_dimensions["H"].width=16
header(ws,5,["SUMMARY","Amount"],start=7)
for i,(lab,f) in enumerate([("Income received","=D11"),("Spent so far",f"=D{t}"),("Left to spend",f"=D11-D{t}"),("Unbudgeted income",f"=C11-C{t}")]):
    ws.cell(6+i,7,lab).border=box; c=ws.cell(6+i,8,f); c.number_format=money; c.border=box; c.font=Font(bold=True,color=DARK)
pie=PieChart(); pie.title="Where the money went"
pie.add_data(Reference(ws,min_col=4,min_row=s,max_row=e)); pie.set_categories(Reference(ws,min_col=2,min_row=s,max_row=e))
pie.height=8; pie.width=11; ws.add_chart(pie,"G12")
catref=f"'Monthly Budget'!$B${s}:$B${e}"

# Expense Tracker
ws=sheet("Expense Tracker")
heading(ws,"Expense Tracker","Log every purchase. Category totals flow into the Monthly Budget automatically.")
for col,w in zip("BCDEF",[13,30,22,14,22]): ws.column_dimensions[col].width=w
header(ws,5,["Date","Description","Category","Amount","Notes"])
dv=DataValidation(type="list",formula1=catref,allow_blank=True); ws.add_data_validation(dv)
for r in range(6,206):
    for c in range(2,7):
        cell=ws.cell(r,c); cell.fill=inp; cell.border=box
    ws.cell(r,2).number_format="mm/dd/yyyy"; ws.cell(r,5).number_format=money
dv.add("D6:D205"); ws.freeze_panes="B6"
# extend fill beyond 80
ws["G5"]="Total logged"; ws["G5"].font=Font(bold=True,color=DARK); ws["H5"]="=SUM(E6:E205)"; ws["H5"].number_format=money
ws.column_dimensions["G"].width=14; ws.column_dimensions["H"].width=14

# Debt Payoff
ws=sheet("Debt Payoff")
heading(ws,"Debt Payoff Tracker","Snowball: pay smallest balance first.  Avalanche: pay highest rate first.  Extra payment goes to your #1 target.")
cols=["Debt","Balance","APR %","Min Payment","Extra Payment","Months to Payoff","Total Interest","Paid Off By"]
for col,w in zip("BCDEFGHI",[22,14,9,14,14,16,15,14]): ws.column_dimensions[col].width=w
header(ws,5,cols)
for r in range(6,16):
    for c in range(2,7): ws.cell(r,c).fill=inp
    for c in range(2,10): ws.cell(r,c).border=box
    for c in(3,5,6,8): ws.cell(r,c).number_format=money
    ws.cell(r,4).number_format='0.00'
    pay=f"(E{r}+F{r})"
    ws.cell(r,7,f'=IF(C{r}="","",IF(D{r}=0,ROUNDUP(C{r}/{pay},0),IFERROR(ROUNDUP(NPER(D{r}/100/12,-{pay},C{r}),0),"Payment too low")))')
    ws.cell(r,8,f'=IF(OR(C{r}="",ISTEXT(G{r})),"",{pay}*G{r}-C{r})')
    ws.cell(r,9,f'=IF(OR(C{r}="",ISTEXT(G{r})),"",EDATE(TODAY(),G{r}))'); ws.cell(r,9).number_format="mmm yyyy"
for r,(n,b,a,m) in zip(range(6,9),[("Example: Credit Card",2400,22.9,75),("Example: Car Loan",9800,6.5,310),("Example: Store Card",650,26.99,35)]):
    ws.cell(r,2,n);ws.cell(r,3,b);ws.cell(r,4,a);ws.cell(r,5,m);ws.cell(r,6,0)
ws["B16"]="TOTAL"; ws["C16"]="=SUM(C6:C15)"; ws["E16"]="=SUM(E6:E15)"; ws["F16"]="=SUM(F6:F15)"; ws["H16"]="=SUM(H6:H15)"
for c in range(2,10):
    ws.cell(16,c).fill=tot; ws.cell(16,c).font=Font(bold=True,color=DARK); ws.cell(16,c).border=box
    if c in(3,5,6,8): ws.cell(16,c).number_format=money
ws["B18"]="Replace the example rows with your own debts. Try adding $50 in 'Extra Payment' and watch the months drop."; ws["B18"].font=sub

# Savings Goals
ws=sheet("Savings Goals")
heading(ws,"Savings Goals","Every dollar has a job.")
for col,w in zip("BCDEFG",[26,14,14,14,12,16]): ws.column_dimensions[col].width=w
header(ws,5,["Goal","Target","Saved","Still Need","Progress","Monthly to hit it in 12 mo"])
for r in range(6,16):
    for c in(2,3,4): ws.cell(r,c).fill=inp
    for c in range(2,8): ws.cell(r,c).border=box
    ws.cell(r,5,f'=IF(C{r}="","",MAX(C{r}-D{r},0))')
    ws.cell(r,6,f'=IF(OR(C{r}="",C{r}=0),"",MIN(D{r}/C{r},1))'); ws.cell(r,6).number_format="0%"
    ws.cell(r,7,f'=IF(C{r}="","",E{r}/12)')
    for c in(3,4,5,7): ws.cell(r,c).number_format=money
for r,(g,t_,sv) in zip(range(6,9),[("Emergency Fund",1000,250),("Vacation",1500,300),("New Laptop",900,600)]):
    ws.cell(r,2,g);ws.cell(r,3,t_);ws.cell(r,4,sv)
ws.conditional_formatting.add("F6:F15",DataBarRule(start_type="num",start_value=0,end_type="num",end_value=1,color=BLUSH))

wb.save(out); print("saved",out)
