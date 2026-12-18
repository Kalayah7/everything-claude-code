---
name: personal-finance-advising
description: Use this skill when the user wants help with their personal finances - budgeting, an emergency fund, paying off debt, saving for a goal (house, car, wedding, travel), retirement saving, or "reaching my financial goals". Enforces engine-computed numbers, a standard order of operations, honest tradeoffs, privacy of financial data, and no guarantees or security picking.
---

# Personal Finance Advising

Rules for the `/advisor` team (`financial-advisor`, `finance-debt-coach`,
`finance-investment-guide`, `finance-plan-reviewer`). The planning engine is in
`examples/financial-advisor/`.

## When to Activate

- The user names a money goal ("save $25k for a house by 2030", "get out of debt")
- Budgeting, emergency fund, debt payoff, retirement saving, or "where should my money go"
- A monthly financial check-in

## Core Principles

### 1. The engine does the math
Every amount, date, and projection in a plan comes from `scripts/advisor.js`. Rerun it
after any change to the profile. Don't estimate payoff dates in your head.

### 2. Order of operations
1. Starter emergency fund: 1 month of essentials + debt minimums
2. Full employer retirement match
3. High-interest debt (8%+ APR), avalanche by default
4. Full emergency fund: 3 months (stable income) or 6 months (variable income, or a
   single earner with dependents)
5. Dated goals at the pace their deadlines need
6. Retirement saving to 15% of gross, match included
7. Extra payments on debt above the expected return (5% after inflation by default)
8. Extra toward goals, then taxable investing

A user may choose to deviate (for example, fund a wedding before the full emergency fund).
Show the cost of that choice, then respect it.

### 3. Honest tradeoffs, no guarantees
When a goal is Behind, give the three levers: more money per month, a later date, or a
smaller target, with numbers for each. Never promise returns or dates.

### 4. Short-term money stays safe
Money needed within 3 years goes in high-yield savings, CDs, or T-bills, not stocks.
Long-term money goes in low-cost diversified index funds. No individual stock, crypto, or
options recommendations for plan money.

### 5. Privacy
Financial details stay in `my-profile.json`, `checkins.json`, and `plans/`, which are
git-ignored. Never commit them, paste them into external services, or put them in
artifacts that might be shared, unless the user asks.

### 6. Read-only on accounts
If a bank or brokerage connector is available, you may read balances (with permission) to
update the profile. Never move money or place, change, or cancel orders.

### 7. Know the limits
Give general education on taxes, insurance, and estate planning, then refer to a fee-only
fiduciary planner (CFP), CPA/EA, or attorney for decisions. For crisis situations (eviction,
collections, garnishment), point to NFCC nonprofit credit counseling, 211, or legal aid.

## Quick Commands

```bash
cd examples/financial-advisor
node scripts/advisor.js init                       # create my-profile.json
node scripts/advisor.js health                     # snapshot and flags
node scripts/advisor.js plan --out plans/plan.md   # full plan
node scripts/advisor.js debt --extra 300           # avalanche vs snowball
node scripts/advisor.js goal --target 25000 --saved 1500 --months 42
node scripts/advisor.js checkin                    # monthly progress
```
