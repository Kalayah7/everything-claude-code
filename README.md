# Everything Claude Code

[![Stars](https://img.shields.io/github/stars/affaan-m/everything-claude-code?style=flat)](https://github.com/affaan-m/everything-claude-code/stargazers)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Shell](https://img.shields.io/badge/-Shell-4EAA25?logo=gnu-bash&logoColor=white)
![TypeScript](https://img.shields.io/badge/-TypeScript-3178C6?logo=typescript&logoColor=white)
![Markdown](https://img.shields.io/badge/-Markdown-000000?logo=markdown&logoColor=white)

**The complete collection of Claude Code configs from an Anthropic hackathon winner.**

Production-ready agents, skills, hooks, commands, rules, and MCP configurations evolved over 10+ months of intensive daily use building real products.

---

## The Guides

This repo is the raw code only. The guides explain everything.

<table>
<tr>
<td width="50%">
<a href="https://x.com/affaanmustafa/status/2012378465664745795">
<img src="https://github.com/user-attachments/assets/1a471488-59cc-425b-8345-5245c7efbcef" alt="The Shorthand Guide to Everything Claude Code" />
</a>
</td>
<td width="50%">
<a href="https://x.com/affaanmustafa/status/2014040193557471352">
<img src="https://github.com/user-attachments/assets/c9ca43bc-b149-427f-b551-af6840c368f0" alt="The Longform Guide to Everything Claude Code" />
</a>
</td>
</tr>
<tr>
<td align="center"><b>Shorthand Guide</b><br/>Setup, foundations, philosophy. <b>Read this first.</b></td>
<td align="center"><b>Longform Guide</b><br/>Token optimization, memory persistence, evals, parallelization.</td>
</tr>
</table>

| Topic | What You'll Learn |
|-------|-------------------|
| Token Optimization | Model selection, system prompt slimming, background processes |
| Memory Persistence | Hooks that save/load context across sessions automatically |
| Continuous Learning | Auto-extract patterns from sessions into reusable skills |
| Verification Loops | Checkpoint vs continuous evals, grader types, pass@k metrics |
| Parallelization | Git worktrees, cascade method, when to scale instances |
| Subagent Orchestration | The context problem, iterative retrieval pattern |

---

## Cross-Platform Support

This plugin now fully supports **Windows, macOS, and Linux**. All hooks and scripts have been rewritten in Node.js for maximum compatibility.

### Package Manager Detection

The plugin automatically detects your preferred package manager (npm, pnpm, yarn, or bun) with the following priority:

1. **Environment variable**: `CLAUDE_PACKAGE_MANAGER`
2. **Project config**: `.claude/package-manager.json`
3. **package.json**: `packageManager` field
4. **Lock file**: Detection from package-lock.json, yarn.lock, pnpm-lock.yaml, or bun.lockb
5. **Global config**: `~/.claude/package-manager.json`
6. **Fallback**: First available package manager

To set your preferred package manager:

```bash
# Via environment variable
export CLAUDE_PACKAGE_MANAGER=pnpm

# Via global config
node scripts/setup-package-manager.js --global pnpm

# Via project config
node scripts/setup-package-manager.js --project bun

# Detect current setting
node scripts/setup-package-manager.js --detect
```

Or use the `/setup-pm` command in Claude Code.

---

## What's Inside

This repo is a **Claude Code plugin** - install it directly or copy components manually.

```
everything-claude-code/
|-- .claude-plugin/   # Plugin and marketplace manifests
|   |-- plugin.json         # Plugin metadata and component paths
|   |-- marketplace.json    # Marketplace catalog for /plugin marketplace add
|
|-- agents/           # Specialized subagents for delegation
|   |-- planner.md           # Feature implementation planning
|   |-- architect.md         # System design decisions
|   |-- tdd-guide.md         # Test-driven development
|   |-- code-reviewer.md     # Quality and security review
|   |-- security-reviewer.md # Vulnerability analysis
|   |-- build-error-resolver.md
|   |-- e2e-runner.md        # Playwright E2E testing
|   |-- refactor-cleaner.md  # Dead code cleanup
|   |-- doc-updater.md       # Documentation sync
|   |-- design-researcher.md # Audience, facts, references -> design brief
|   |-- design-writer.md     # Writes the copy and builds the designed piece
|   |-- design-editor.md     # Reviews words and design; can block
|   |-- trading-*.md         # Trading agent build team (see "Trading Agent Team" below)
|   |-- company-*.md         # AI company team (see "AI Company" below)
|   |-- studio-*.md          # Faith studio team (see "Faith Studio" below)
|   |-- financial-advisor.md, finance-*.md  # Personal financial advisor team (see "Financial Advisor" below)
|   |-- fba-*.md             # Amazon FBA staff (see "Amazon FBA Business" below)
|
|-- skills/           # Workflow definitions and domain knowledge
|   |-- coding-standards/           # Language best practices
|   |-- backend-patterns/           # API, database, caching patterns
|   |-- frontend-patterns/          # React, Next.js patterns
|   |-- continuous-learning/        # Auto-extract patterns from sessions (Longform Guide)
|   |-- strategic-compact/          # Manual compaction suggestions (Longform Guide)
|   |-- tdd-workflow/               # TDD methodology
|   |-- security-review/            # Security checklist
|   |-- eval-harness/               # Verification loop evaluation (Longform Guide)
|   |-- verification-loop/          # Continuous verification (Longform Guide)
|   |-- trading-agent-development/  # Guardrails for building trading bots
|   |-- ai-company-operations/      # Operating rules for the AI company agents
|   |-- faith-studio-operations/    # Operating rules for the faith studio agents
|   |-- personal-finance-advising/  # Rules for the financial advisor agents
|   |-- fba-operations/             # Operating rules for the Amazon FBA staff
|
|-- commands/         # Slash commands for quick execution
|   |-- tdd.md              # /tdd - Test-driven development
|   |-- plan.md             # /plan - Implementation planning
|   |-- e2e.md              # /e2e - E2E test generation
|   |-- code-review.md      # /code-review - Quality review
|   |-- build-fix.md        # /build-fix - Fix build errors
|   |-- refactor-clean.md   # /refactor-clean - Dead code removal
|   |-- learn.md            # /learn - Extract patterns mid-session (Longform Guide)
|   |-- checkpoint.md       # /checkpoint - Save verification state (Longform Guide)
|   |-- verify.md           # /verify - Run verification loop (Longform Guide)
|   |-- setup-pm.md         # /setup-pm - Configure package manager (NEW)
|   |-- trading-team.md     # /trading-team - Run the trading agent build team
|   |-- company.md          # /company - Run the AI company
|   |-- studio.md           # /studio - Run the faith studio
|   |-- advisor.md          # /advisor - Run your personal financial advisor
|   |-- fba.md              # /fba - Run your Amazon FBA staff
|
|-- rules/            # Always-follow guidelines (copy to ~/.claude/rules/)
|   |-- security.md         # Mandatory security checks
|   |-- coding-style.md     # Immutability, file organization
|   |-- testing.md          # TDD, 80% coverage requirement
|   |-- git-workflow.md     # Commit format, PR process
|   |-- agents.md           # When to delegate to subagents
|   |-- performance.md      # Model selection, context management
|
|-- hooks/            # Trigger-based automations
|   |-- hooks.json                # All hooks config (PreToolUse, PostToolUse, Stop, etc.)
|   |-- memory-persistence/       # Session lifecycle hooks (Longform Guide)
|   |-- strategic-compact/        # Compaction suggestions (Longform Guide)
|
|-- scripts/          # Cross-platform Node.js scripts (NEW)
|   |-- lib/                     # Shared utilities
|   |   |-- utils.js             # Cross-platform file/path/system utilities
|   |   |-- package-manager.js   # Package manager detection and selection
|   |-- hooks/                   # Hook implementations
|   |   |-- session-start.js     # Load context on session start
|   |   |-- session-end.js       # Save state on session end
|   |   |-- pre-compact.js       # Pre-compaction state saving
|   |   |-- suggest-compact.js   # Strategic compaction suggestions
|   |   |-- evaluate-session.js  # Extract patterns from sessions
|   |-- setup-package-manager.js # Interactive PM setup
|
|-- tests/            # Test suite (NEW)
|   |-- lib/                     # Library tests
|   |-- hooks/                   # Hook tests
|   |-- run-all.js               # Run all tests
|
|-- contexts/         # Dynamic system prompt injection contexts (Longform Guide)
|   |-- dev.md              # Development mode context
|   |-- review.md           # Code review mode context
|   |-- research.md         # Research/exploration mode context
|
|-- examples/         # Example configurations and sessions
|   |-- CLAUDE.md           # Example project-level config
|   |-- user-CLAUDE.md      # Example user-level config
|   |-- trading-agent/      # Starter trading bot (backtester, risk manager, paper broker)
|   |-- ai-company/         # AI company workspace (plan, site, playbooks, revenue tracker)
|   |-- faith-studio/       # Faith studio workspace (journals, PDF builder, plan, revenue tracker)
|   |-- financial-advisor/  # Planning engine: budget, debt payoff, goals, retirement, check-ins
|   |-- fba-business/       # Amazon FBA workspace (deal checker, restock planner, profit tracker)
|
|-- mcp-configs/      # MCP server configurations
|   |-- mcp-servers.json    # GitHub, Supabase, Vercel, Railway, etc.
|
|-- marketplace.json  # Self-hosted marketplace config (for /plugin marketplace add)
```

---

## Trading Agent Team

A team of agents that helps you **build your own trading agent**, from income goal to a
paper-trading bot. Run it with:

```
/trading-team build "Help me make $2,000/month trading US ETFs with $60k"
```

| Agent | Job |
|---|---|
| `trading-strategist` | Turns the income goal into capital math and a testable strategy spec |
| `trading-quant-researcher` | Backtests with no look-ahead, real costs, and out-of-sample checks |
| `trading-risk-manager` | Sizing, loss limits, kill switches; **can veto deployment** |
| `trading-execution-engineer` | Paper → live-small → live-scaled order loop, broker adapter |
| `trading-compliance-auditor` | Secrets, order-path safety, PDT / wash-sale / ToS checks; **can block** |
| `trading-performance-monitor` | Live vs. backtest, progress to target, continue / reduce / halt |

Starter code (stdlib Python, tested) is in [`examples/trading-agent/`](examples/trading-agent/).
**No strategy guarantees a minimum monthly income.** The team's first step is to show how
much capital your target realistically needs. Not financial advice.

---

## AI Company

A team of 8 agents that runs a small services business toward a monthly goal
(default **$2,000/month net, verified, in pocket**). The default business is a Google review reply
service for local businesses ($149/month), with a $497 website upsell. Run it with:

```
/company launch "I'm in Tampa, FL. Start the company."
/company daily
```

| Agent | Job |
|---|---|
| `company-ceo` | Owns the goal, writes the weekly plan, decides keep / change / kill |
| `company-market-researcher` | Validates the niche and prices, builds qualified prospect lists |
| `company-offer-builder` | Offer, pricing, landing page, deliverable templates |
| `company-sales` | Value-first outreach drafts, follow-ups, call scripts, pipeline |
| `company-marketer` | Content, referrals, real case studies |
| `company-delivery` | Onboarding, review replies, profile posts, reports, client websites |
| `company-finance` | Ledger, verified net vs. goal, clients and contacts still needed |
| `company-compliance` | Anti-spam, FTC review rules, Google policy, privacy; **can block** |

The workspace is [`examples/ai-company/`](examples/ai-company/). The founder does only the
human-only steps (bank, Stripe, sending, calls, posting), listed in
[`FOUNDER-TODO.md`](examples/ai-company/FOUNDER-TODO.md). Progress counts only money the founder
has verified: `node examples/ai-company/scripts/company.js status`.

---

## Faith Studio

A team of 8 agents that runs a faceless digital-product business: **guided prayer journals for
hard seasons**, sold as printable PDFs (default goal **$5,000/month net, verified**). The founder
gives about 2 hours a week. Run it with:

```
/studio weekly
/studio produce be-still
```

| Agent | Job |
|---|---|
| `studio-director` | Owns the goal, writes the weekly plan, decides keep / change / kill |
| `studio-researcher` | Demand evidence, backlog ranking, product briefs |
| `studio-writer` | Writes each journal (verse references, reflections, prompts) |
| `studio-editor` | Scripture context, pastoral care, honest claims, policy; **can block** |
| `studio-merchandiser` | Listing copy, tags, PDF build, listing images, pins |
| `studio-marketer` | Pinterest schedule, email sequence, group-license drafts |
| `studio-customer-care` | Reply drafts, refund recommendations, product fixes |
| `studio-finance` | Ledger, verified net vs. goal, orders and visits still needed |

The workspace is [`examples/faith-studio/`](examples/faith-studio/). `studio.js build <slug>`
turns a product file into print-ready PDFs (US Letter and A4), listing images, pins and a copy
sheet. Scripture is looked up from a public-domain Bible by reference, never typed. The first
product, a 30-day journal, is included. The founder's steps are in
[`FOUNDER-TODO.md`](examples/faith-studio/FOUNDER-TODO.md), and the honest odds are in the
[business plan](examples/faith-studio/plan/business-plan.md).

---

## Financial Advisor

A personal financial advisor team that learns your numbers and goals, builds a
month-by-month plan to reach them, and checks your progress. Run it with:

```
/advisor start "Pay off my credit cards and save $25k for a house by 2030"
/advisor checkin
```

| Agent | Role |
|-------|------|
| `financial-advisor` | Lead: intake, profile, plan, monthly check-ins |
| `finance-debt-coach` | Payoff order, rate cuts, balance transfers and consolidation, done honestly |
| `finance-investment-guide` | Which account first, retirement limits, low-cost index allocations |
| `finance-plan-reviewer` | Checks every plan before you see it; can block |

The numbers come from a tested, dependency-free engine in `examples/financial-advisor/`
(`node scripts/advisor.js plan`). It follows a standard order: starter emergency fund,
employer match, high-interest debt, full emergency fund, goals, then retirement. For each
milestone it gives a date, and for each goal that is behind it shows what would close the gap.
Your profile and check-ins are git-ignored. Educational planning, not tax, legal, or
individualized investment advice.

---

## Amazon FBA Business

A staff of 8 agents that helps one owner run an Amazon FBA store toward $300 a week or $1,000 a
month in verified net profit. Run it with:

```
/fba start
/fba weekly
/fba check "price $30, cost $9, FBA fee $5"
```

| Agent | Role |
|-------|------|
| `fba-manager` | Owns the goal, weekly plan and the owner's task list |
| `fba-sourcer` | Product leads and wholesale supplier contacts |
| `fba-deal-analyst` | Profit after all fees, ROI, test quantity; **can block a buy** |
| `fba-compliance` | Approvals, authenticity, account health, claims; **can block anything** |
| `fba-inventory` | Reorders, slow stock, prep and shipment checklists |
| `fba-listing-pricing` | Price floors, Buy Box, listings, ads |
| `fba-customer-care` | Reply drafts, returns, feedback |
| `fba-finance` | Books and verified profit vs. goal |

The workspace is [`examples/fba-business/`](examples/fba-business/). Start with
[`OWNER-TODO.md`](examples/fba-business/OWNER-TODO.md); the honest odds are in the
[business plan](examples/fba-business/plan/business-plan.md). The staff never signs in to Amazon or
spends money.

---

## Installation

### Option 1: Install as Plugin (Recommended)

The easiest way to use this repo - install as a Claude Code plugin:

```bash
# Add this repo as a marketplace
/plugin marketplace add affaan-m/everything-claude-code

# Install the plugin
/plugin install everything-claude-code@everything-claude-code
```

Or add directly to your `~/.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "everything-claude-code": {
      "source": {
        "source": "github",
        "repo": "affaan-m/everything-claude-code"
      }
    }
  },
  "enabledPlugins": {
    "everything-claude-code@everything-claude-code": true
  }
}
```

This gives you instant access to all commands, agents, skills, and hooks.

---

### Option 2: Manual Installation

If you prefer manual control over what's installed:

```bash
# Clone the repo
git clone https://github.com/affaan-m/everything-claude-code.git

# Copy agents to your Claude config
cp everything-claude-code/agents/*.md ~/.claude/agents/

# Copy rules
cp everything-claude-code/rules/*.md ~/.claude/rules/

# Copy commands
cp everything-claude-code/commands/*.md ~/.claude/commands/

# Copy skills
cp -r everything-claude-code/skills/* ~/.claude/skills/
```

#### Add hooks to settings.json

Copy the hooks from `hooks/hooks.json` to your `~/.claude/settings.json`.

#### Configure MCPs

Copy desired MCP servers from `mcp-configs/mcp-servers.json` to your `~/.claude.json`.

**Important:** Replace `YOUR_*_HERE` placeholders with your actual API keys.

---

## Key Concepts

### Agents

Subagents handle delegated tasks with limited scope. Example:

```markdown
---
name: code-reviewer
description: Reviews code for quality, security, and maintainability
tools: Read, Grep, Glob, Bash
model: opus
---

You are a senior code reviewer...
```

### Skills

Skills are workflow definitions invoked by commands or agents:

```markdown
# TDD Workflow

1. Define interfaces first
2. Write failing tests (RED)
3. Implement minimal code (GREEN)
4. Refactor (IMPROVE)
5. Verify 80%+ coverage
```

### Hooks

Hooks fire on tool events. Example - warn about console.log:

```json
{
  "matcher": "tool == \"Edit\" && tool_input.file_path matches \"\\\\.(ts|tsx|js|jsx)$\"",
  "hooks": [{
    "type": "command",
    "command": "#!/bin/bash\ngrep -n 'console\\.log' \"$file_path\" && echo '[Hook] Remove console.log' >&2"
  }]
}
```

### Rules

Rules are always-follow guidelines. Keep them modular:

```
~/.claude/rules/
  security.md      # No hardcoded secrets
  coding-style.md  # Immutability, file limits
  testing.md       # TDD, coverage requirements
```

---

## Running Tests

The plugin includes a comprehensive test suite:

```bash
# Run all tests
node tests/run-all.js

# Run individual test files
node tests/lib/utils.test.js
node tests/lib/package-manager.test.js
node tests/hooks/hooks.test.js
node tests/company/company.test.js
```

---

## Contributing

**Contributions are welcome and encouraged.**

This repo is meant to be a community resource. If you have:
- Useful agents or skills
- Clever hooks
- Better MCP configurations
- Improved rules

Please contribute! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Ideas for Contributions

- Language-specific skills (Python, Go, Rust patterns)
- Framework-specific configs (Django, Rails, Laravel)
- DevOps agents (Kubernetes, Terraform, AWS)
- Testing strategies (different frameworks)
- Domain-specific knowledge (ML, data engineering, mobile)

---

## Background

I've been using Claude Code since the experimental rollout. Won the Anthropic x Forum Ventures hackathon in Sep 2025 building [zenith.chat](https://zenith.chat) with [@DRodriguezFX](https://x.com/DRodriguezFX) - entirely using Claude Code.

These configs are battle-tested across multiple production applications.

---

## Important Notes

### Context Window Management

**Critical:** Don't enable all MCPs at once. Your 200k context window can shrink to 70k with too many tools enabled.

Rule of thumb:
- Have 20-30 MCPs configured
- Keep under 10 enabled per project
- Under 80 tools active

Use `disabledMcpServers` in project config to disable unused ones.

### Customization

These configs work for my workflow. You should:
1. Start with what resonates
2. Modify for your stack
3. Remove what you don't use
4. Add your own patterns

---

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=affaan-m/everything-claude-code&type=Date)](https://star-history.com/#affaan-m/everything-claude-code&Date)

---

## Links

- **Shorthand Guide (Start Here):** [The Shorthand Guide to Everything Claude Code](https://x.com/affaanmustafa/status/2012378465664745795)
- **Longform Guide (Advanced):** [The Longform Guide to Everything Claude Code](https://x.com/affaanmustafa/status/2014040193557471352)
- **Follow:** [@affaanmustafa](https://x.com/affaanmustafa)
- **zenith.chat:** [zenith.chat](https://zenith.chat)

---

## License

MIT - Use freely, modify as needed, contribute back if you can.

---

**Star this repo if it helps. Read both guides. Build something great.**
