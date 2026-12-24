# Business plan

## Goal
$300 net in a week or $1,000 net in a month, verified. Weekly is the harder pace: $300 every week is
about $1,300 a month.

## The model
Resell existing, in-demand branded products through FBA: first small deals to learn, then wholesale
for repeat orders. This is the default because it needs the least cash and gives fast feedback. An own-brand
product can earn more later, but needs far more money up front. If you already do something
else, tell `/fba start` and the staff will adapt.

## The math (assumptions until 30 units have sold)

| | Starting assumption |
|---|---|
| Profit per unit | $4.00 |
| Cost per unit, delivered to Amazon | $10.00 |
| Time from buying stock to having the money back | 45 days |
| Overhead (seller plan, supplies, software) | $60 a month, once on the Professional plan |
| **Units needed for $1,000 a month** | **about 265 (9 a day)** |
| **Cash tied up in stock at that level** | **about $4,000** |

## Starting from $30

The owner's plan: buy with $30, put 60 to 70% of profit back into stock (65% in the config), add
money once sales prove it works, then buy every week.

| Starting cash, 65% of profit reinvested | Nothing added | Adding $100 a month | Adding $200 a month |
|---|---|---|---|
| $30 | about 41 months | about 15 | about 11 |
| $500 | about 18 | about 12 | about 9 |
| $1,000 | about 11 | about 9 | about 7 |

Months until profit runs at $1,000 a month, using the assumptions above. Add 1 to 2 months for
setup. This is arithmetic, not a forecast: finding enough good products is the real limit, and many
sellers lose money. Run `node scripts/fba.js plan --cash <yours> --add <monthly>` for your version.

Under $150 the starter rules apply: one test may use all the cash, but it must return 50% or more
after every fee. That is a real chance of losing the whole $30, which the owner has accepted.
Stay on the Individual plan ($0.99 per item) until about $500 in stock money, then switch to
Professional and set `perItemFee` to 0 in `fba.config.json`.

**Weekly flips** come from overlapping purchases. One batch takes about 4 to 8 weeks to go from
store to bank; buying a new batch each week later means one pays out most weeks.

## Milestones
1. Account approved, 20 practice checks done
2. First 30 units sold at a profit: real numbers replace assumptions
3. First 3 wholesale accounts and 5 products worth reordering
4. First $300 week
5. First $1,000 month, then two in a row

## Stop rules (decided now, so emotion does not decide later)
- **Stop buying** if 30 verified units average a loss, or an account-health warning is open
- **Change the approach** if profit per unit is under $2 after 60 units
- **Drop a product** after 60 days with no sales, or two returns for the same defect
- **Stop the business and review** if losses reach half of the cash you set aside

## What changed at Amazon (checked December 24, 2026, from trade press and Amazon's developer changelog)
- January 1, 2026: no more US prep and labeling by Amazon
  ([source](https://developer-docs.amazon.com/sp-api/changelog/us-fba-prep-and-labeling-services-to-end-january-1-2026))
- March 31, 2026: resellers reportedly must use Amazon barcodes on units
  ([source](https://www.sellersprite.com/en/blog/amazon-ends-fba-prep-services-2026))
- March 4, 2026: new Agent Policy for AI tools that access Amazon
  ([source](https://ppc.land/amazons-new-ai-agent-rules-shake-up-sellers-before-march-4-deadline/))
- April 17, 2026: 3.5% fuel surcharge on FBA fees
  ([source](https://amzprep.com/amazon-fba-fees/))
- January 15, 2027: FBA fees rise about $0.19 a unit on average; storage changes on February 1
  ([source](https://ppc.land/amazon-sellers-face-average-0-19-fba-fee-rise-from-january-15-2027/))

These came from search summaries. Seller Central is the authority; confirm there.
