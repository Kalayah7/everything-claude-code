'use strict';
/**
 * Plans, feature access, promo codes and the Stripe webhook that upgrades a workspace after checkout.
 *
 * Setup (see README): create one Stripe Payment Link per paid plan with metadata `plan=<id>`, and set
 * STRIPE_LINK_STARTER / STRIPE_LINK_GROWTH / STRIPE_LINK_PRO / STRIPE_WEBHOOK_SECRET. The app appends
 * `client_reference_id=<workspace id>` (and `prefilled_promo_code=<CODE>` when a promo applies) to the link.
 */

const crypto = require('node:crypto');
const fs = require('node:fs');
const { HttpError } = require('./http');

const UNLIMITED = 1000000;

/** What each paid feature is called on screen. */
const FEATURES = {
  next_actions: 'Daily "Do these next" money list',
  forecast: 'Weighted revenue forecast',
  source_report: 'Lead source report (which channels bring customers)',
  remove_branding: 'No "Powered by RevPilot" on your forms and invoices'
};

/**
 * floor_cents is the least we will ever accept for one month of a plan, after any promo.
 * Promo codes that would go below it are refused when the server starts.
 */
const PLANS = {
  free: { id: 'free', name: 'Free', price_cents: 0, floor_cents: 0, contacts: 25, invoices_per_month: 5, features: [] },
  starter: { id: 'starter', name: 'Starter', price_cents: 2900, floor_cents: 1500, contacts: 500, invoices_per_month: 50,
    features: ['next_actions'] },
  growth: { id: 'growth', name: 'Growth', price_cents: 7900, floor_cents: 4000, contacts: 5000, invoices_per_month: UNLIMITED,
    features: ['next_actions', 'forecast', 'source_report'] },
  pro: { id: 'pro', name: 'Pro', price_cents: 19900, floor_cents: 10000, contacts: UNLIMITED, invoices_per_month: UNLIMITED,
    features: ['next_actions', 'forecast', 'source_report', 'remove_branding'] }
};
const PAID_PLAN_IDS = Object.keys(PLANS).filter(id => PLANS[id].price_cents > 0);
const PLAN_ALIASES = { scale: 'pro' }; // older name for Pro
const SIGNATURE_TOLERANCE_SECONDS = 300;
const PROMO_CODE_RE = /^[A-Z0-9_-]{3,32}$/;
const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;

const planFor = org => PLANS[PLAN_ALIASES[org.plan] || org.plan] || PLANS.free;
const hasFeature = (org, feature) => planFor(org).features.includes(feature);
/** Cheapest plan that includes a feature, so the app can say "Upgrade to Growth to see this". */
const cheapestPlanWith = feature => Object.values(PLANS).find(plan => plan.features.includes(feature)) || null;

/**
 * Checks a list of promo codes and returns them keyed by code. Throws with a plain message on any mistake,
 * including a discount that would take a plan below its floor price.
 */
function loadPromotions(list) {
  if (!Array.isArray(list)) throw new Error('Promotions must be a list.');
  const promos = {};
  for (const [i, raw] of list.entries()) {
    const where = `Promotion ${i + 1}${raw && raw.code ? ` (${raw.code})` : ''}`;
    if (!raw || typeof raw !== 'object') throw new Error(`${where} is not valid.`);
    const code = String(raw.code || '').trim().toUpperCase();
    if (!PROMO_CODE_RE.test(code)) throw new Error(`${where}: code must be 3 to 32 letters, numbers, - or _.`);
    if (promos[code]) throw new Error(`${where}: code is listed twice.`);
    const percentOff = raw.percent_off;
    if (!Number.isInteger(percentOff) || percentOff < 1 || percentOff > 100) {
      throw new Error(`${where}: percent_off must be a whole number from 1 to 100.`);
    }
    const months = raw.duration_months == null ? 1 : raw.duration_months;
    if (!Number.isInteger(months) || months < 1 || months > 12) throw new Error(`${where}: duration_months must be 1 to 12.`);
    const plans = raw.plans == null ? PAID_PLAN_IDS : raw.plans;
    if (!Array.isArray(plans) || !plans.length || plans.some(p => !PAID_PLAN_IDS.includes(p))) {
      throw new Error(`${where}: plans must list paid plans only (${PAID_PLAN_IDS.join(', ')}).`);
    }
    for (const key of ['starts', 'ends']) {
      if (raw[key] != null && (typeof raw[key] !== 'string' || !DATE_RE.test(raw[key]))) {
        throw new Error(`${where}: ${key} must be a date like 2026-12-31.`);
      }
    }
    for (const planId of plans) {
      const plan = PLANS[planId];
      const discounted = Math.round(plan.price_cents * (1 - percentOff / 100));
      if (discounted < plan.floor_cents) {
        throw new Error(`${where}: ${percentOff}% off ${plan.name} gives $${(discounted / 100).toFixed(2)}, `
          + `below its floor of $${(plan.floor_cents / 100).toFixed(2)}. Lower the discount or remove ${plan.name}.`);
      }
    }
    promos[code] = {
      code, percent_off: percentOff, duration_months: months, plans: [...plans],
      label: typeof raw.label === 'string' && raw.label.trim() ? raw.label.trim().slice(0, 80) : `${percentOff}% off`,
      starts: raw.starts || null, ends: raw.ends || null, active: raw.active !== false
    };
  }
  return promos;
}

function loadPromotionsFile(file) {
  if (!file || !fs.existsSync(file)) return {};
  let list;
  try {
    list = JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (err) {
    throw new Error(`Could not read promotions file ${file}: ${err.message}`);
  }
  return loadPromotions(list);
}

/** Finds a usable promo or throws a 400 that explains why it cannot be used. */
function findPromo(promos, code, today = new Date().toISOString().slice(0, 10)) {
  const clean = String(code || '').trim().toUpperCase();
  const promo = promos[clean];
  if (!promo || !promo.active) throw new HttpError(400, `"${clean || code}" is not a valid promo code.`);
  if (promo.starts && today < promo.starts) throw new HttpError(400, `${clean} starts on ${promo.starts}.`);
  if (promo.ends && today > promo.ends) throw new HttpError(400, `${clean} ended on ${promo.ends}.`);
  return promo;
}

/** Price breakdown for one plan, with or without a promo. All money in cents. */
function quote(plan, promo) {
  const applies = Boolean(promo && promo.plans.includes(plan.id));
  const discounted = applies ? Math.round(plan.price_cents * (1 - promo.percent_off / 100)) : plan.price_cents;
  const months = applies ? promo.duration_months : 0;
  return {
    list_cents: plan.price_cents,
    promo_applies: applies,
    promo_price_cents: discounted,
    promo_months: months,
    total_savings_cents: (plan.price_cents - discounted) * months,
    // About how many days free the discount is worth, so "25% off" can also read "about a week free".
    days_free_equivalent: applies ? Math.floor((promo.percent_off / 100) * 30 * months) : 0
  };
}

/** Verifies a `Stripe-Signature` header (t=timestamp,v1=hex HMAC-SHA256 of "t.payload"). */
function verifyStripeSignature(payload, header, secret, nowSeconds = Math.floor(Date.now() / 1000)) {
  if (!secret || !header) return false;
  const parts = String(header).split(',').map(part => part.split('='));
  const timestamp = (parts.find(([k]) => k === 't') || [])[1];
  const signatures = parts.filter(([k]) => k === 'v1').map(([, value]) => value);
  if (!timestamp || !signatures.length) return false;
  if (Math.abs(nowSeconds - Number(timestamp)) > SIGNATURE_TOLERANCE_SECONDS) return false;
  const expected = crypto.createHmac('sha256', secret).update(`${timestamp}.`).update(payload).digest();
  return signatures.some(sig => {
    const given = Buffer.from(sig, 'hex');
    return given.length === expected.length && crypto.timingSafeEqual(given, expected);
  });
}

function createBilling(db, config) {
  const promos = config.promotions || {};
  const links = { starter: config.stripeLinkStarter, growth: config.stripeLinkGrowth, pro: config.stripeLinkPro };

  /**
   * Plans with prices, features and (for a signed-in workspace) checkout links.
   * A bad promo code does not fail the whole response; it comes back as promo_error.
   */
  function pricing({ org = null, usage = null, promoCode = '' } = {}) {
    let promo = null;
    let promoError = null;
    if (promoCode) {
      try { promo = findPromo(promos, promoCode); } catch (err) { promoError = err.message; }
    }
    const plans = Object.values(PLANS).map(plan => {
      let upgradeUrl = null;
      if (org && links[plan.id]) {
        const url = new URL(links[plan.id]);
        url.searchParams.set('client_reference_id', org.id);
        if (promo && promo.plans.includes(plan.id)) url.searchParams.set('prefilled_promo_code', promo.code);
        upgradeUrl = url.toString();
      }
      const { floor_cents: _floor, ...shown } = plan; // the floor is our business, not the customer's
      return { ...shown, feature_names: plan.features.map(f => FEATURES[f]), quote: quote(plan, promo), upgrade_url: upgradeUrl };
    });
    const promoOut = promo && { code: promo.code, label: promo.label, percent_off: promo.percent_off,
      duration_months: promo.duration_months, plans: promo.plans, ends: promo.ends };
    return { current: org ? planFor(org).id : null, usage, plans, promo: promoOut || null, promo_error: promoError };
  }

  function handleWebhook(rawBody, signatureHeader) {
    if (!config.stripeWebhookSecret) throw new HttpError(503, 'Billing is not configured.');
    if (!verifyStripeSignature(rawBody, signatureHeader, config.stripeWebhookSecret)) {
      throw new HttpError(400, 'Invalid signature.');
    }
    let event;
    try { event = JSON.parse(rawBody.toString('utf8')); } catch { throw new HttpError(400, 'Invalid payload.'); }
    const object = (event.data && event.data.object) || {};

    if (event.type === 'checkout.session.completed') {
      const planId = PLAN_ALIASES[object.metadata && object.metadata.plan] || (object.metadata && object.metadata.plan);
      const plan = PLANS[planId];
      if (plan && plan.price_cents > 0 && object.client_reference_id && object.payment_status !== 'unpaid') {
        db.prepare('UPDATE orgs SET plan = ?, stripe_customer = ? WHERE id = ?')
          .run(plan.id, object.customer || null, object.client_reference_id);
        // A free-trial checkout legitimately charges 0 today; any other charge below the floor means a Stripe coupon
        // is set up with a bigger discount than promotions.json allows. The customer still gets their plan.
        if (typeof object.amount_total === 'number' && object.amount_total > 0 && object.amount_total < plan.floor_cents
          && config.logErrors !== false) {
          process.stderr.write(`[revenue-saas] warning: workspace ${object.client_reference_id} paid ${object.amount_total} cents `
            + `for ${plan.name}, below its floor of ${plan.floor_cents}. Check the coupon in Stripe.\n`);
        }
      }
    } else if (event.type === 'customer.subscription.deleted' && object.customer) {
      db.prepare("UPDATE orgs SET plan = 'free' WHERE stripe_customer = ?").run(object.customer);
    }
    return { received: true };
  }

  return { pricing, handleWebhook };
}

module.exports = {
  PLANS, FEATURES, planFor, hasFeature, cheapestPlanWith, loadPromotions, loadPromotionsFile, findPromo, quote,
  verifyStripeSignature, createBilling
};
