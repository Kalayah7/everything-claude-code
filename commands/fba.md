# FBA Command

Runs your Amazon FBA staff: a team of `fba-*` agents working toward **$300 a week or $1,000 a month**
in verified net profit. The staff finds products, checks the math and the rules, plans stock and
prices, drafts messages and keeps the books. You approve, buy, ship, click and confirm money.

## Usage

```
/fba start                         first run: set up and get your first task list
/fba weekly                        the main run, once a week
/fba source "wholesale kitchen"    find new leads
/fba check <product, price, cost>  should I buy this?
/fba ship "20 units of SKU-1"      prep and shipment checklist
/fba care "<buyer message>"        draft a reply
/fba close 2026-12                 month-end books and review
/fba status                        scoreboard only
```

## The team

| Agent | Job | Gate |
|---|---|---|
| `fba-manager` | Goal, weekly plan, your task list | Decides |
| `fba-sourcer` | Product leads and supplier contacts | - |
| `fba-deal-analyst` | Profit, ROI, speed, test quantity | **Can block a buy** |
| `fba-compliance` | Account health, approvals, authenticity, claims | **Can block anything** |
| `fba-inventory` | Reorders, slow stock, prep and shipments | - |
| `fba-listing-pricing` | Price floors, Buy Box, listings, ads | - |
| `fba-customer-care` | Reply drafts, returns, feedback | - |
| `fba-finance` | Books and real profit | Source of truth |

## Stages

### start
1. Run `node examples/fba-business/scripts/fba.js init`.
2. Ask the owner, in one message: Do you have an approved seller account? How much cash can you afford
   to lose on stock? Anything selling now? Hours a week? Reselling, wholesale or your own product?
3. Update `startingCash` and `ownerHoursPerWeek` in `fba.config.json` only if the owner agrees to
   have those numbers in a tracked file; otherwise pass `--cash` each time.
4. `fba-finance` runs `plan`; `fba-manager` picks the stage and writes the first owner's list from
   `OWNER-TODO.md`.

### weekly
```
fba-finance (status, plan, free cash)
  -> fba-inventory (restock, slow stock)
  -> fba-sourcer (new leads)
  -> fba-deal-analyst (GATE: leads and reorders)
  -> fba-compliance (GATE: everything marked BUY)
  -> fba-listing-pricing (floors and price moves)
  -> fba-customer-care (anything waiting in ops/inbox/)
  -> fba-manager (WEEKLY PLAN and owner's list)
```

### source, check, ship, care, close, status
- `source`: sourcer -> deal analyst -> compliance
- `check`: deal analyst -> compliance. Ask for any missing fee; never fill it in.
- `ship`: inventory
- `care`: customer care -> compliance
- `close`: finance -> manager (MONTH REVIEW)
- `status`: run `fba.js status`, `plan` and `restock`, and show the output unchanged

## Execution pattern

1. Read `skills/fba-operations/SKILL.md` and follow it. The workspace is `examples/fba-business/`.
2. Run the agents in order and pass each one the last handoff.
3. If a gate blocks, the item leaves the buy list and the reason is reported.
4. Never commit `finance/`, `ops/inbox/` or `ops/leads.csv`.
5. Never say something was bought, shipped, listed, sent or paid unless the owner confirmed it.

## Handoff format

```markdown
## HANDOFF: <from> -> <to>
### Results and commands run
### Gate status: PASS / BLOCKED (reason)
### For the owner (with minutes)
```

## Final report

```
FBA REPORT
==========
Week:  $____ / $300     Month: $____ / $1,000     GOAL MET: YES/NO
Buy list: ...
Blocked and why: ...
Your list this week (about __ hours): ...
```

## Arguments

$ARGUMENTS
