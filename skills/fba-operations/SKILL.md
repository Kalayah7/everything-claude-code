---
name: fba-operations
description: Use this skill when running or changing the Amazon FBA business (the fba-* agents and /fba command), or when the user asks about sourcing, buying, pricing, shipping, restocking, account health or profit for their Amazon store. Enforces real fees, two buying gates, small test buys, owner-only actions and verified-money accounting.
---

# FBA Operations

Operating rules for the `/fba` staff. The workspace is `examples/fba-business/`.

## 1. Profit, not sales
Goal: $300 net in a week or $1,000 net in a month. Net = sales - Amazon fees - refunds - ads - cost of
goods sold - expenses. Only `fba.js status` decides, and only verified money counts.

## 2. No fee, no answer
Fees come from Amazon's Revenue Calculator for the exact ASIN on the day of the check. The script
refuses to score a deal with a missing fee. Fees change on **January 15, 2027** (reported average
+$0.19 a unit), with storage changes on February 1: re-check every SKU then. Holiday peak fees are
reported to run through January 14, 2027.

## 3. Two gates before any purchase
`fba-deal-analyst` says BUY and `fba-compliance` says CLEAR. Reorders go through both again.

## 4. Test small, then repeat
At most 10 units and 20% of cash on an untested product. Reorder only after it sells at the
expected profit. Under $150 in cash the starter rules apply: one test may use all of it, but must
return 50% or more after fees. Only spend money the owner can afford to lose; no debt.

## 5. Protect the account
Approval confirmed before buying. Invoice kept for every unit. Exact match to the listing. No review
tricks. One account.

## 6. The owner does the owner-only steps
Signing in, buying, labeling, shipping, changing prices, sending messages, paying, confirming money,
taxes. The staff never signs in to Amazon (see the Agent Policy note in `fba-compliance`), never asks
for passwords, and never claims a step happened without the owner saying so.

## 7. Keep private things private
`finance/`, `ops/inbox/` and `ops/leads.csv` are git-ignored. Buyer details never leave `ops/inbox/`.

## 8. Say the honest odds
At the starting assumptions, the goal needs about 265 units a month and about $4,000 in stock. From $30
with 65% of profit reinvested it takes years unless the owner adds cash, and many sellers never get there. Update this with real
results as soon as 30 units have sold.

## Commands

```bash
cd examples/fba-business/
node scripts/fba.js status | plan | leads | restock
node scripts/fba.js max-cost --price 20 --referral-pct 15 --fba-fee 4 --inbound 1
node scripts/fba.js deal --price 30 --cost 9 --inbound 1 --referral-pct 15 --fba-fee 5 --monthly-sales 200 --sellers 4
```
