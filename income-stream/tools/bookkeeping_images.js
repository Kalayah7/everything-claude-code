// Renders Etsy listing images for the bookkeeping system. Usage: node bookkeeping_images.js <out_dir>
const { chromium } = require('playwright');
const out = process.argv[2];
const css = `<style>*{margin:0;box-sizing:border-box}body{width:2000px;height:1600px;background:#F7F5F0;font-family:Arial,sans-serif;color:#1F3A4D;padding:90px;display:flex;flex-direction:column;align-items:center;justify-content:center}
.pill{background:#2E7D7A;color:#fff;font-weight:700;font-size:32px;padding:16px 40px;border-radius:60px;letter-spacing:3px}
h1{font-family:Georgia,serif;font-size:118px;line-height:1.05;text-align:center;margin:44px 0 26px}
h2{font-family:Georgia,serif;font-size:92px;margin-bottom:50px}
.sub{font-size:40px;color:#5E6E6D;text-align:center}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:32px;width:100%;margin-top:60px}
.card{background:#fff;border:3px solid #E3EFEE;border-radius:26px;padding:38px 46px;font-weight:700;font-size:42px}
.card span{display:block;font-weight:400;font-size:30px;color:#5E6E6D;margin-top:10px}
.gold{color:#C9A54C}.kpis{display:flex;gap:28px;width:100%}.kpi{flex:1;background:#fff;border-radius:22px;border:3px solid #E3EFEE;overflow:hidden}
.kpi b{display:block;background:#1F3A4D;color:#fff;font-size:26px;padding:16px;text-align:center;letter-spacing:2px}.kpi div{font-size:54px;font-weight:700;text-align:center;padding:30px 0}
.chart{display:flex;align-items:flex-end;gap:26px;height:560px;width:100%;background:#fff;border-radius:22px;border:3px solid #E3EFEE;padding:40px 50px 70px;margin-top:34px;position:relative}
.m{flex:1;display:flex;gap:6px;align-items:flex-end;height:100%;position:relative}.m i{flex:1;display:block;border-radius:6px 6px 0 0}.m em{position:absolute;bottom:-50px;width:100%;text-align:center;font-style:normal;font-size:24px;color:#5E6E6D}
table{width:100%;border-collapse:collapse;font-size:38px;background:#fff}td,th{border:3px solid #E3EFEE;padding:22px 26px;text-align:center}th{background:#2E7D7A;color:#fff}td:first-child{text-align:left;font-weight:700}
.tot td{background:#E3EFEE;font-weight:700}</style>`;
const ed = {
 'cover-small-business': ['Small Business<br>Bookkeeping &amp; Tax System','For freelancers, side hustlers &amp; self-employed'],
 'cover-etsy-seller': ['Etsy Seller<br>Bookkeeping &amp; Tax System','Track sales, fees, materials &amp; profit'],
 'cover-hair-stylist': ['Hair Stylist &amp; Beauty Pro<br>Bookkeeping System','For stylists, barbers, nail &amp; lash techs'],
 'cover-rideshare-driver': ['Rideshare &amp; Delivery Driver<br>Bookkeeping System','Mileage, fees &amp; quarterly taxes, done'],
};
const pages = {};
for (const [k,[t,s]] of Object.entries(ed)) pages[k] = `${css}<div class="pill">EXCEL + GOOGLE SHEETS · INSTANT DOWNLOAD</div><h1>${t}</h1><p class="sub">${s}</p>
<div class="grid"><div class="card">Tax-ready categories<span>Matched to IRS Schedule C lines</span></div><div class="card">Quarterly tax calculator<span>Know what to set aside, and when</span></div>
<div class="card">Mileage log<span>Deduction calculated automatically</span></div><div class="card">Profit &amp; loss dashboard<span>Hand it to your tax preparer</span></div></div>`;
pages['2-whats-included'] = `${css}<h2>Everything in one file</h2><div class="grid">
<div class="card">1 · Settings<span>Your business, tax year &amp; rates</span></div><div class="card">2 · Income Log<span>500 rows, every payment</span></div>
<div class="card">3 · Expense Tracker<span>500 rows, Schedule C dropdowns</span></div><div class="card">4 · Mileage Log<span>400 trips, auto deduction</span></div>
<div class="card">5 · Quarterly Taxes<span>Set-aside amounts + due dates</span></div><div class="card">6 · P&amp;L Dashboard<span>Monthly chart + category totals</span></div>
<div class="card">7 · Invoice Template<span>Fill in, print or save as PDF</span></div><div class="card">+ Quick-Start Guide<span>Up and running in 10 minutes</span></div></div>`;
const inc=[2410,2980,4123,2310,2388,2760,3105,2240,3420,2870,3550,3700], ex=[640,720,810,590,770,700,880,620,690,760,720,740];
const bars = inc.map((v,i)=>`<div class="m"><i style="height:${v/9.5}px;background:#2E7D7A"></i><i style="height:${ex[i]/9.5}px;background:#C9A54C"></i><em>${'JFMAMJJASOND'[i]}</em></div>`).join('');
pages['3-dashboard'] = `${css}<h2 style="margin-bottom:34px">Your year at a glance</h2><div class="kpis">
<div class="kpi"><b>GROSS INCOME</b><div>$35,856</div></div><div class="kpi"><b>EXPENSES</b><div>$8,640</div></div><div class="kpi"><b>MILEAGE</b><div>$820</div></div><div class="kpi"><b>NET PROFIT</b><div style="color:#2E7D7A">$26,396</div></div></div>
<div class="chart">${bars}</div><p class="sub" style="margin-top:30px"><b style="color:#2E7D7A">■</b> Income &nbsp; <b class="gold">■</b> Expenses &nbsp;·&nbsp; Updates automatically as you log (sample data shown)</p>`;
pages['4-quarterly-taxes'] = `${css}<h2>No more April surprises</h2><table><tr><th></th><th>Q1</th><th>Q2</th><th>Q3</th><th>Q4</th></tr>
<tr><td>Net profit</td><td>$6,712</td><td>$3,180</td><td>$5,960</td><td>$8,490</td></tr><tr><td>Self-employment tax</td><td>$948</td><td>$449</td><td>$842</td><td>$1,200</td></tr>
<tr><td>Income tax, fed + state (est.)</td><td>$1,084</td><td>$514</td><td>$963</td><td>$1,371</td></tr><tr class="tot"><td>Set aside</td><td>$2,033</td><td>$963</td><td>$1,805</td><td>$2,571</td></tr>
<tr><td>Due</td><td>Apr 15</td><td>Jun 15</td><td>Sep 15</td><td>Jan 15</td></tr></table>
<p class="sub" style="margin-top:44px">Uses the tax rates you enter · Sample data shown · Estimates, not tax advice</p>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2000,height:1600}});
for(const [f,h] of Object.entries(pages)){await p.setContent(h);await p.screenshot({path:`${out}/${f}.png`});}await b.close();})();
