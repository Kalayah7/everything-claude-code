/**
 * Money, deal and restock math for the FBA business workspace.
 * No dependencies and no network. Functions are pure; file access lives in fba.js.
 */

const DAY_MS = 86400000;

const HEADERS = Object.freeze({
  sales: ['date', 'sku', 'units', 'gross', 'amazon_fees', 'refunds', 'ad_spend', 'cogs', 'verified', 'note'],
  expenses: ['date', 'category', 'amount', 'note'],
  inventory: ['sku', 'asin', 'name', 'landed_cost', 'on_hand', 'inbound', 'lead_days', 'status'],
  leads: ['name', 'asin', 'price', 'cost', 'inbound', 'prep', 'referral_pct', 'fba_fee', 'monthly_sales',
    'sellers', 'amazon_selling', 'eligible', 'invoice', 'source', 'note']
});

function round2(n) {
  return Math.round((n + Number.EPSILON) * 100) / 100;
}

/** Strict number: blanks and junk are errors, so a missing cost can never pass as $0. */
function num(value, label, { min = 0 } = {}) {
  const text = String(value === undefined || value === null ? '' : value).replace(/[$,\s]/g, '');
  const n = Number(text);
  if (text === '' || !Number.isFinite(n)) throw new Error(`${label}: a number is required (got "${value === undefined ? '' : value}")`);
  if (n < min) throw new Error(`${label}: must be ${min} or more (got ${n})`);
  return n;
}

function isBlank(value) {
  return value === undefined || value === null || String(value).trim() === '';
}

function yes(value) {
  return /^(y|yes|true)$/i.test(String(value || '').trim());
}

function parseDate(text, label = 'date') {
  const s = String(text || '').trim();
  const t = Date.parse(`${s}T00:00:00Z`);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s) || Number.isNaN(t) || new Date(t).toISOString().slice(0, 10) !== s) {
    throw new Error(`${label}: use a real date as YYYY-MM-DD (got "${text}")`);
  }
  return t;
}

function toDate(ms) {
  return new Date(ms).toISOString().slice(0, 10);
}

/** Monday to Sunday week that contains the date. */
function weekOf(date) {
  const t = parseDate(date);
  const start = t - ((new Date(t).getUTCDay() + 6) % 7) * DAY_MS;
  return { from: toDate(start), to: toDate(start + 6 * DAY_MS) };
}

function monthOf(date) {
  parseDate(date);
  const [y, m] = date.split('-').map(Number);
  return { from: `${date.slice(0, 7)}-01`, to: toDate(Date.UTC(y, m, 0)) };
}

/** CSV with quoted fields. The first line must hold every expected column. */
function parseCsv(text, expected = []) {
  const rows = [];
  let row = [];
  let field = '';
  let quoted = false;
  const src = text.replace(/^\uFEFF/, '');
  for (let i = 0; i < src.length; i++) {
    const c = src[i];
    if (quoted) {
      if (c === '"' && src[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') quoted = false;
      else field += c;
    } else if (c === '"') quoted = true;
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\n') { row.push(field); rows.push(row); row = []; field = ''; }
    else if (c !== '\r') field += c;
  }
  if (quoted) throw new Error('CSV has an unclosed quote');
  if (field !== '' || row.length) { row.push(field); rows.push(row); }
  const filled = rows.filter(r => r.some(f => f.trim() !== ''));
  if (!filled.length) return [];
  const header = filled[0].map(h => h.trim());
  const missing = expected.filter(h => !header.includes(h));
  if (missing.length) throw new Error(`CSV is missing columns: ${missing.join(', ')}`);
  return filled.slice(1).map((r, i) => {
    if (r.length > header.length) throw new Error(`CSV row ${i + 2} has too many columns (put text with commas in quotes)`);
    return Object.fromEntries(header.map((h, j) => [h, (r[j] || '').trim()]));
  });
}

/**
 * Turn raw sales rows into numbers. Cost of goods comes from the row, or from the
 * product's landed cost. If neither exists this throws: profit without cost is fiction.
 */
function normalizeSales(rows, inventory) {
  const cost = new Map(inventory.map(p => [p.sku, p.landed_cost]));
  return rows.map((r, i) => {
    const at = `sales.csv row ${i + 2}`;
    parseDate(r.date, `${at} date`);
    const units = num(r.units, `${at} units`);
    let cogs;
    if (!isBlank(r.cogs)) cogs = num(r.cogs, `${at} cogs`);
    else if (units === 0) cogs = 0;
    else {
      if (isBlank(cost.get(r.sku))) throw new Error(`${at}: no cost for SKU "${r.sku}". Fill in cogs, or landed_cost in inventory.csv`);
      cogs = units * num(cost.get(r.sku), `inventory.csv ${r.sku} landed_cost`);
    }
    const gross = num(r.gross, `${at} gross`);
    const fees = num(r.amazon_fees, `${at} amazon_fees`);
    const refunds = isBlank(r.refunds) ? 0 : num(r.refunds, `${at} refunds`);
    const ads = isBlank(r.ad_spend) ? 0 : num(r.ad_spend, `${at} ad_spend`);
    return { date: r.date, sku: r.sku, units, gross, fees, refunds, ads, cogs,
      net: gross - fees - refunds - ads - cogs, verified: yes(r.verified) };
  });
}

function normalizeExpenses(rows) {
  return rows.map((r, i) => {
    parseDate(r.date, `expenses.csv row ${i + 2} date`);
    if (/inventory|stock|goods/i.test(r.category)) {
      throw new Error(`expenses.csv row ${i + 2}: stock purchases do not go here. They count as cogs when the unit sells`);
    }
    return { date: r.date, category: r.category, amount: num(r.amount, `expenses.csv row ${i + 2} amount`) };
  });
}

function sum(list, pick) {
  return list.reduce((total, item) => total + pick(item), 0);
}

function summarize(sales, expenses, { from, to }) {
  const inRange = r => r.date >= from && r.date <= to;
  const rows = sales.filter(inRange);
  const done = rows.filter(r => r.verified);
  const spent = sum(expenses.filter(inRange), e => e.amount);
  return {
    from, to,
    units: sum(done, r => r.units),
    gross: round2(sum(done, r => r.gross)),
    fees: round2(sum(done, r => r.fees)),
    refunds: round2(sum(done, r => r.refunds)),
    ads: round2(sum(done, r => r.ads)),
    cogs: round2(sum(done, r => r.cogs)),
    expenses: round2(spent),
    net: round2(sum(done, r => r.net) - spent),
    pendingNet: round2(sum(rows.filter(r => !r.verified), r => r.net))
  };
}

/** The goal is $300 in a week OR $1,000 in a month, in verified net profit. */
function goalStatus(sales, expenses, date, goal) {
  const week = summarize(sales, expenses, weekOf(date));
  const month = summarize(sales, expenses, monthOf(date));
  const weekMet = week.net >= goal.weeklyNetTarget;
  const monthMet = month.net >= goal.monthlyNetTarget;
  return { week, month, weekMet, monthMet, met: weekMet || monthMet };
}

/** Under `starter.belowCash` one test may use all the cash, but it must earn a higher return. */
function rulesFor(config, cash) {
  const { belowCash, maxShareOfCash, minRoi } = config.starter;
  return cash < belowCash ? { ...config.buyRules, maxShareOfCash, minRoi } : config.buyRules;
}

/** What is left of one sale after every cost except the product itself and getting it to Amazon. */
function afterFees(price, pct, fbaFee, config) {
  return price
    - Math.max(price * pct / 100, config.fees.minReferralFee)
    - fbaFee * (1 + config.fees.fuelSurchargeRate)
    - config.fees.perItemFee
    - price * config.buyRules.returnsAllowanceRate;
}

function referralPct(value, label) {
  const pct = num(value, label);
  if (pct < 1 || pct > 50) throw new Error(`${label}: write 15 for 15% (got ${pct})`);
  return pct;
}

/** The most to pay in the store for one unit and still pass the profit, ROI and price-drop rules. */
function maxCost(item, config, cash = config.startingCash) {
  const rules = rulesFor(config, cash);
  const price = num(item.price, 'price');
  const pct = referralPct(item.referral_pct, 'referral_pct');
  const fbaFee = num(item.fba_fee, 'fba_fee');
  const extras = num(item.inbound, 'inbound') + (isBlank(item.prep) ? 0 : num(item.prep, 'prep'));
  const left = afterFees(price, pct, fbaFee, config);
  const landed = Math.min(left - rules.minProfitPerUnit, left / (1 + rules.minRoi),
    afterFees(price * (1 - rules.priceDropTest), pct, fbaFee, config), cash * rules.maxShareOfCash);
  return Math.max(0, Math.floor((landed - extras) * 100 + 1e-6) / 100);
}

/**
 * Score one buying lead. BUY needs real fees, a pass on every rule and confirmed eligibility.
 * PASS ON IT = the numbers fail. CHECK FIRST = the numbers work but something is unconfirmed.
 */
function evaluateDeal(lead, config, cash = config.startingCash) {
  const rules = rulesFor(config, cash);
  const at = lead.name || lead.asin || 'deal';
  const price = num(lead.price, `${at} price`);
  const cost = num(lead.cost, `${at} cost`);
  if (price <= 0 || cost <= 0) throw new Error(`${at}: price and cost must be more than 0`);
  const inbound = num(lead.inbound, `${at} inbound (shipping to Amazon plus placement fee, per unit)`);
  const prep = isBlank(lead.prep) ? 0 : num(lead.prep, `${at} prep`);
  const pct = referralPct(lead.referral_pct, `${at} referral_pct`);
  const fbaFee = num(lead.fba_fee, `${at} fba_fee`);
  const monthlySales = num(lead.monthly_sales, `${at} monthly_sales`);
  const sellers = num(lead.sellers, `${at} sellers`);

  const landed = cost + inbound + prep;
  const profitAt = p => afterFees(p, pct, fbaFee, config) - landed;

  const profit = profitAt(price);
  const roi = profit / landed;
  const dropProfit = profitAt(price * (1 - rules.priceDropTest));
  const share = monthlySales / (sellers + 1);
  const affordable = Math.floor(cash * rules.maxShareOfCash / landed);
  const testUnits = Math.max(0, Math.min(rules.maxTestUnits, affordable, Math.floor(share * rules.maxDaysToSell / 30)));

  const fails = [];
  if (profit < rules.minProfitPerUnit) fails.push(`profit $${profit.toFixed(2)} is under $${rules.minProfitPerUnit}`);
  if (roi < rules.minRoi) fails.push(`ROI ${(roi * 100).toFixed(0)}% is under ${rules.minRoi * 100}%`);
  if (dropProfit < 0) fails.push(`loses money if the price drops ${rules.priceDropTest * 100}%`);
  if (monthlySales < rules.minMonthlySales) fails.push(`only ${monthlySales} sales a month`);
  if (yes(lead.amazon_selling)) fails.push('Amazon itself is on the listing');
  if (/^(n|no|false)$/i.test(String(lead.eligible || '').trim())) fails.push('your account is not approved to sell it');
  if (testUnits < 1) fails.push(affordable < 1
    ? `one unit costs more than ${rules.maxShareOfCash * 100}% of your cash` : 'too slow to sell through');

  const checks = [];
  if (isBlank(lead.amazon_selling)) checks.push('is Amazon a seller on the listing?');
  if (!yes(lead.eligible)) checks.push('can your account sell it? (Seller Central > Add a Product)');
  if (!yes(lead.invoice)) checks.push('will you have an invoice or receipt that proves the source?');

  const verdict = fails.length ? 'PASS ON IT' : checks.length ? 'CHECK FIRST' : 'BUY';
  return { name: at, landed: round2(landed), profit: round2(profit), roi, dropProfit: round2(dropProfit),
    share: round2(share), testUnits, testCost: round2(testUnits * landed), verdict, fails, checks };
}

/**
 * How many of each SKU to reorder. Velocity counts all sales, verified or not. A SKU that
 * started selling inside the window is averaged over its own days, 7 at the least.
 */
function restock(inventory, sales, config, date) {
  const { velocityWindowDays, defaultLeadDays, targetCoverDays, slowCoverDays } = config.restock;
  const now = parseDate(date);
  return inventory.filter(p => !/^(dropped|dead)$/i.test(p.status || '')).map(p => {
    const onHand = num(p.on_hand, `inventory.csv ${p.sku} on_hand`);
    const inbound = isBlank(p.inbound) ? 0 : num(p.inbound, `inventory.csv ${p.sku} inbound`);
    const cost = num(p.landed_cost, `inventory.csv ${p.sku} landed_cost`);
    const lead = isBlank(p.lead_days) ? defaultLeadDays : num(p.lead_days, `inventory.csv ${p.sku} lead_days`);
    const mine = sales.filter(s => s.sku === p.sku && s.units > 0 && parseDate(s.date) <= now);
    const recent = mine.filter(s => now - parseDate(s.date) < velocityWindowDays * DAY_MS);
    const age = mine.length ? (now - Math.min(...mine.map(s => parseDate(s.date)))) / DAY_MS + 1 : 0;
    const days = Math.min(velocityWindowDays, Math.max(7, age));
    const perDay = sum(recent, s => s.units) / days;
    const stock = onHand + inbound;
    const cover = perDay > 0 ? stock / perDay : stock > 0 ? Infinity : 0;
    const wanted = Math.max(0, Math.ceil(perDay * (lead + targetCoverDays) - stock));
    let action = 'OK';
    let units = 0;
    if (perDay === 0) action = stock > 0 ? 'NO SALES' : 'EMPTY';
    else if (cover <= lead + 7) { action = 'REORDER'; units = wanted; }
    else if (cover > slowCoverDays) action = 'SLOW';
    return { sku: p.sku, name: p.name, perDay: round2(perDay), stock, cover, action, units,
      cost: round2(units * cost), tiedUp: round2(stock * cost) };
  });
}

/** Units and cash the goal takes, from real results once there are enough of them. */
function goalPlan(sales, config) {
  const a = config.assumptions;
  const done = sales.filter(s => s.verified);
  const units = sum(done, s => s.units);
  const real = units >= a.minUnitsForRealRates;
  const netPerUnit = real ? sum(done, s => s.net) / units : a.netPerUnit;
  const costPerUnit = real ? sum(done, s => s.cogs) / units : a.costPerUnit;
  const base = { real, netPerUnit: round2(netPerUnit), costPerUnit: round2(costPerUnit) };
  if (netPerUnit <= 0) return { ...base, reachable: false };
  const unitsPerMonth = Math.ceil((config.goal.monthlyNetTarget + config.monthlyOverhead) / netPerUnit);
  return { ...base, reachable: true, unitsPerMonth, unitsPerDay: round2(unitsPerMonth / 30),
    cashInStock: Math.ceil(unitsPerMonth * costPerUnit * a.cashCycleDays / 30) };
}

/**
 * Months until monthly profit reaches the goal when `reinvestRate` of profit buys more stock.
 * Small sellers pay a fee per item; from `professionalPlanAtCash` they pay monthly overhead instead.
 */
function monthsToGoal(cash, plan, config, addedPerMonth = 0, limit = 60) {
  if (!plan.reachable) return null;
  const turns = 30 / config.assumptions.cashCycleDays / plan.costPerUnit;
  let working = cash;
  for (let month = 1; month <= limit; month++) {
    const small = working < config.starter.professionalPlanAtCash;
    const profit = small ? working * turns * (plan.netPerUnit - config.fees.perItemFee)
      : working * turns * plan.netPerUnit - config.monthlyOverhead;
    if (profit >= config.goal.monthlyNetTarget) return month;
    working += (profit > 0 ? profit * config.reinvestRate : profit) + addedPerMonth;
    if (working <= 0) return null;
  }
  return null;
}

module.exports = { HEADERS, round2, num, parseDate, weekOf, monthOf, parseCsv, normalizeSales, normalizeExpenses,
  summarize, goalStatus, maxCost, evaluateDeal, restock, goalPlan, monthsToGoal };
