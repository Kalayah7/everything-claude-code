#!/usr/bin/env node
/**
 * FBA business tracker.
 *
 *   node scripts/fba.js init                      create the private CSV files
 *   node scripts/fba.js status [--date D]         verified profit vs. goal
 *   node scripts/fba.js plan [--cash N] [--add N] units and cash the goal takes
 *   node scripts/fba.js leads [--cash N]          score every lead in ops/leads.csv
 *   node scripts/fba.js deal --price N --cost N --inbound N --referral-pct N --fba-fee N
 *        --monthly-sales N --sellers N [--prep N] [--amazon-selling no] [--eligible yes] [--invoice yes]
 *   node scripts/fba.js max-cost --price N --referral-pct N --fba-fee N --inbound N [--cash N]
 *                                                 the most to pay for one unit
 *   node scripts/fba.js restock [--date D]        what to reorder, what is stuck
 */

const fs = require('fs');
const path = require('path');
const lib = require('./lib');

const ROOT = path.join(__dirname, '..');
const FILES = Object.freeze({
  sales: 'finance/sales.csv',
  expenses: 'finance/expenses.csv',
  inventory: 'finance/inventory.csv',
  leads: 'ops/leads.csv'
});

const usd = n => `${n < 0 ? '-' : ''}$${Math.abs(n).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
const yesNo = b => (b ? 'YES' : 'NO');

function parseArgs(argv) {
  const [command, ...rest] = argv;
  const flags = {};
  for (let i = 0; i < rest.length; i += 2) {
    const value = rest[i + 1];
    if (!rest[i].startsWith('--') || value === undefined || value.startsWith('--')) {
      throw new Error(`Expected "--name value", got "${rest.slice(i, i + 2).join(' ')}"`);
    }
    flags[rest[i].slice(2).replace(/-/g, '_')] = value;
  }
  return { command, flags };
}

function load(root, name) {
  const file = path.join(root, FILES[name]);
  if (!fs.existsSync(file)) throw new Error(`${FILES[name]} not found. Run: node scripts/fba.js init`);
  return lib.parseCsv(fs.readFileSync(file, 'utf8'), lib.HEADERS[name]);
}

function books(root) {
  const inventory = load(root, 'inventory');
  return { inventory, sales: lib.normalizeSales(load(root, 'sales'), inventory),
    expenses: lib.normalizeExpenses(load(root, 'expenses')) };
}

function init(root) {
  fs.mkdirSync(path.join(root, 'ops/inbox'), { recursive: true });
  fs.mkdirSync(path.join(root, 'finance'), { recursive: true });
  return Object.entries(FILES).map(([name, rel]) => {
    const file = path.join(root, rel);
    if (fs.existsSync(file)) return `kept     ${rel}`;
    fs.writeFileSync(file, `${lib.HEADERS[name].join(',')}\n`);
    return `created  ${rel}`;
  }).join('\n');
}

function status(root, config, date) {
  const { sales, expenses } = books(root);
  const s = lib.goalStatus(sales, expenses, date, config.goal);
  const m = s.month;
  return [
    `FBA STATUS as of ${date} (verified money only)`,
    `Week  ${s.week.from} to ${s.week.to}:  ${usd(s.week.net)} / ${usd(config.goal.weeklyNetTarget)}`,
    `Month ${m.from} to ${m.to}:  ${usd(m.net)} / ${usd(config.goal.monthlyNetTarget)}`,
    '',
    `This month: ${m.units} units, sales ${usd(m.gross)}`,
    `  Amazon fees ${usd(m.fees)} | product cost ${usd(m.cogs)} | refunds ${usd(m.refunds)} | ads ${usd(m.ads)} | expenses ${usd(m.expenses)}`,
    `Waiting to be verified (not counted): ${usd(m.pendingNet)}`,
    `Set aside for taxes (${config.taxReserveRate * 100}%, a guess, ask a tax pro): ${usd(Math.max(0, m.net) * config.taxReserveRate)}`,
    '',
    `GOAL MET THIS WEEK: ${yesNo(s.weekMet)}`,
    `GOAL MET THIS MONTH: ${yesNo(s.monthMet)}`
  ].join('\n');
}

function plan(root, config, cash, add) {
  const p = lib.goalPlan(books(root).sales, config);
  const head = `Using ${p.real ? 'YOUR REAL RESULTS' : 'ASSUMPTIONS (not your results yet)'}: profit ${usd(p.netPerUnit)} on a unit that costs ${usd(p.costPerUnit)}`;
  if (!p.reachable) return `${head}\nEach unit is losing money. Stop buying and fix that first; more volume makes it worse.`;
  const line = c => {
    const n = lib.monthsToGoal(c, p, config, add);
    return `  start with ${usd(c)}: ${n ? `about ${n} month${n === 1 ? '' : 's'}` : 'not within 5 years'}`;
  };
  const cashes = [...new Set([cash, 500, 1000, 2000])].sort((a, b) => a - b);
  return [
    head,
    `To net ${usd(config.goal.monthlyNetTarget)} a month after ${usd(config.monthlyOverhead)} overhead:`,
    `  ${p.unitsPerMonth} units a month (about ${p.unitsPerDay} a day)`,
    `  about ${usd(p.cashInStock)} tied up in stock (money comes back after ~${config.assumptions.cashCycleDays} days)`,
    '',
    `Months to reach it if ${config.reinvestRate * 100}% of profit buys more stock${add ? ` and you add ${usd(add)} a month` : ''}:`,
    ...cashes.map(line),
    'Add 1 to 2 months up front for account approval, the first shipment and the first payout.',
    'This is arithmetic, not a promise. It assumes you can find enough good products every month.'
  ].join('\n');
}

function showDeal(d) {
  const lines = [
    `${d.verdict}: ${d.name}`,
    `  profit ${usd(d.profit)} a unit | ROI ${(d.roi * 100).toFixed(0)}% | landed cost ${usd(d.landed)} | after a price drop ${usd(d.dropProfit)}`,
    `  your share about ${d.share} sales a month`
  ];
  if (d.verdict !== 'PASS ON IT') lines.push(`  test buy: up to ${d.testUnits} units (${usd(d.testCost)})`);
  d.fails.forEach(f => lines.push(`  x ${f}`));
  d.checks.forEach(c => lines.push(`  ? ${c}`));
  return lines.join('\n');
}

function leads(root, config, cash) {
  const rows = load(root, 'leads');
  if (!rows.length) return 'No leads yet. Add rows to ops/leads.csv.';
  const order = { BUY: 0, 'CHECK FIRST': 1, 'PASS ON IT': 2 };
  const scored = [];
  const broken = [];
  rows.forEach((r, i) => {
    try { scored.push(lib.evaluateDeal(r, config, cash)); } catch (err) { broken.push(`INCOMPLETE (row ${i + 2}): ${err.message}`); }
  });
  scored.sort((a, b) => order[a.verdict] - order[b.verdict] || b.roi - a.roi);
  return [...scored.map(showDeal), ...broken].join('\n\n');
}

function restock(root, config, date) {
  const { inventory, sales } = books(root);
  const rows = lib.restock(inventory, sales, config, date);
  if (!rows.length) return 'No active products in finance/inventory.csv.';
  const lines = rows.map(r => {
    const cover = r.cover === Infinity ? 'no sales yet' : `${Math.round(r.cover)} days left`;
    const buy = r.units ? ` -> buy ${r.units} (${usd(r.cost)})` : '';
    return `${r.action.padEnd(9)} ${r.sku}  ${r.stock} in stock, ${r.perDay}/day, ${cover}, ${usd(r.tiedUp)} tied up${buy}`;
  });
  const total = rows.reduce((t, r) => t + r.cost, 0);
  return [...lines, '', `Cash tied up in stock: ${usd(rows.reduce((t, r) => t + r.tiedUp, 0))} | Cash to reorder: ${usd(total)}`,
    'Re-run "deal" with today\'s price before any reorder. A SKU that was out of stock sells faster than shown.'].join('\n');
}

function run(argv, root = ROOT, today = new Date().toISOString().slice(0, 10)) {
  const { command, flags } = parseArgs(argv);
  const config = JSON.parse(fs.readFileSync(path.join(ROOT, 'fba.config.json'), 'utf8'));
  const date = flags.date || today;
  lib.parseDate(date, '--date');
  const cash = flags.cash === undefined ? config.startingCash : lib.num(flags.cash, '--cash');
  switch (command) {
    case 'init': return init(root);
    case 'status': return status(root, config, date);
    case 'plan': return plan(root, config, cash, flags.add === undefined ? 0 : lib.num(flags.add, '--add'));
    case 'leads': return leads(root, config, cash);
    case 'deal': return showDeal(lib.evaluateDeal(flags, config, cash));
    case 'max-cost': {
      const most = lib.maxCost(flags, config, cash);
      return most > 0 ? `Pay at most ${usd(most)} for one unit` : 'No price works. Skip it.';
    }
    case 'restock': return restock(root, config, date);
    default: throw new Error('Commands: init, status, plan, leads, deal, max-cost, restock');
  }
}

if (require.main === module) {
  try {
    console.log(run(process.argv.slice(2)));
  } catch (err) {
    console.error(`Error: ${err.message}`);
    process.exit(1);
  }
}

module.exports = { run, parseArgs };
