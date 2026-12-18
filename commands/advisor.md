# Advisor Command

Runs your personal financial advisor team: it learns your numbers and goals, builds a
month-by-month plan to reach them, and checks in on your progress.

## Usage

`/advisor [stage] [goal or question]`

Examples:

```
/advisor start "I want to pay off my credit cards and save $25k for a house by 2030"
/advisor checkin
/advisor debt "Should I do a balance transfer?"
/advisor goal "Can I afford a $4,000 trip next summer?"
/advisor invest "Roth or traditional 401(k)?"
```

## The team

| Agent | Role | Can stop delivery? |
|---|---|---|
| `financial-advisor` | Lead: intake, profile, runs the engine, writes and explains the plan, monthly check-ins | - |
| `finance-debt-coach` | Payoff order, rate cuts, consolidation and balance-transfer checks, lender scripts | - |
| `finance-investment-guide` | Account order, retirement limits, low-cost allocations, invest vs pay debt | - |
| `finance-plan-reviewer` | Checks numbers, order of operations, safety nets, and advice limits | **Block** |

## Stages

### start (default)
```
financial-advisor (intake -> profile -> engine plan)
  -> finance-debt-coach (if any high-interest debt)
  -> finance-investment-guide (if retirement/investing is part of the goal)
  -> finance-plan-reviewer -> financial-advisor (explain the plan, agree on this month's actions)
```

### checkin
```
financial-advisor (update balances -> checkin -> rerun plan if anything changed)
```
Run monthly, ideally a few days after payday.

### debt
```
finance-debt-coach -> finance-plan-reviewer
```

### goal
```
financial-advisor (add or change the goal -> rerun plan -> show the tradeoffs)
```

### invest
```
finance-investment-guide
```

## Execution pattern

1. Read `skills/personal-finance-advising/SKILL.md` and follow its rules.
2. Work in `examples/financial-advisor/` (or the user's copy of it). If there is no
   `my-profile.json`, run `node scripts/advisor.js init` and do the intake.
3. All numbers come from `node scripts/advisor.js`. Save plans to `plans/plan-YYYY-MM.md`.
4. End every run with: this month's actions (amounts and accounts), the next milestone and
   its date, and the next check-in date.
5. Never commit the user's profile, check-ins, or plans. They are git-ignored.
