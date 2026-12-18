#!/usr/bin/env node
/**
 * Financial advisor CLI.
 *
 *   node scripts/advisor.js init                     Copy the example profile to my-profile.json
 *   node scripts/advisor.js plan [--out plan.md]     Full plan (Markdown) from your profile
 *   node scripts/advisor.js health                   Quick snapshot and flags
 *   node scripts/advisor.js debt --extra 300         Avalanche vs snowball comparison
 *   node scripts/advisor.js goal --target 20000 --saved 2000 --months 36 [--rate 0.04]
 *   node scripts/advisor.js goal --target 20000 --saved 2000 --monthly 450 [--rate 0.04]
 *   node scripts/advisor.js checkin                  Save a progress snapshot and compare
 *
 * Common flags: --profile <file> (default my-profile.json), --json
 * Your profile and check-in log are git-ignored. They stay on your machine.
 */

const fs = require('fs');
const path = require('path');
const lib = require('./lib');
const { renderPlan, renderCheckin } = require('./render');

const ROOT = path.join(__dirname, '..');

function parseArgs(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const key = a.slice(2);
      const next = argv[i + 1];
      if (next === undefined || next.startsWith('--')) {
        out[key] = true;
      } else {
        out[key] = next;
        i += 1;
      }
    } else {
      out._.push(a);
    }
  }
  return out;
}

function numberArg(args, key, { required = false, fallback } = {}) {
  if (args[key] === undefined) {
    if (required) throw new Error(`--${key} is required`);
    return fallback;
  }
  const v = Number(args[key]);
  if (!Number.isFinite(v)) throw new Error(`--${key} must be a number`);
  return v;
}

function loadProfile(args, root) {
  const file = path.resolve(root, args.profile || 'my-profile.json');
  if (!fs.existsSync(file)) {
    throw new Error(`No profile at ${file}. Run "node scripts/advisor.js init" and fill in your numbers.`);
  }
  let profile;
  try {
    profile = JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (err) {
    throw new Error(`${file} is not valid JSON: ${err.message}`);
  }
  return { file, profile };
}

function run(argv, { root = ROOT, write = (s) => process.stdout.write(s) } = {}) {
  const args = parseArgs(argv);
  const cmd = args._[0] || 'help';
  const print = (s) => write(`${s}\n`);

  switch (cmd) {
    case 'init': {
      const dest = path.resolve(root, args.profile || 'my-profile.json');
      if (fs.existsSync(dest) && !args.force) {
        print(`${dest} already exists. Edit it, or pass --force to start over.`);
        return 1;
      }
      fs.copyFileSync(path.join(ROOT, 'profile.example.json'), dest);
      print(`Created ${dest}. Replace the example numbers with yours, then run: node scripts/advisor.js plan`);
      return 0;
    }
    case 'plan': {
      const { profile } = loadProfile(args, root);
      const plan = lib.buildPlan(profile);
      if (args.json) { print(JSON.stringify(plan, null, 2)); return 0; }
      const md = renderPlan(plan);
      if (args.out) {
        const out = path.resolve(root, args.out);
        fs.mkdirSync(path.dirname(out), { recursive: true });
        fs.writeFileSync(out, md);
        print(`Plan written to ${out}`);
      } else {
        print(md);
      }
      return 0;
    }
    case 'health': {
      const { profile } = loadProfile(args, root);
      const h = lib.healthCheck(lib.normalizeProfile(profile));
      if (args.json) { print(JSON.stringify(h, null, 2)); return 0; }
      print(`Surplus ${lib.fmt(h.surplus)}/month | savings rate ${lib.pct(h.savingsRate)} | net worth ${lib.fmt(h.netWorth)} | debt ${lib.fmt(h.debtTotal)} | emergency ${h.emergencyMonthsCovered.toFixed(1)} months`);
      for (const f of h.flags) print(`- ${f.level.toUpperCase()}: ${f.text}`);
      return 0;
    }
    case 'debt': {
      const { profile } = loadProfile(args, root);
      const p = lib.normalizeProfile(profile);
      const extra = numberArg(args, 'extra', { fallback: Math.max(0, lib.healthCheck(p).surplus) });
      const results = ['avalanche', 'snowball'].map((s) => lib.debtPayoff(p.debts.filter((d) => d.balance > 0), extra, s));
      if (args.json) { print(JSON.stringify(results, null, 2)); return 0; }
      print(`Extra payment: ${lib.fmt(extra)}/month on top of minimums`);
      for (const r of results) {
        const when = r.months === null ? 'not within 50 years' : `${r.months} months (${lib.addMonths(p.asOf, r.months)})`;
        print(`- ${r.strategy}: debt-free in ${when}, interest ${lib.fmt(r.totalInterest)}, order: ${r.order.map((o) => `${o.name} (month ${o.month})`).join(', ')}`);
      }
      return 0;
    }
    case 'goal': {
      const target = numberArg(args, 'target', { required: true });
      const saved = numberArg(args, 'saved', { fallback: 0 });
      const rate = numberArg(args, 'rate', { fallback: 0 });
      if (args.months !== undefined) {
        const months = numberArg(args, 'months');
        print(`Save ${lib.fmt(lib.requiredMonthly(target, saved, months, rate))}/month for ${months} months to reach ${lib.fmt(target)}.`);
        return 0;
      }
      const monthly = numberArg(args, 'monthly', { required: true });
      const m = lib.monthsToGoal(target, saved, monthly, rate);
      print(m === null
        ? `At ${lib.fmt(monthly)}/month you will not reach ${lib.fmt(target)} within 50 years.`
        : `At ${lib.fmt(monthly)}/month you reach ${lib.fmt(target)} in ${m} months (${(m / 12).toFixed(1)} years).`);
      return 0;
    }
    case 'checkin': {
      const { profile } = loadProfile(args, root);
      const logFile = path.resolve(root, args.log || 'checkins.json');
      const log = fs.existsSync(logFile) ? JSON.parse(fs.readFileSync(logFile, 'utf8')) : [];
      const snap = lib.snapshot(profile);
      const prior = log.filter((x) => x.date !== snap.date);
      const previous = prior.length > 0 ? prior[prior.length - 1] : null;
      fs.writeFileSync(logFile, `${JSON.stringify([...prior, snap], null, 2)}\n`);
      print(renderCheckin(lib.compareCheckins(previous, snap)));
      return 0;
    }
    default:
      print(fs.readFileSync(__filename, 'utf8').split('*/')[0].replace(/^#!.*\n\/\*\*\n?/, '').replace(/^ \* ?/gm, ''));
      return cmd === 'help' ? 0 : 1;
  }
}

module.exports = { run, parseArgs };

if (require.main === module) {
  try {
    process.exitCode = run(process.argv.slice(2));
  } catch (err) {
    process.stderr.write(`Error: ${err.message}\n`);
    process.exitCode = 1;
  }
}
