/**
 * Render a plan from lib.buildPlan as a Markdown report.
 * Pure: returns a string.
 */

const { fmt, pct, debtPayoff, DEFAULT_CONFIG } = require('./lib');

const DISCLAIMER = 'This plan is educational and is based only on the numbers in your profile. '
  + 'It is not tax, legal, or individualized investment advice. Projections are estimates, not promises. '
  + 'For taxes, insurance, estate planning, or large one-time decisions, check with a fee-only fiduciary '
  + 'planner (CFP) or a tax professional.';

function table(headers, rows) {
  const line = (cells) => `| ${cells.join(' | ')} |`;
  return [line(headers), line(headers.map(() => '---')), ...rows.map(line)].join('\n');
}

function renderHealth(plan) {
  const h = plan.health;
  const lines = [
    '## 1. Where you are today',
    '',
    table(['Item', 'Monthly'], [
      ['Take-home pay', fmt(h.monthlyNet)],
      ['Essential spending', fmt(h.essential)],
      ['Discretionary spending', fmt(h.discretionary)],
      ['Debt minimum payments', fmt(h.debtMinimums)],
      ['**Left over (surplus)**', `**${fmt(h.surplus)}**`]
    ]),
    '',
    `- Net worth: **${fmt(h.netWorth)}** (total debt ${fmt(h.debtTotal)})`,
    `- Savings rate: **${pct(h.savingsRate)}** of take-home pay`,
    `- Emergency cash covers **${h.emergencyMonthsCovered.toFixed(1)} months** of essentials`,
    `- Needs / wants / savings split: ${pct(h.needsWantsSavings.needs)} / ${pct(h.needsWantsSavings.wants)} / ${pct(h.needsWantsSavings.savings)} (a common guide is 50 / 30 / 20)`
  ];
  if (h.flags.length > 0) {
    lines.push('', '**Flags**', '');
    for (const f of h.flags) lines.push(`- **${f.level.toUpperCase()}**: ${f.text}`);
  }
  return lines.join('\n');
}

function renderDeficit(plan) {
  const h = plan.health;
  const gap = plan.monthlyGap;
  return [
    '## 2. First priority: close the monthly gap',
    '',
    `You are short **${fmt(gap)} per month**. Until this is fixed, every other goal waits, because the gap is being covered by savings or new debt.`,
    '',
    'Work through these in order:',
    '',
    `1. Cut discretionary spending (currently ${fmt(h.discretionary)}). Cutting it by ${fmt(Math.min(gap, h.discretionary))} ${h.discretionary >= gap ? 'closes the gap on its own' : 'is not enough on its own'}.`,
    '2. Review the three largest essential bills (housing, transport, insurance) for a cheaper option: refinance, shop insurance, change phone or utility plans.',
    '3. Call each lender about hardship programs or lower minimums before you miss a payment. For credit cards, a nonprofit credit counselor (NFCC member) can set up a debt management plan.',
    '4. Add income: overtime, a raise conversation, or a side job. Even a few hundred dollars a month changes the plan.',
    '',
    'Update your profile with the new numbers and run the plan again.'
  ].join('\n');
}

function renderFirstMonth(plan) {
  const a = plan.firstMonth;
  const rows = [];
  const add = (label, v, why) => { if (v > 0.5) rows.push([label, fmt(v), why]); };
  add('Debt minimum payments', a.debtMinimums, 'Always pay every minimum on time.');
  add('Starter emergency fund', a.starterEmergency, `Build to ${fmt(plan.targets.starterEmergency)} in a separate high-yield savings account.`);
  add('Extra retirement (employer match)', a.employerMatch, 'Raise your payroll contribution. The match is an instant return.');
  add('High-interest debt', a.highInterestDebt, `Extra payment on top of the minimum (${plan.profile.preferences.debtStrategy} order).`);
  add('Full emergency fund', a.fullEmergency, `Build to ${fmt(plan.targets.fullEmergency)}.`);
  for (const [name, v] of Object.entries(a.goals)) add(`Goal: ${name}`, v, 'Pace needed to hit the target date.');
  add('Extra retirement saving', a.retirementExtra, 'Roth or traditional IRA, or raise your 401(k) percent.');
  add('Extra debt payment', a.extraDebt, 'This debt costs more than investing is expected to earn.');
  add('Extra toward goals', a.goalsExtra, 'Finishes goals early.');
  add('Investing', a.investing, 'Low-cost broad index funds in a taxable brokerage account.');
  return [
    '## 2. What to do this month',
    '',
    table(['Where the money goes', 'Amount', 'Why'], rows),
    '',
    'Set these up as automatic transfers on payday so the plan runs without willpower.'
  ].join('\n');
}

function renderMilestones(plan) {
  if (plan.milestones.length === 0) return '';
  return [
    '## 3. Your milestone timeline',
    '',
    'If you stick to the plan and your numbers stay about the same:',
    '',
    table(['When', 'Milestone'], plan.milestones.map((m) => [m.month === 0 ? 'Done' : m.date, m.text])),
    ...(plan.totalInterest > 0 ? ['', `Interest paid along the way: ${fmt(plan.totalInterest)}.`] : [])
  ].join('\n');
}

function renderGoals(plan) {
  if (plan.goals.length === 0) {
    return '## 4. Your goals\n\nNo goals in your profile yet. Add one (target amount and date) so the plan can pace it.';
  }
  const rows = plan.goals.map((g) => [
    g.name,
    fmt(g.target),
    g.targetDate ? g.targetDate.slice(0, 7) : 'open',
    g.projectedDate || 'beyond 50 years',
    g.onTrack ? 'On track' : '**Behind**'
  ]);
  const lines = ['## 4. Your goals', '', table(['Goal', 'Target', 'Wanted by', 'Projected', 'Status'], rows)];
  const behind = plan.goals.filter((g) => !g.onTrack && g.targetDate);
  if (behind.length > 0) {
    lines.push('', 'Goals that are behind compete with the steps above them (safety net and high-interest debt first). Your options:', '');
    for (const g of behind) {
      lines.push(`- **${g.name}**: saving ${fmt(g.requiredMonthlyFromToday)}/month starting now would hit ${g.targetDate.slice(0, 7)}. To get there, free up that much (cut spending or add income), move the date to ${g.projectedDate || 'later'}, or lower the target.`);
    }
  }
  return lines.join('\n');
}

function renderDebt(plan) {
  const debts = plan.profile.debts.filter((d) => d.balance > 0);
  if (debts.length === 0) return '';
  const extra = Math.max(0, plan.health.surplus);
  const av = debtPayoff(debts, extra, 'avalanche');
  const sb = debtPayoff(debts, extra, 'snowball');
  const row = (r) => [r.strategy, r.months === null ? 'not within 50 years' : `${r.months} months`, fmt(r.totalInterest), r.order.map((o) => o.name).join(' -> ')];
  return [
    '## 5. Debt payoff options',
    '',
    `If all ${fmt(extra)} of surplus went to debt (no other saving), for comparison:`,
    '',
    table(['Strategy', 'Debt-free in', 'Interest', 'Order'], [row(av), row(sb)]),
    '',
    'Avalanche (highest rate first) costs the least. Snowball (smallest balance first) gives quicker wins, which some people need to stay motivated. Either works if you stick with it.'
  ].join('\n');
}

function renderRetirement(plan, config) {
  const r = plan.retirementProjection;
  if (!r) return '';
  const l = config.limits;
  const fi = plan.targets.financialIndependence;
  return [
    '## 6. Retirement outlook',
    '',
    `- Target: save **${fmt(plan.targets.retirementMonthly)}/month** (15% of gross, match included).`,
    `- Projected at age ${r.retirementAge}: **${fmt(r.projectedBalance)}** in today's dollars, assuming a ${pct(r.assumedReturn)} return after inflation.`,
    `- That supports about **${fmt(r.sustainableAnnualIncome)}/year** of withdrawals (4% rule), plus any Social Security.`,
    `- Financial independence number (25x your current yearly spending): **${fmt(fi)}**.`,
    `- ${config.limitsYear} limits: 401(k) ${fmt(l.employee401k)} (+${fmt(l.catchUp401kAge50)} at 50+), IRA ${fmt(l.ira)} (+${fmt(l.catchUpIraAge50)} at 50+)${plan.profile.retirement.hsaEligible ? `, HSA ${fmt(l.hsaSelf)} self / ${fmt(l.hsaFamily)} family` : ''}.`,
    '',
    'A simple, low-cost approach: a target-date index fund, or a total US stock fund plus a total international fund, with bonds added as retirement gets closer. Keep fees under 0.20% a year.'
  ].join('\n');
}

function renderPlan(plan, config = DEFAULT_CONFIG) {
  const parts = [
    `# Your financial plan (as of ${plan.asOf})`,
    '',
    renderHealth(plan),
    ''
  ];
  if (plan.status === 'deficit') {
    parts.push(renderDeficit(plan), '', renderGoals(plan));
  } else {
    parts.push(
      renderFirstMonth(plan), '',
      renderMilestones(plan), '',
      renderGoals(plan), '',
      renderDebt(plan), '',
      renderRetirement(plan, config)
    );
  }
  parts.push(
    '',
    '## Next check-in',
    '',
    'Once a month: update the balances in your profile, then run `node scripts/advisor.js checkin` to see your progress.',
    '',
    '---',
    '',
    `_${DISCLAIMER}_`,
    ''
  );
  return parts.filter((p, i, arr) => !(p === '' && arr[i - 1] === '')).join('\n');
}

function renderCheckin(cmp) {
  const c = cmp.current;
  if (cmp.first) {
    return [
      `# Check-in ${c.date}`,
      '',
      `First check-in saved. Net worth: ${fmt(c.netWorth)}, debt: ${fmt(c.debtTotal)}, emergency cash: ${fmt(c.emergencyCash)}.`,
      'Run it again next month to see progress.'
    ].join('\n');
  }
  const lines = [
    `# Check-in ${c.date} (${cmp.months} month${cmp.months === 1 ? '' : 's'} since last)`,
    '',
    table(['Measure', 'Now', 'Change'], [
      ['Net worth', fmt(c.netWorth), `${cmp.netWorthChange >= 0 ? '+' : ''}${fmt(cmp.netWorthChange)}`],
      ['Total debt', fmt(c.debtTotal), cmp.debtPaidDown >= 0 ? `-${fmt(cmp.debtPaidDown)}` : `+${fmt(-cmp.debtPaidDown)}`],
      ['Emergency cash', fmt(c.emergencyCash), `${cmp.emergencyCashChange >= 0 ? '+' : ''}${fmt(cmp.emergencyCashChange)}`],
      ...Object.entries(cmp.goalChanges).map(([n, d]) => [`Goal: ${n}`, fmt(c.goals[n]), `${d >= 0 ? '+' : ''}${fmt(d)}`])
    ]),
    ''
  ];
  if (cmp.debtPaidDown < 0) lines.push('- Debt went **up**. Find out why (a one-off bill, or a spending leak) before next month.');
  if (cmp.netWorthChange > 0) lines.push(`- Net worth is growing by about ${fmt(cmp.netWorthPerMonth)} a month. Keep going.`);
  else lines.push('- Net worth did not grow. Compare this month with the plan and adjust one thing.');
  return lines.join('\n');
}

module.exports = { renderPlan, renderCheckin, DISCLAIMER };
