# RevPilot: a SaaS that helps businesses bring in revenue

A multi-tenant web app for small businesses that sell services or projects. Each business signs up,
gets its own private workspace, and uses it to turn leads into paid invoices.

It has no dependencies: plain Node.js (22.5 or newer, for the built-in SQLite) and a plain-JavaScript front end.

## What a business gets

| Area | What it does for revenue |
|------|--------------------------|
| **Dashboard** | Booked revenue (deals won) and collected revenue (invoices paid) this month, open pipeline, weighted forecast, win rate, average deal size, days to close, unpaid and overdue invoices, a 6-month trend, and which lead sources actually produce customers. |
| **Do these next** | A ranked list of the actions closest to cash: chase overdue invoices, invoice won deals that were never billed, reply to new leads, re-date deals past their close date, follow up on deals with no movement for 14 days, and overdue tasks. |
| **Lead capture form** | A hosted form per workspace (`/f/<key>`) to link or embed on a website. Each submission becomes a lead plus a same-day reply task. |
| **Pipeline** | Drag-and-drop board: Lead, Qualified, Proposal, Negotiation, then Won or Lost. Winning a deal marks the contact as a customer. |
| **Follow-ups** | Tasks tied to contacts and deals, with due dates. |
| **Invoices** | Build an invoice from a won deal, share a public link (`/i/<token>`) with an optional pay button, mark it paid. |
| **Plans and promos** | Four price levels that unlock more features, plus promo codes such as "first week free". See below. |

## Run it

```bash
cd examples/revenue-saas
npm run demo        # starts http://localhost:3000 with a demo workspace
                    # log in with demo@example.com / demo-password
npm start           # same, without demo data
npm test            # 45 tests
```

Data is stored in `data/revpilot.db` (git-ignored).

## Settings (environment variables)

| Variable | Purpose |
|----------|---------|
| `PORT` | Port to listen on. Default 3000. |
| `DATABASE_FILE` | SQLite file path. Default `data/revpilot.db`. |
| `COOKIE_SECURE=1` | Set this in production (HTTPS) so the session cookie is sent only over HTTPS. |
| `TRUST_PROXY=1` | Set when behind a reverse proxy, so rate limits use the visitor's real IP. |
| `STRIPE_LINK_STARTER`, `STRIPE_LINK_GROWTH`, `STRIPE_LINK_PRO` | Stripe Payment Links for the paid plans. |
| `PROMOTIONS_FILE` | Promo code list. Default `promotions.json`. |
| `STRIPE_WEBHOOK_SECRET` | Signing secret for the Stripe webhook. |

## Plans

| Plan | Price | Contacts | Invoices a month | Adds |
|------|-------|----------|------------------|------|
| Free | $0 | 25 | 5 | Lead form, pipeline, follow-ups, invoices, basic revenue numbers |
| Starter | $29 | 500 | 50 | Daily "Do these next" money list |
| Growth | $79 | 5,000 | Unlimited | Weighted forecast, lead source report |
| Pro | $199 | Unlimited | Unlimited | No "Powered by RevPilot" on forms and invoices |

Locked features are removed on the server, not just hidden. A Free workspace still sees how many money actions are
waiting ("You have 6 actions waiting"), which gives it a reason to upgrade.

Prices, limits and features live in `PLANS` in `src/billing.js`. Each plan also has a private **floor price**
(Starter $15, Growth $40, Pro $100): the least you will accept for one month after any discount. Customers never see it.

## Promo codes

Promo codes live in `promotions.json`:

```json
[
  { "code": "WEEKFREE", "label": "First week free", "percent_off": 25, "duration_months": 1 },
  { "code": "LAUNCH40", "label": "Launch special: 40% off your first 2 months", "percent_off": 40,
    "duration_months": 2, "plans": ["growth", "pro"], "ends": "2027-03-31" }
]
```

| Field | Meaning |
|-------|---------|
| `code` | What the customer types. Letters, numbers, `-` and `_`. Not case-sensitive. |
| `percent_off` | Whole number, 1 to 100. A week free is about 25% off one month. |
| `duration_months` | How many months the discount lasts. Default 1. |
| `plans` | Which paid plans it works on. Default: all of them. |
| `starts`, `ends` | Optional dates like `2027-01-31`. |
| `active` | Set to `false` to switch a code off without deleting it. |

**The server will not start if a promo would push any plan below its floor price.** It names the code and the
plan, so a typo like 75% instead of 25% can never go live.

To run a promo:

1. Add it to `promotions.json` and restart.
2. In Stripe, create a **coupon** with the same percent and duration ("repeating" for N months, or "once" for one
   month), then a **promotion code** for it with the same code. Turn on "Allow promotion codes" on each Payment Link.
3. Share a link like `https://your-domain/?promo=WEEKFREE`. The signup screen confirms the code, and the plan page
   shows the discounted prices and puts the code into the Stripe checkout for the customer.

Stripe does the actual discount; `promotions.json` decides what the app shows and stops a discount that goes too
deep. Keep the two the same. If a checkout ever charges less than a plan's floor (a Stripe coupon set up wrong),
the customer still gets the plan and the server logs a warning.

### Charging for plans

1. In Stripe, create a subscription Payment Link for each paid plan. On each link add metadata `plan` = `starter`,
   `growth` or `pro`, and turn on "Allow promotion codes".
2. Add a webhook endpoint pointing at `https://your-domain/api/billing/webhook` for the events
   `checkout.session.completed` and `customer.subscription.deleted`.
3. Set the four `STRIPE_*` variables and restart.

The Upgrade button sends the customer to the link with their workspace id attached. The signed webhook then
moves the workspace to the paid plan, and back to Free if the subscription is cancelled.

**Not yet checked against live Stripe.** The webhook handling and signature check are tested with locally signed
events only, and promo codes are not tested against real Stripe coupons. Run one test-mode checkout, with and without
a promo code, before taking real money.

## Before going live

This is a working first version, not a finished product. Known gaps:

- **One user per workspace.** No team invites or roles yet.
- **No password reset and no email sending.** Invoices are shared by copying a link; nothing is emailed.
- **Invoices are marked paid by hand.** The pay button opens the business's own payment link; it does not reconcile payments.
- **No taxes on invoices**, and one currency per workspace.
- **Single server.** SQLite and in-memory rate limits suit one process. Move to Postgres and a shared limiter to run several.
- **Put it behind HTTPS** (a reverse proxy such as Caddy or nginx) and back up the database file.

## How it is built

```
examples/revenue-saas/
|-- server.js              # entry point and configuration
|-- src/
|   |-- app.js             # router, security headers, static files
|   |-- auth.js            # signup, login, sessions (scrypt hashes, hashed session tokens)
|   |-- entities.js        # workspace-scoped contacts, deals, tasks, invoices, plan limits
|   |-- insights.js        # revenue metrics and the "do these next" ranking (pure functions)
|   |-- billing.js         # plans, features, promo codes and the Stripe webhook
|   |-- public-pages.js    # hosted lead form and public invoice page
|   |-- http.js            # validation, body limits, rate limiting, HTML escaping
|   |-- db.js              # SQLite schema
|   `-- seed.js            # demo workspace
`-- public/                # browser app (no build step)
```

Security measures in place: every query is filtered by workspace id; passwords are hashed with scrypt; session
cookies are `HttpOnly` and `SameSite=Lax`; writes must be same-origin JSON; login, signup and the lead form are
rate limited; request bodies are capped at 100 KB; a strict Content-Security-Policy is set and the front end
never uses `innerHTML`; the lead form has a honeypot field.

Tests live in `tests/revenue-saas/revenue-saas.test.js` and run as part of `node tests/run-all.js`.
