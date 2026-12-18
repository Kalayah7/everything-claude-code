/**
 * Tests for examples/financial-advisor/scripts (planning engine, report, CLI)
 *
 * Run with: node tests/advisor/advisor.test.js
 */

const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');

const lib = require('../../examples/financial-advisor/scripts/lib');
const { renderPlan, renderCheckin } = require('../../examples/financial-advisor/scripts/render');
const cli = require('../../examples/financial-advisor/scripts/advisor');

const EXAMPLE = JSON.parse(fs.readFileSync(
  path.join(__dirname, '../../examples/financial-advisor/profile.example.json'), 'utf8'
));

function profile(overrides = {}) {
  return {
    asOf: '2027-01-01',
    household: { age: 30, dependents: 0, earners: 1, incomeStability: 'stable' },
    income: { monthlyGross: 5000, monthlyNet: 4000 },
    expenses: { essential: 2000, discretionary: 500 },
    debts: [],
    assets: { emergencyCash: 0, retirement: 0, taxable: 0 },
    retirement: { employerMatchPercent: 0, currentContributionPercent: 0 },
    goals: [],
    preferences: { expectedReturn: 0.05 },
    ...overrides
  };
}

function test(name, fn) {
  try {
    fn();
    console.log(`  ✓ ${name}`);
    return true;
  } catch (err) {
    console.log(`  ✗ ${name}`);
    console.log(`    Error: ${err.message}`);
    return false;
  }
}

function runTests() {
  console.log('\n=== Testing financial advisor ===\n');
  let passed = 0;
  let failed = 0;
  const t = (name, fn) => (test(name, fn) ? passed++ : failed++);

  console.log('Dates:');
  t('addMonths rolls over years', () => {
    assert.strictEqual(lib.addMonths('2026-12-18', 1), '2027-01');
    assert.strictEqual(lib.addMonths('2026-01-01', 0), '2026-01');
    assert.strictEqual(lib.addMonths('2026-11-01', 14), '2028-01');
  });
  t('monthsBetween counts whole months', () => {
    assert.strictEqual(lib.monthsBetween('2026-12-18', '2027-06-01'), 6);
    assert.strictEqual(lib.monthsBetween('2027-06', '2027-01'), -5);
  });

  console.log('\nValidation:');
  t('rejects APR given as a percent', () => {
    assert.throws(() => lib.normalizeProfile(profile({ debts: [{ name: 'Card', balance: 100, apr: 24.99, minPayment: 25 }] })), /apr/);
  });
  t('rejects unknown debt strategy', () => {
    assert.throws(() => lib.normalizeProfile(profile({ preferences: { debtStrategy: 'yolo' } })), /debtStrategy/);
  });
  t('requires monthly net income', () => {
    assert.throws(() => lib.normalizeProfile(profile({ income: {} })), /monthlyNet/);
  });
  t('does not mutate the input profile', () => {
    const input = profile({ debts: [{ name: 'Card', balance: 1000, apr: 0.2, minPayment: 50 }] });
    const before = JSON.stringify(input);
    lib.buildPlan(input);
    assert.strictEqual(JSON.stringify(input), before);
  });

  console.log('\nMath helpers:');
  t('requiredMonthly with no growth divides evenly', () => {
    assert.strictEqual(lib.requiredMonthly(12000, 0, 12), 1000);
    assert.strictEqual(lib.requiredMonthly(1000, 1000, 12), 0);
  });
  t('requiredMonthly with growth needs less than no growth', () => {
    assert.ok(lib.requiredMonthly(100000, 0, 120, 0.05) < 10000 / 12 * 10);
  });
  t('monthsToGoal and requiredMonthly agree', () => {
    const monthly = lib.requiredMonthly(20000, 2000, 36, 0.04);
    assert.strictEqual(lib.monthsToGoal(20000, 2000, monthly + 0.01, 0.04), 36);
  });
  t('monthsToGoal returns null when unreachable', () => {
    assert.strictEqual(lib.monthsToGoal(1e9, 0, 1, 0), null);
  });
  t('futureValue of zero rate is balance plus contributions', () => {
    assert.strictEqual(lib.futureValue(100, 10, 0, 12), 220);
  });

  console.log('\nDebt payoff:');
  const debts = [
    { name: 'Small low', balance: 500, apr: 0.05, minPayment: 25 },
    { name: 'Big high', balance: 5000, apr: 0.25, minPayment: 150 }
  ];
  t('avalanche pays highest APR first and saves interest', () => {
    const av = lib.debtPayoff(debts, 200, 'avalanche');
    const sb = lib.debtPayoff(debts, 200, 'snowball');
    assert.strictEqual(sb.order[0].name, 'Small low');
    assert.ok(av.totalInterest < sb.totalInterest, `${av.totalInterest} < ${sb.totalInterest}`);
    assert.ok(av.finished && sb.finished);
  });
  t('a payment below the interest never finishes', () => {
    const r = lib.debtPayoff([{ name: 'X', balance: 10000, apr: 0.3, minPayment: 100 }], 0, 'avalanche', 120);
    assert.strictEqual(r.finished, false);
    assert.strictEqual(r.months, null);
  });

  console.log('\nHealth check:');
  t('flags a monthly deficit', () => {
    const h = lib.healthCheck(lib.normalizeProfile(profile({ expenses: { essential: 3500, discretionary: 800 } })));
    assert.ok(h.surplus < 0);
    assert.ok(h.flags.some((f) => f.level === 'critical'));
  });
  t('flags a minimum payment that does not cover interest', () => {
    const h = lib.healthCheck(lib.normalizeProfile(profile({ debts: [{ name: 'Card', balance: 10000, apr: 0.3, minPayment: 100 }] })));
    assert.ok(h.flags.some((f) => /never shrinks/.test(f.text)));
  });
  t('flags an unclaimed employer match', () => {
    const h = lib.healthCheck(lib.normalizeProfile(profile({ retirement: { employerMatchPercent: 0.05, currentContributionPercent: 0.02 } })));
    assert.ok(h.flags.some((f) => /match/.test(f.text)));
  });
  t('variable income needs a 6-month emergency fund', () => {
    const p = lib.normalizeProfile(profile({ household: { incomeStability: 'variable' } }));
    assert.strictEqual(lib.emergencyMonths(p), 6);
    assert.strictEqual(lib.emergencyMonths(lib.normalizeProfile(profile())), 3);
  });

  console.log('\nPlan:');
  t('deficit plan stops before allocating', () => {
    const plan = lib.buildPlan(profile({ expenses: { essential: 3500, discretionary: 800 } }));
    assert.strictEqual(plan.status, 'deficit');
    assert.strictEqual(plan.monthlyGap, 300);
    assert.match(renderPlan(plan), /close the monthly gap/);
  });
  t('starter emergency fund comes before debt', () => {
    const plan = lib.buildPlan(profile({ debts: [{ name: 'Card', balance: 3000, apr: 0.22, minPayment: 90 }] }));
    assert.ok(plan.firstMonth.starterEmergency > 0);
    assert.strictEqual(plan.firstMonth.highInterestDebt, 0);
  });
  t('milestones follow the order of operations', () => {
    const plan = lib.buildPlan(EXAMPLE);
    const at = (re) => plan.milestones.find((m) => re.test(m.text)).month;
    assert.ok(at(/Starter emergency/) <= at(/employer match/));
    assert.ok(at(/employer match/) <= at(/Credit card paid off/));
    assert.ok(at(/Credit card paid off/) <= at(/Full emergency fund/));
    assert.ok(plan.milestones.some((m) => m.text === 'Debt-free'));
  });
  t('goal with enough surplus is on track', () => {
    const plan = lib.buildPlan(profile({
      assets: { emergencyCash: 20000, retirement: 0, taxable: 0 },
      goals: [{ name: 'Car', target: 6000, saved: 0, targetDate: '2028-01-01' }]
    }));
    const g = plan.goals[0];
    assert.strictEqual(g.onTrack, true, JSON.stringify(g));
  });
  t('goal behind schedule reports the monthly amount needed', () => {
    const plan = lib.buildPlan(EXAMPLE);
    const g = plan.goals.find((x) => x.name === 'Vacation');
    assert.strictEqual(g.onTrack, false);
    assert.ok(g.requiredMonthlyFromToday > 0);
  });
  t('every dollar of surplus is allocated in month one', () => {
    const plan = lib.buildPlan(profile({ assets: { emergencyCash: 50000, retirement: 0, taxable: 0 } }));
    const a = plan.firstMonth;
    const total = a.debtMinimums + a.starterEmergency + a.employerMatch + a.highInterestDebt + a.fullEmergency
      + Object.values(a.goals).reduce((x, y) => x + y, 0) + a.retirementExtra + a.extraDebt + a.goalsExtra + a.investing;
    assert.ok(Math.abs(total - 1500) < 0.05, `allocated ${total}`);
  });
  t('report includes the disclaimer and key sections', () => {
    const md = renderPlan(lib.buildPlan(EXAMPLE));
    for (const s of ['What to do this month', 'milestone timeline', 'Your goals', 'Debt payoff options', 'Retirement outlook', 'not tax, legal']) {
      assert.ok(md.includes(s), `missing ${s}`);
    }
  });

  console.log('\nCheck-ins:');
  t('compare check-ins reports debt paid and net worth change', () => {
    const a = lib.snapshot(profile({ asOf: '2027-01-01', debts: [{ name: 'Card', balance: 3000, apr: 0.2, minPayment: 90 }] }));
    const b = lib.snapshot(profile({ asOf: '2027-02-01', debts: [{ name: 'Card', balance: 2500, apr: 0.2, minPayment: 90 }] }));
    const cmp = lib.compareCheckins(a, b);
    assert.strictEqual(cmp.debtPaidDown, 500);
    assert.strictEqual(cmp.netWorthChange, 500);
    assert.match(renderCheckin(cmp), /Net worth/);
  });

  console.log('\nCLI:');
  t('init, plan, and checkin work in a temp folder', () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'advisor-'));
    let out = '';
    const write = (s) => { out += s; };
    assert.strictEqual(cli.run(['init'], { root: dir, write }), 0);
    assert.ok(fs.existsSync(path.join(dir, 'my-profile.json')));
    assert.strictEqual(cli.run(['init'], { root: dir, write }), 1);
    assert.strictEqual(cli.run(['plan', '--out', 'plans/plan.md'], { root: dir, write }), 0);
    assert.ok(fs.readFileSync(path.join(dir, 'plans/plan.md'), 'utf8').includes('Your financial plan'));
    assert.strictEqual(cli.run(['checkin'], { root: dir, write }), 0);
    assert.strictEqual(JSON.parse(fs.readFileSync(path.join(dir, 'checkins.json'), 'utf8')).length, 1);
    fs.rmSync(dir, { recursive: true, force: true });
  });
  t('missing profile gives a helpful error', () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'advisor-'));
    assert.throws(() => cli.run(['plan'], { root: dir, write: () => {} }), /advisor\.js init/);
    fs.rmSync(dir, { recursive: true, force: true });
  });
  t('goal command computes the monthly amount', () => {
    let out = '';
    cli.run(['goal', '--target', '12000', '--months', '12'], { write: (s) => { out += s; } });
    assert.match(out, /\$1,000\/month/);
  });

  console.log(`\nPassed: ${passed}`);
  console.log(`Failed: ${failed}`);
  return failed === 0;
}

process.exit(runTests() ? 0 : 1);
