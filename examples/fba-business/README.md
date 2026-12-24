# FBA Business

Your workspace for the `/fba` staff. Goal: **$300 a week or $1,000 a month** in verified net profit.

1. Read [`plan/business-plan.md`](plan/business-plan.md) (5 minutes, includes the honest odds).
2. Do the steps in [`OWNER-TODO.md`](OWNER-TODO.md).
3. Run `/fba start`, then `/fba weekly` once a week.

| File | What it is |
|---|---|
| `fba.config.json` | Goal, buying rules and starting assumptions. Change them here |
| `scripts/fba.js` | Profit tracker, deal checker, restock planner (Node, nothing to install) |
| `finance/` | Your sales, stock and expenses. Private, never committed |
| `ops/leads.csv` | Products being considered. Private |
| `ops/inbox/` | Drop Amazon reports and buyer messages here. Private |
| `ops/*.md` | Supplier emails and customer reply templates |

`finance/` lives only on the machine where you run it. In a cloud session it disappears when the
session ends, so work from a clone on your own computer or keep a copy.

```bash
node scripts/fba.js init
node scripts/fba.js deal --price 30 --cost 9 --inbound 1 --referral-pct 15 --fba-fee 5 \
  --monthly-sales 200 --sellers 4 --amazon-selling no --eligible yes --invoice yes
node scripts/fba.js plan --cash 500 --add 200
node scripts/fba.js status
```

The deal check adds a 3.5% fuel surcharge and a 3% returns allowance, so it leans cautious.
Not tax or legal advice.
