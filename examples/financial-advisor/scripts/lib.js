/**
 * Financial advisor planning engine.
 *
 * Pure functions: no file or network access. Inputs are never mutated.
 * Turns a household profile into a month-by-month plan that follows a standard
 * order of operations:
 *
 *   1. Starter emergency fund (1 month of essentials + debt minimums)
 *   2. Capture the full employer retirement match
 *   3. Pay off high-interest debt (avalanche or snowball)
 *   4. Full emergency fund (3 or 6 months)
 *   5. Fund dated goals at the pace their deadlines need
 *   6. Retirement saving up to 15% of gross income (including the match)
 *   7. Extra payments on debt that costs more than the expected return
 *   8. Extra toward goals, then taxable investing
 */

const path = require('path');
const fs = require('fs');

const DEFAULT_CONFIG = JSON.parse(
  fs.readFileSync(path.join(__dirname, '..', 'advisor.config.json'), 'utf8')
);

const EPS = 0.005;

function round2(n) {
  return Math.round(n * 100) / 100;
}

function sum(values) {
  return values.reduce((a, b) => a + b, 0);
}

// ---------- dates ----------

function parseDate(iso, field) {
  if (typeof iso !== 'string' || !/^\d{4}-\d{2}(-\d{2})?$/.test(iso)) {
    throw new Error(`${field} must be a date like 2027-06-01 (got ${JSON.stringify(iso)})`);
  }
  const [y, m] = iso.split('-').map(Number);
  if (m < 1 || m > 12) throw new Error(`${field} has an invalid month: ${iso}`);
  return { y, m };
}

/** Month label (YYYY-MM) that is `n` months after `asOf`. */
function addMonths(asOf, n) {
  const { y, m } = parseDate(asOf, 'asOf');
  const idx = y * 12 + (m - 1) + n;
  const yy = Math.floor(idx / 12);
  const mm = (idx % 12) + 1;
  return `${yy}-${String(mm).padStart(2, '0')}`;
}

/** Whole months from `from` to `to` (can be negative). */
function monthsBetween(from, to) {
  const a = parseDate(from, 'from');
  const b = parseDate(to, 'to');
  return (b.y * 12 + b.m) - (a.y * 12 + a.m);
}

// ---------- validation ----------

function num(value, field, { min = 0, max = Infinity, fallback } = {}) {
  const v = value === undefined || value === null ? fallback : value;
  if (typeof v !== 'number' || !Number.isFinite(v)) {
    throw new Error(`${field} must be a number (got ${JSON.stringify(value)})`);
  }
  if (v < min || v > max) throw new Error(`${field} must be between ${min} and ${max} (got ${v})`);
  return v;
}

/** Validate a profile and fill defaults. Returns a new frozen object. */
function normalizeProfile(profile, config = DEFAULT_CONFIG) {
  if (!profile || typeof profile !== 'object') throw new Error('profile must be an object');
  const d = config.defaults;
  const h = profile.household || {};
  const inc = profile.income || {};
  const exp = profile.expenses || {};
  const a = profile.assets || {};
  const r = profile.retirement || {};
  const pref = profile.preferences || {};

  const asOf = profile.asOf || new Date().toISOString().slice(0, 10);
  parseDate(asOf, 'asOf');

  const strategy = pref.debtStrategy || d.debtStrategy;
  if (!['avalanche', 'snowball'].includes(strategy)) {
    throw new Error('preferences.debtStrategy must be "avalanche" or "snowball"');
  }
  const stability = h.incomeStability || 'stable';
  if (!['stable', 'variable'].includes(stability)) {
    throw new Error('household.incomeStability must be "stable" or "variable"');
  }

  const debts = (profile.debts || []).map((x, i) => {
    const name = x.name || `Debt ${i + 1}`;
    return Object.freeze({
      name,
      balance: num(x.balance, `debts[${name}].balance`),
      apr: num(x.apr, `debts[${name}].apr (use 0.2499 for 24.99%)`, { max: 1 }),
      minPayment: num(x.minPayment, `debts[${name}].minPayment`)
    });
  });

  const goals = (profile.goals || []).map((g, i) => {
    const name = g.name || `Goal ${i + 1}`;
    if (g.targetDate !== undefined) parseDate(g.targetDate, `goals[${name}].targetDate`);
    return Object.freeze({
      name,
      target: num(g.target, `goals[${name}].target`),
      saved: num(g.saved, `goals[${name}].saved`, { fallback: 0 }),
      targetDate: g.targetDate || null,
      priority: num(g.priority, `goals[${name}].priority`, { fallback: i + 1 })
    });
  });

  return Object.freeze({
    asOf,
    household: Object.freeze({
      age: num(h.age, 'household.age', { min: 14, max: 110, fallback: 30 }),
      dependents: num(h.dependents, 'household.dependents', { fallback: 0 }),
      earners: num(h.earners, 'household.earners', { min: 1, fallback: 1 }),
      incomeStability: stability
    }),
    income: (() => {
      const monthlyNet = num(inc.monthlyNet, 'income.monthlyNet');
      return Object.freeze({
        monthlyGross: num(inc.monthlyGross, 'income.monthlyGross', { fallback: monthlyNet }),
        monthlyNet
      });
    })(),
    expenses: Object.freeze({
      essential: num(exp.essential, 'expenses.essential'),
      discretionary: num(exp.discretionary, 'expenses.discretionary', { fallback: 0 })
    }),
    debts: Object.freeze(debts),
    assets: Object.freeze({
      emergencyCash: num(a.emergencyCash, 'assets.emergencyCash', { fallback: 0 }),
      retirement: num(a.retirement, 'assets.retirement', { fallback: 0 }),
      taxable: num(a.taxable, 'assets.taxable', { fallback: 0 })
    }),
    retirement: Object.freeze({
      employerMatchPercent: num(r.employerMatchPercent, 'retirement.employerMatchPercent', { max: 1, fallback: 0 }),
      currentContributionPercent: num(r.currentContributionPercent, 'retirement.currentContributionPercent', { max: 1, fallback: 0 }),
      hsaEligible: Boolean(r.hsaEligible)
    }),
    goals: Object.freeze(goals),
    preferences: Object.freeze({
      debtStrategy: strategy,
      expectedReturn: num(pref.expectedReturn, 'preferences.expectedReturn', { min: -0.5, max: 0.5, fallback: d.expectedReturn }),
      cashYield: num(pref.cashYield, 'preferences.cashYield', { max: 0.5, fallback: d.cashYield }),
      retirementAge: num(pref.retirementAge, 'preferences.retirementAge', { min: 30, max: 100, fallback: d.retirementAge })
    })
  });
}

// ---------- building blocks ----------

function emergencyMonths(p, config = DEFAULT_CONFIG) {
  const t = config.thresholds;
  const fragile = p.household.incomeStability === 'variable'
    || (p.household.earners === 1 && p.household.dependents > 0);
  return fragile ? t.emergencyMonthsVariable : t.emergencyMonthsStable;
}

/** Order debts for extra payments. Avalanche = highest APR first, snowball = smallest balance first. */
function orderDebts(debts, strategy) {
  const copy = debts.slice();
  if (strategy === 'snowball') {
    return copy.sort((a, b) => a.balance - b.balance || b.apr - a.apr);
  }
  return copy.sort((a, b) => b.apr - a.apr || a.balance - b.balance);
}

/**
 * Standalone debt payoff simulation with rollover: the total monthly budget
 * (all minimums + extra) stays fixed, so a paid-off debt's minimum moves to the next target.
 */
function debtPayoff(debts, extraMonthly, strategy = 'avalanche', maxMonths = 600) {
  const state = debts.map((d) => ({ ...d }));
  const budget = sum(state.map((d) => d.minPayment)) + extraMonthly;
  const paidOff = [];
  let totalInterest = 0;
  let month = 0;

  while (state.some((d) => d.balance > EPS) && month < maxMonths) {
    month += 1;
    let cash = budget;
    for (const d of state) {
      if (d.balance <= EPS) continue;
      const interest = d.balance * d.apr / 12;
      d.balance += interest;
      totalInterest += interest;
      const pay = Math.min(d.minPayment, d.balance, cash);
      d.balance -= pay;
      cash -= pay;
    }
    for (const d of orderDebts(state.filter((x) => x.balance > EPS), strategy)) {
      if (cash <= EPS) break;
      const pay = Math.min(cash, d.balance);
      d.balance -= pay;
      cash -= pay;
    }
    for (const d of state) {
      if (d.balance <= EPS && !paidOff.some((x) => x.name === d.name)) {
        d.balance = 0;
        paidOff.push({ name: d.name, month });
      }
    }
  }

  const finished = state.every((d) => d.balance <= EPS);
  return Object.freeze({
    strategy,
    monthlyBudget: round2(budget),
    finished,
    months: finished ? month : null,
    totalInterest: round2(totalInterest),
    order: Object.freeze(paidOff)
  });
}

/** Months to reach `target` from `saved` contributing `monthly` at `annualRate`. null if never. */
function monthsToGoal(target, saved, monthly, annualRate = 0, maxMonths = 600) {
  if (saved >= target) return 0;
  const i = annualRate / 12;
  let bal = saved;
  for (let m = 1; m <= maxMonths; m += 1) {
    bal = bal * (1 + i) + monthly;
    if (bal >= target - EPS) return m;
  }
  return null;
}

/** Monthly contribution needed to reach `target` in `months` at `annualRate`. */
function requiredMonthly(target, saved, months, annualRate = 0) {
  if (saved >= target) return 0;
  if (months <= 0) return round2(target - saved);
  const i = annualRate / 12;
  if (i === 0) return round2((target - saved) / months);
  const growth = Math.pow(1 + i, months);
  return round2((target - saved * growth) * i / (growth - 1));
}

function futureValue(balance, monthly, annualRate, months) {
  const i = annualRate / 12;
  if (months <= 0) return balance;
  if (i === 0) return balance + monthly * months;
  const g = Math.pow(1 + i, months);
  return balance * g + monthly * (g - 1) / i;
}

// ---------- health check ----------

function healthCheck(p, config = DEFAULT_CONFIG) {
  const t = config.thresholds;
  const mins = sum(p.debts.map((d) => d.minPayment));
  const gross = p.income.monthlyGross;
  const net = p.income.monthlyNet;
  const surplus = net - p.expenses.essential - p.expenses.discretionary - mins;
  const debtTotal = sum(p.debts.map((d) => d.balance));
  const goalSaved = sum(p.goals.map((g) => g.saved));
  const netWorth = p.assets.emergencyCash + p.assets.retirement + p.assets.taxable + goalSaved - debtTotal;
  const essentialsWithMins = p.expenses.essential + mins;
  const flags = [];

  if (surplus < 0) {
    flags.push({ level: 'critical', text: `Spending is ${fmt(-surplus)}/month more than take-home pay. Closing this gap comes before everything else.` });
  }
  for (const d of p.debts) {
    const interest = d.balance * d.apr / 12;
    if (d.balance > 0 && d.minPayment <= interest + EPS) {
      flags.push({ level: 'critical', text: `${d.name}: the minimum payment (${fmt(d.minPayment)}) does not cover the monthly interest (${fmt(interest)}), so the balance never shrinks.` });
    }
  }
  const dti = gross > 0 ? mins / gross : 0;
  if (dti > t.debtToIncomeWarn) {
    flags.push({ level: 'warning', text: `Debt payments are ${pct(dti)} of gross income (lenders start to worry above ${pct(t.debtToIncomeWarn)}).` });
  }
  const matchGap = Math.max(0, p.retirement.employerMatchPercent - p.retirement.currentContributionPercent);
  if (matchGap > 0) {
    flags.push({ level: 'warning', text: `You are leaving ${fmt(matchGap * gross * 12)}/year of employer match unclaimed.` });
  }
  const efCovered = essentialsWithMins > 0 ? p.assets.emergencyCash / essentialsWithMins : 0;
  if (efCovered < 1) {
    flags.push({ level: 'warning', text: `Emergency cash covers ${efCovered.toFixed(1)} months of essentials. One surprise bill could become new debt.` });
  }
  const highApr = p.debts.filter((d) => d.balance > 0 && d.apr >= t.highInterestApr);
  if (highApr.length > 0) {
    flags.push({ level: 'info', text: `${highApr.length} high-interest debt(s) (${pct(t.highInterestApr)}+ APR): ${highApr.map((d) => d.name).join(', ')}.` });
  }
  const savingsRate = net > 0 ? Math.max(0, surplus) / net : 0;

  return Object.freeze({
    monthlyNet: round2(net),
    monthlyGross: round2(gross),
    essential: round2(p.expenses.essential),
    discretionary: round2(p.expenses.discretionary),
    debtMinimums: round2(mins),
    surplus: round2(surplus),
    savingsRate: round2(savingsRate),
    debtToIncome: round2(dti),
    debtTotal: round2(debtTotal),
    netWorth: round2(netWorth),
    emergencyMonthsCovered: round2(efCovered),
    needsWantsSavings: Object.freeze({
      needs: net > 0 ? round2(essentialsWithMins / net) : 0,
      wants: net > 0 ? round2(p.expenses.discretionary / net) : 0,
      savings: round2(savingsRate)
    }),
    flags: Object.freeze(flags)
  });
}

// ---------- full plan ----------

function buildPlan(profile, config = DEFAULT_CONFIG) {
  const p = normalizeProfile(profile, config);
  const t = config.thresholds;
  const health = healthCheck(p, config);
  const net = p.income.monthlyNet;
  const gross = p.income.monthlyGross;
  const base = net - p.expenses.essential - p.expenses.discretionary;
  const minsTotal = sum(p.debts.map((d) => d.minPayment));
  const essentialsWithMins = p.expenses.essential + minsTotal;
  const starterTarget = essentialsWithMins * t.starterEmergencyMonths;
  const efMonths = emergencyMonths(p, config);
  const fullTarget = essentialsWithMins * efMonths;
  const r = p.preferences.expectedReturn;
  const cashYield = p.preferences.cashYield;
  const matchPct = p.retirement.employerMatchPercent;
  const curPct = p.retirement.currentContributionPercent;
  const matchGapMonthly = Math.max(0, matchPct - curPct) * gross;
  const retirementTargetMonthly = t.retirementTargetPercentOfGross * gross;

  const common = {
    asOf: p.asOf,
    profile: p,
    health,
    targets: Object.freeze({
      starterEmergency: round2(starterTarget),
      fullEmergency: round2(fullTarget),
      emergencyMonths: efMonths,
      retirementMonthly: round2(retirementTargetMonthly),
      financialIndependence: round2((p.expenses.essential + p.expenses.discretionary) * 12 / t.safeWithdrawalRate)
    })
  };

  if (base - minsTotal < 0) {
    return Object.freeze({
      ...common,
      status: 'deficit',
      monthlyGap: round2(minsTotal - base),
      firstMonth: null,
      milestones: Object.freeze([]),
      goals: Object.freeze([]),
      retirementProjection: null
    });
  }

  // Mutable simulation state (local copies only).
  const debts = p.debts.map((d) => ({ ...d }));
  const goals = p.goals.slice().sort((a, b) => a.priority - b.priority).map((g) => ({ ...g, fundedMonth: g.saved >= g.target ? 0 : null }));
  let ef = p.assets.emergencyCash;
  let retirement = p.assets.retirement;
  let taxable = p.assets.taxable;
  let matchActive = matchGapMonthly <= EPS;
  let matchMonthly = 0;
  let totalInterest = 0;
  let lastRetirementContribution = 0;
  const milestones = [];
  const reached = new Set();
  let firstMonth = null;

  const mark = (key, month, text) => {
    if (reached.has(key)) return;
    reached.add(key);
    milestones.push({ month, date: addMonths(p.asOf, month), text });
  };
  if (ef >= starterTarget - EPS) mark('starter', 0, `Starter emergency fund in place (${fmt(starterTarget)})`);
  if (matchActive && matchPct > 0) mark('match', 0, 'Already capturing the full employer match');
  if (ef >= fullTarget - EPS) mark('efFull', 0, `Full emergency fund in place (${efMonths} months, ${fmt(fullTarget)})`);

  const allDone = () => debts.every((d) => d.balance <= EPS)
    && ef >= fullTarget - EPS
    && goals.every((g) => g.fundedMonth !== null);

  let month = 0;
  while (month < t.maxSimulationMonths && !(month > 0 && allDone() && month >= 12)) {
    month += 1;
    const alloc = {
      debtMinimums: 0, starterEmergency: 0, employerMatch: 0, highInterestDebt: 0,
      fullEmergency: 0, goals: {}, retirementExtra: 0, extraDebt: 0, goalsExtra: 0, investing: 0
    };
    const date = addMonths(p.asOf, month);

    // Interest and minimum payments.
    let cash = base;
    for (const d of debts) {
      if (d.balance <= EPS) continue;
      const interest = d.balance * d.apr / 12;
      d.balance += interest;
      totalInterest += interest;
      const pay = Math.min(d.minPayment, d.balance);
      d.balance -= pay;
      cash -= pay;
      alloc.debtMinimums += pay;
    }

    // 1. Starter emergency fund.
    if (ef < starterTarget) {
      const put = Math.min(cash, starterTarget - ef);
      ef += put; cash -= put; alloc.starterEmergency = put;
      if (ef >= starterTarget - EPS) mark('starter', month, `Starter emergency fund reached (${fmt(starterTarget)})`);
    }

    // 2. Employer match (becomes a permanent payroll contribution).
    if (!matchActive && ef >= starterTarget - EPS) {
      matchMonthly = Math.min(matchGapMonthly, cash);
      if (matchMonthly > EPS) {
        matchActive = true;
        mark('match', month, `Raise retirement contribution to ${pct(matchPct)} to capture the full employer match`);
      }
    }
    if (matchActive) {
      const put = Math.min(matchMonthly, Math.max(0, cash));
      cash -= put; alloc.employerMatch = put;
    }

    // 3. High-interest debt.
    if (ef >= starterTarget - EPS) {
      const targets = orderDebts(debts.filter((d) => d.balance > EPS && d.apr >= t.highInterestApr), p.preferences.debtStrategy);
      for (const d of targets) {
        if (cash <= EPS) break;
        const put = Math.min(cash, d.balance);
        d.balance -= put; cash -= put; alloc.highInterestDebt += put;
      }
    }
    const highLeft = debts.some((d) => d.balance > EPS && d.apr >= t.highInterestApr);

    // 4. Full emergency fund.
    if (!highLeft && ef < fullTarget && cash > EPS) {
      const put = Math.min(cash, fullTarget - ef);
      ef += put; cash -= put; alloc.fullEmergency = put;
    }
    const efFull = ef >= fullTarget - EPS;

    // 5. Goals at the pace their deadlines need.
    if (!highLeft && efFull) {
      for (const g of goals) {
        if (g.fundedMonth !== null || cash <= EPS) continue;
        const remaining = g.target - g.saved;
        const left = g.targetDate ? monthsBetween(date, g.targetDate) + 1 : null;
        const need = left === null ? 0 : left <= 0 ? remaining : remaining / left;
        const put = Math.min(cash, need, remaining);
        g.saved += put; cash -= put;
        alloc.goals[g.name] = put;
      }
    }

    // 6. Retirement up to the target percent of gross (employee + employer).
    const employeePct = curPct + (matchActive ? matchMonthly / (gross || 1) : 0);
    const employer = Math.min(employeePct, matchPct) * gross;
    if (!highLeft && efFull) {
      const already = curPct * gross + (matchActive ? matchMonthly : 0) + employer;
      const put = Math.min(Math.max(0, cash), Math.max(0, retirementTargetMonthly - already));
      cash -= put; alloc.retirementExtra = put;
    }
    lastRetirementContribution = curPct * gross + alloc.employerMatch + employer + alloc.retirementExtra;
    retirement = retirement * (1 + r / 12) + lastRetirementContribution;

    // 7. Debt that costs more than the expected return.
    if (!highLeft && efFull) {
      for (const d of orderDebts(debts.filter((x) => x.balance > EPS && x.apr > r), p.preferences.debtStrategy)) {
        if (cash <= EPS) break;
        const put = Math.min(cash, d.balance);
        d.balance -= put; cash -= put; alloc.extraDebt += put;
      }
      // 8. Extra toward goals, then investing.
      for (const g of goals) {
        if (g.fundedMonth !== null || cash <= EPS) continue;
        const put = Math.min(cash, g.target - g.saved);
        g.saved += put; cash -= put; alloc.goalsExtra += put;
      }
      if (cash > EPS) { taxable += cash; alloc.investing = cash; cash = 0; }
    }

    taxable *= 1 + r / 12;
    ef *= 1 + cashYield / 12;

    for (const d of debts) {
      if (d.balance <= EPS && !reached.has(`debt:${d.name}`)) {
        d.balance = 0;
        mark(`debt:${d.name}`, month, `${d.name} paid off`);
      }
    }
    if (!highLeft && !reached.has('highDone') && p.debts.some((d) => d.apr >= t.highInterestApr)) {
      mark('highDone', month, 'All high-interest debt gone');
    }
    if (efFull) mark('efFull', month, `Full emergency fund reached (${efMonths} months, ${fmt(fullTarget)})`);
    for (const g of goals) {
      if (g.fundedMonth === null && g.saved >= g.target - EPS) {
        g.fundedMonth = month;
        mark(`goal:${g.name}`, month, `Goal funded: ${g.name} (${fmt(g.target)})`);
      }
    }
    if (p.debts.length > 0 && debts.every((d) => d.balance <= EPS)) mark('debtFree', month, 'Debt-free');

    if (month === 1) firstMonth = roundAlloc(alloc);
  }

  const goalResults = goals.map((g) => {
    const orig = p.goals.find((x) => x.name === g.name);
    const fundedDate = g.fundedMonth === null ? null : addMonths(p.asOf, g.fundedMonth);
    const monthsLeft = g.targetDate ? monthsBetween(p.asOf, g.targetDate) : null;
    return Object.freeze({
      name: g.name,
      target: g.target,
      saved: orig.saved,
      targetDate: g.targetDate,
      projectedDate: fundedDate,
      onTrack: g.targetDate ? fundedDate !== null && monthsBetween(fundedDate, g.targetDate) >= 0 : fundedDate !== null,
      requiredMonthlyFromToday: monthsLeft === null ? null : requiredMonthly(g.target, orig.saved, Math.max(1, monthsLeft))
    });
  });

  // Retirement projection: steady state after the plan, in today's dollars (expectedReturn is after inflation).
  const yearsLeft = Math.max(0, p.preferences.retirementAge - p.household.age);
  const monthsLeft = yearsLeft * 12;
  const steadyMonthly = Math.max(retirementTargetMonthly, lastRetirementContribution);
  const remainingAfterSim = Math.max(0, monthsLeft - month);
  const projected = futureValue(retirement, steadyMonthly, r, remainingAfterSim);
  const retirementProjection = Object.freeze({
    retirementAge: p.preferences.retirementAge,
    projectedBalance: round2(month >= monthsLeft ? retirement : projected),
    monthlyContributionAssumed: round2(steadyMonthly),
    sustainableAnnualIncome: round2((month >= monthsLeft ? retirement : projected) * t.safeWithdrawalRate),
    assumedReturn: r
  });

  return Object.freeze({
    ...common,
    status: 'ok',
    monthlyGap: 0,
    firstMonth,
    totalInterest: round2(totalInterest),
    simulatedMonths: month,
    milestones: Object.freeze(milestones.slice().sort((a, b) => a.month - b.month)),
    goals: Object.freeze(goalResults),
    retirementProjection
  });
}

function roundAlloc(alloc) {
  const out = {};
  for (const [k, v] of Object.entries(alloc)) {
    out[k] = typeof v === 'number' ? round2(v) : Object.freeze(Object.fromEntries(Object.entries(v).map(([n, x]) => [n, round2(x)])));
  }
  return Object.freeze(out);
}

// ---------- check-ins ----------

function snapshot(profile, config = DEFAULT_CONFIG) {
  const p = normalizeProfile(profile, config);
  const h = healthCheck(p, config);
  return Object.freeze({
    date: p.asOf,
    netWorth: h.netWorth,
    emergencyCash: round2(p.assets.emergencyCash),
    retirement: round2(p.assets.retirement),
    taxable: round2(p.assets.taxable),
    debtTotal: h.debtTotal,
    goals: Object.freeze(Object.fromEntries(p.goals.map((g) => [g.name, round2(g.saved)])))
  });
}

/** Compare the latest snapshot with the previous one. */
function compareCheckins(previous, current) {
  if (!previous) return Object.freeze({ first: true, current });
  const months = Math.max(1, monthsBetween(previous.date, current.date));
  const delta = (k) => round2(current[k] - previous[k]);
  const goalDeltas = Object.fromEntries(
    Object.keys(current.goals).map((n) => [n, round2(current.goals[n] - (previous.goals[n] || 0))])
  );
  return Object.freeze({
    first: false,
    months,
    current,
    netWorthChange: delta('netWorth'),
    netWorthPerMonth: round2(delta('netWorth') / months),
    debtPaidDown: round2(previous.debtTotal - current.debtTotal),
    emergencyCashChange: delta('emergencyCash'),
    goalChanges: Object.freeze(goalDeltas)
  });
}

// ---------- formatting ----------

function fmt(n) {
  const sign = n < 0 ? '-' : '';
  return `${sign}$${Math.abs(n).toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`;
}

function pct(x) {
  return `${(x * 100).toFixed(x * 100 % 1 === 0 ? 0 : 1)}%`;
}

module.exports = {
  DEFAULT_CONFIG,
  addMonths,
  monthsBetween,
  normalizeProfile,
  emergencyMonths,
  orderDebts,
  debtPayoff,
  monthsToGoal,
  requiredMonthly,
  futureValue,
  healthCheck,
  buildPlan,
  snapshot,
  compareCheckins,
  fmt,
  pct
};
