# Financial Advisor

A personal financial advisor you run with Claude Code. Tell it your numbers and your
goals. It builds a month-by-month plan with dates for each milestone, explains the
tradeoffs, and checks your progress every month.

Run it with `/advisor start`, or use the engine directly:

```bash
cd examples/financial-advisor
node scripts/advisor.js init                       # copies profile.example.json -> my-profile.json
# edit my-profile.json with your real numbers
node scripts/advisor.js plan --out plans/plan.md   # your plan
node scripts/advisor.js checkin                    # once a month, after updating balances
```

No dependencies. Node 18 or newer.

## What the plan covers

1. **Where you are today**: surplus, savings rate, net worth, emergency coverage, and flags
   (missed employer match, a debt whose minimum doesn't cover interest, a monthly deficit)
2. **What to do this month**: exact amounts for each bucket
3. **Milestone timeline**: when the starter emergency fund, each debt payoff, the full
   emergency fund, and each goal should land
4. **Goals**: on track or behind, and what it would take to catch up
5. **Debt payoff options**: avalanche vs snowball
6. **Retirement outlook**: projection in today's dollars and your financial independence number

## How money is prioritized

Starter emergency fund → full employer match → high-interest debt (8%+) → full emergency
fund (3 or 6 months) → dated goals at the pace they need → retirement to 15% of gross →
extra on debt above the expected return → extra goals and investing.

## Commands

| Command | What it does |
|---|---|
| `init` | Create `my-profile.json` from the example (`--force` to overwrite) |
| `plan` | Full Markdown plan (`--out file`, `--json`) |
| `health` | One-line snapshot and flags |
| `debt` | Avalanche vs snowball (`--extra` monthly amount; defaults to your surplus) |
| `goal` | `--target --saved --months` → monthly amount needed, or `--target --saved --monthly` → months needed (`--rate` for growth) |
| `checkin` | Save a snapshot to `checkins.json` and compare with last month |

All commands take `--profile <file>`.

## Profile fields

All money is monthly unless the name says otherwise. APRs and percentages are decimals
(`0.2499` = 24.99%). See `profile.example.json`.

- `income.monthlyNet`: take-home pay after taxes and your current retirement contribution
- `expenses.essential`: needs (housing, utilities, groceries, transport, insurance, childcare)
- `expenses.discretionary`: wants (dining out, subscriptions, shopping, travel)
- `debts[]`: `balance`, `apr`, `minPayment`. Don't include debt minimums in expenses.
- `retirement.employerMatchPercent` / `currentContributionPercent`: as a share of gross pay
- `goals[]`: `target`, `saved`, `targetDate`, `priority` (1 = most important)
- `preferences.expectedReturn`: yearly return after inflation (default 0.05)

## Privacy

`my-profile.json`, `checkins.json`, and `plans/` are git-ignored. Your data stays on your
machine.

## Limits

Educational planning based on the numbers you enter. Not tax, legal, or individualized
investment advice. Projections assume your numbers stay about the same. Account limits in
`advisor.config.json` are for 2026; update them each January from irs.gov.
