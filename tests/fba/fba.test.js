/**
 * Tests for examples/fba-business/scripts and the fba-* team files
 *
 * Run with: node tests/fba/fba.test.js
 */

const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');

const REPO = path.join(__dirname, '../..');
const lib = require('../../examples/fba-business/scripts/lib');
const cli = require('../../examples/fba-business/scripts/fba');
const CONFIG = JSON.parse(fs.readFileSync(path.join(REPO, 'examples/fba-business/fba.config.json'), 'utf8'));

const INVENTORY = [{ sku: 'A', landed_cost: '10', on_hand: '5', inbound: '', lead_days: '', status: '' }];
const sale = o => ({ date: '2026-12-23', sku: 'A', units: '1', gross: '25', amazon_fees: '9', refunds: '', ad_spend: '', cogs: '', verified: 'yes', ...o });
const LEAD = Object.freeze({ name: 'Widget', price: '30', cost: '9', inbound: '1', prep: '', referral_pct: '15', fba_fee: '5',
  monthly_sales: '200', sellers: '4', amazon_selling: 'no', eligible: 'yes', invoice: 'yes' });
const deal = (o, cash) => lib.evaluateDeal({ ...LEAD, ...o }, CONFIG, cash);

let passed = 0;
let failed = 0;
function t(name, fn) {
  try { fn(); console.log(`  ✓ ${name}`); passed++; }
  catch (err) { console.log(`  ✗ ${name}\n    Error: ${err.message}`); failed++; }
}

console.log('\n=== Testing fba-business ===\n');

t('CSV: quotes, CRLF, missing columns and extra columns', () => {
  assert.deepStrictEqual(lib.parseCsv('a,b\r\n"x, ""y""",2\r\n\r\n', ['a', 'b']), [{ a: 'x, "y"', b: '2' }]);
  assert.throws(() => lib.parseCsv('a\n1\n', ['b']), /missing columns: b/);
  assert.throws(() => lib.parseCsv('a\n1,2\n'), /too many columns/);
});
t('weeks run Monday to Sunday and cross years; months end correctly', () => {
  assert.deepStrictEqual(lib.weekOf('2027-01-03'), { from: '2026-12-28', to: '2027-01-03' });
  assert.deepStrictEqual(lib.weekOf('2026-12-28'), { from: '2026-12-28', to: '2027-01-03' });
  assert.strictEqual(lib.monthOf('2028-02-10').to, '2028-02-29');
  assert.throws(() => lib.parseDate('2026-02-30'), /real date/);
});
t('net profit subtracts fees, refunds, ads and product cost', () => {
  const [r] = lib.normalizeSales([sale({ units: '2', gross: '$1,050', refunds: '5', ad_spend: '1' })], INVENTORY);
  assert.strictEqual(r.cogs, 20);
  assert.strictEqual(r.net, 1050 - 9 - 5 - 1 - 20);
});
t('a sale with no known cost is an error, not free profit', () => {
  assert.throws(() => lib.normalizeSales([sale({ sku: 'Z' })], INVENTORY), /no cost for SKU "Z"/);
  assert.throws(() => lib.normalizeSales([sale({ amazon_fees: '' })], INVENTORY), /amazon_fees/);
});
t('stock purchases are refused as expenses', () => {
  assert.throws(() => lib.normalizeExpenses([{ date: '2026-12-01', category: 'Inventory', amount: '50' }]), /cogs/);
});
t('only verified money counts and either target meets the goal', () => {
  const goal = CONFIG.goal;
  const make = (gross, verified, date = '2026-12-23') => lib.normalizeSales([sale({ gross, amazon_fees: '0', cogs: '0', verified, date })], INVENTORY);
  const pending = lib.goalStatus(make('5000', 'no'), [], '2026-12-24', goal);
  assert.strictEqual(pending.met, false);
  assert.strictEqual(pending.month.pendingNet, 5000);
  const week = lib.goalStatus(make('300', 'yes'), [], '2026-12-24', goal);
  assert.deepStrictEqual([week.weekMet, week.monthMet, week.met], [true, false, true]);
  const month = lib.goalStatus(make('1000', 'yes', '2026-12-02'), [], '2026-12-24', goal);
  assert.deepStrictEqual([month.weekMet, month.monthMet, month.met], [false, true, true]);
  assert.strictEqual(lib.goalStatus(make('300', 'yes'), [{ date: '2026-12-22', amount: 1 }], '2026-12-24', goal).met, false);
});
t('deal math includes surcharge, returns and landed cost', () => {
  const d = deal({}, 500);
  assert.strictEqual(d.profit, lib.round2(30 - 4.5 - 5.175 - 0.99 - 0.9 - 10));
  assert.strictEqual(d.verdict, 'BUY');
  assert.strictEqual(d.testUnits, 10);
});
t('deal gates: eligibility, Amazon, thin profit, slow, cash', () => {
  assert.strictEqual(deal({ eligible: '' }).verdict, 'CHECK FIRST');
  assert.strictEqual(deal({ invoice: 'no' }).verdict, 'CHECK FIRST');
  assert.strictEqual(deal({ eligible: 'no' }).verdict, 'PASS ON IT');
  assert.strictEqual(deal({ amazon_selling: 'yes' }).verdict, 'PASS ON IT');
  assert.strictEqual(deal({ cost: '17' }).verdict, 'PASS ON IT');
  assert.strictEqual(deal({ monthly_sales: '10' }).verdict, 'PASS ON IT');
  assert.strictEqual(deal({}, 9).verdict, 'PASS ON IT');
  assert.strictEqual(deal({}, 200).testUnits, 4);
});
t('starter cash: one test may use it all, but needs a higher return', () => {
  assert.deepStrictEqual([deal({}, 30).verdict, deal({}, 30).testUnits], ['BUY', 3]);
  const thin = { cost: '12' };
  assert.strictEqual(deal(thin, 30).verdict, 'PASS ON IT');
  assert.strictEqual(deal(thin, 1000).verdict, 'BUY');
});
t('max cost is the exact edge of a BUY', () => {
  for (const [price, cash] of [['15', 30], ['30', 30], ['30', 1000]]) {
    const most = lib.maxCost({ ...LEAD, price }, CONFIG, cash);
    assert.strictEqual(deal({ price, cost: String(most) }, cash).verdict, 'BUY');
    assert.strictEqual(deal({ price, cost: String(most + 0.02) }, cash).verdict, 'PASS ON IT');
  }
  assert.strictEqual(lib.maxCost({ ...LEAD, price: '9' }, CONFIG, 30), 0);
});
t('deal refuses missing fees and 0.15 written for 15%', () => {
  assert.throws(() => deal({ fba_fee: '' }), /fba_fee/);
  assert.throws(() => deal({ inbound: '' }), /inbound/);
  assert.throws(() => deal({ referral_pct: '0.15' }), /write 15 for 15%/);
});
t('restock: reorder, slow, no sales, dropped', () => {
  const inv = (on_hand, status = '') => [{ ...INVENTORY[0], on_hand, status }];
  const sales = lib.normalizeSales([sale({ date: '2026-11-01', units: '1' }), sale({ units: '30' })], INVENTORY);
  const [r] = lib.restock(inv('5'), sales, CONFIG, '2026-12-24');
  assert.deepStrictEqual([r.perDay, r.action, r.units, r.cost], [1, 'REORDER', 61, 610]);
  assert.strictEqual(lib.restock(inv('200'), sales, CONFIG, '2026-12-24')[0].action, 'SLOW');
  assert.strictEqual(lib.restock(inv('5'), [], CONFIG, '2026-12-24')[0].action, 'NO SALES');
  assert.strictEqual(lib.restock(inv('5', 'dropped'), sales, CONFIG, '2026-12-24').length, 0);
});
t('plan uses assumptions, then real rates, and flags losses', () => {
  const p = lib.goalPlan([], CONFIG);
  assert.deepStrictEqual([p.real, p.unitsPerMonth, p.cashInStock], [false, 265, 3975]);
  const loss = lib.normalizeSales([sale({ units: '30', gross: '100' })], INVENTORY);
  assert.deepStrictEqual([lib.goalPlan(loss, CONFIG).real, lib.goalPlan(loss, CONFIG).reachable], [true, false]);
  assert.strictEqual(lib.monthsToGoal(4000, p, CONFIG), 1);
  assert.ok(lib.monthsToGoal(1000, p, { ...CONFIG, reinvestRate: 1 }) < lib.monthsToGoal(1000, p, CONFIG));
  assert.ok(lib.monthsToGoal(1000, p, CONFIG) > lib.monthsToGoal(1000, p, CONFIG, 300));
  assert.strictEqual(lib.monthsToGoal(0, p, CONFIG), null);
});
t('CLI: init keeps existing files; every report runs', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'fba-'));
  try {
    assert.throws(() => cli.run(['status'], dir), /init/);
    cli.run(['init'], dir);
    fs.appendFileSync(path.join(dir, 'finance/inventory.csv'), 'A,B0,Widget,10,5,,,\n');
    fs.appendFileSync(path.join(dir, 'finance/sales.csv'), '2026-12-23,A,1,325,5,,,,yes,\n');
    fs.appendFileSync(path.join(dir, 'ops/leads.csv'), 'No fee,B1,30,9,1,,15,,200,4,no,yes,yes,,\nGood,B2,30,9,1,,15,5,200,4,no,yes,yes,,\n');
    assert.match(cli.run(['init'], dir), /kept {5}finance\/sales.csv/);
    assert.match(cli.run(['status', '--date', '2026-12-24'], dir), /GOAL MET THIS WEEK: YES\nGOAL MET THIS MONTH: NO/);
    assert.match(cli.run(['leads'], dir), /^BUY: Good[\s\S]*INCOMPLETE \(row 2\)/);
    assert.match(cli.run(['plan'], dir), /ASSUMPTIONS/);
    assert.match(cli.run(['restock', '--date', '2026-12-24'], dir), /REORDER|OK/);
    assert.throws(() => cli.run(['deal', '--price'], dir), /Expected/);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
t('every agent named in /fba exists, and every fba agent is in /fba', () => {
  const command = fs.readFileSync(path.join(REPO, 'commands/fba.md'), 'utf8');
  const named = new Set(command.match(/fba-[a-z]+(?:-[a-z]+)*/g).filter(n => !['fba-business', 'fba-operations'].includes(n)));
  const files = fs.readdirSync(path.join(REPO, 'agents')).filter(f => f.startsWith('fba-')).map(f => f.replace('.md', ''));
  assert.deepStrictEqual([...named].sort(), files.sort());
  files.forEach(f => assert.match(fs.readFileSync(path.join(REPO, `agents/${f}.md`), 'utf8'), new RegExp(`^---\\nname: ${f}\\ndescription: .+\\ntools: .+\\nmodel: (opus|sonnet)\\n---\\n`)));
});

console.log(`\nPassed: ${passed}\nFailed: ${failed}\n`);
process.exit(failed ? 1 : 0);
