<p align="center">
  <img src="docs/img/ai-agents-title.svg" alt="AI Agents" width="680">
</p>

A reusable AI agent framework designed to be bootstrapped into any software project.
Provides a structured spec-driven pipeline with multi-agent support, harness engineering,
and domain-scoped skills for Claude, Codex, Gemini and Copilot — keeping token usage minimal by
loading only the context relevant to each task.

It also brings a dev team: **Cody** and the crew of seven specialists that work with him, installed in your repo, and a
wizard, [`/cody-config`](#set-up-cody-for-your-project--cody-config), that tunes them to your project.

<p align="center">
  <img src="docs/img/cody-team.png" alt="Cody and his crew: Argus, Heracles, Clio and Artemis behind; Ariadne, Cody, Aegis and Keryx in front" width="860">
</p>

<p align="center">
  <sub>Cody · Artemis (explore) · Clio (specs) · Heracles (tests) · Ariadne (debug) · Argus (review) · Aegis (secure) · Keryx (release)</sub>
</p>

[Meet the team](#meet-the-team)

---

## Install

Run this from inside **any project** you want to set up:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh)
```

With options:

```bash
# Only Claude
bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh) --agent claude

# Specific target folder
bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh) --target /path/to/project

# All agents, symlink mode (updates automatically when this repo changes)
bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh) --agent all --mode link

# Choose Cody's memory without being asked: project (default) | engram | none
bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh) --memory engram
```

From a terminal the installer asks which memory Cody should use (project files, Engram or none).

After install, open the project in your agent and run `/scan` to get started, then `/cody-config` to set Cody up for the
project (see below).

---

## Set up Cody for your project — `/cody-config`

**`/cody-config` is a setup wizard for Cody and his crew.** You run it once after installing, and again when the project
changes. In a short conversation it configures Cody, asks about your project, and then adjusts each specialist to match.
Nothing is edited until you confirm one table.

### What it is for

Out of the box every project gets the same team. A weekend prototype and an app that handles payments do not need the
same amount of review, and the settings that change that (model, effort, limits, tools, permissions) are hidden as
comments inside eight agent files per brand. `/cody-config` solves three things:

- **You do not edit agent files by hand.** Model, effort, limits, tools, permissions, memory and style are asked as
  questions, and Cody can also become the agent you talk to on every session.
- **The team fits the project.** It asks about priority, stage, tests, team size and freedom, and sets each specialist
  accordingly: who reviews what, who may edit, which model each one uses, who stays off.
- **Your choices survive.** The installer overwrites agent files, so your answers are saved in `.ai/crew.config`
  (commit it). After a reinstall, `cody-config apply` puts them back.

### A conversation, for example

An illustration of the flow, not a real transcript:

```
You    /cody-config
Cody   Let's set me up. Which model and how much effort should I use?
You    The strongest one, high effort
Cody   Should I be the agent you talk to on every session?
You    Yes
Cody   What matters most here: economy, balanced or quality?   And the stage: prototype, production or regulated?
You    Quality. It handles payments, so regulated.
Cody   Tests: strong, some or few?   Solo or a team?   Ask before each edit, or let the crew edit?
You    Few tests, solo, ask first.
Cody   Here is what I propose for me and the seven specialists:
       a table, one row per agent, with the change and why.        Apply it?
You    Yes
Cody   Done. Settings applied and the profile saved in .ai/crew.config.
```

### What your answers change

Cody reads the profile at the start of each session and uses it when routing work:

| You said | Cody does |
|---|---|
| `stage=regulated` | Calls Aegis on every change |
| `tests=few` | Calls Heracles on every task |
| `team=solo` | Calls Keryx only when asked |
| `stage=prototype` and `priority=economy` | Skips Aegis and Keryx unless asked |

The profile is a hint: it never overrides what you ask for in a session. In `.ai/crew.config` it looks like this:

```
[profile]
priority=quality
stage=regulated
tests=few
team=solo
autonomy=ask
```

### The five steps

| Step | What happens |
|---|---|
| 1. Cody | Model, effort, limits, tools, permissions, style and memory, in a few short rounds |
| 2. Default agent | Make Cody the agent you talk to on every session |
| 3. Your project | Priority (economy, balanced, quality), stage (prototype, production, regulated), how good the tests are, solo or team, how much freedom the crew gets, a free note |
| 4. Proposal | One table with the settings for Cody and each specialist. Nothing changes until you confirm it |
| 5. Apply and check | It edits only the lines in the table, saves `.ai/crew.config` and reports what changed |

You can turn a specialist off, only when you ask for it. Claude and Gemini block the agent in their settings. On Copilot
Cody can no longer pick it by himself. On Codex there is no off switch, so the wizard offers to delete its file. Cody then
falls back to a general agent or does the task himself, and says so.

### How to run it

| Brand | Command |
|---|---|
| Claude, Codex, Gemini | `/cody-config`, or ask Cody: "run cody-config" |
| Copilot | Paste `.copilot/commands/cody-config.md` into Copilot Chat (Agent mode) |

Pass `cody`, `crew`, `show` or `apply` to run only that part: Cody's own settings, the crew tuning, print the current
settings, or re-apply `.ai/crew.config` after a reinstall. Default agent: on Claude it is a real setting
(`"agent": "cody"`); on the other brands it is an instruction Cody's file carries, not a switch.

---

## The problem this solves

Most AI agent setups load the entire project context on every call. As a project grows,
this becomes expensive and noisy. This kit solves that with **domain skills**: each skill
loads only the section of the project context it needs.

```
Without this kit:        With this kit:
─────────────────────    ──────────────────────────────
Every task loads:        Backend task loads:
  - Full stack info        - [context.backend] only
  - Frontend config        ~300 words, not 3000
  - DB schemas
  - CI/CD pipelines
  - All standards
  (~3000 words)
```

---

## How it works

### 1. One context file, five domain sections

After running `/scan`, the file `.ai/project-context.md` contains a global summary and
five independently loadable domain sections:

```
.ai/project-context.md
├── Metadata / Stack / Architecture   (global — loaded by /scan and /spec)
├── [context.backend]    ← loaded by backend skill only
├── [context.frontend]   ← loaded by frontend skill only
├── [context.data]       ← loaded by data skill only
├── [context.testing]    ← loaded by testing skill only
└── [context.devops]     ← loaded by devops skill only
```

### 2. Active spec pointer — .ai/current

Every spec-related command reads `.ai/current` automatically.
No need to pass file paths between commands.

```
.ai/
├── project-context.md     ← populated by /scan
├── current                ← "specs/features/checkout-flow"  (set by /spec)
├── log/
│   └── session.log        ← audit trail (populated by /harness hooks)
└── scripts/
    └── on-session-end.sh  ← runs after every Claude Code session

specs/
├── features/
│   ├── checkout-flow/
│   │   ├── spec.md        ← created by /spec
│   │   ├── plan.md        ← created by /plan
│   │   ├── tasks.md       ← created by /tasks
│   │   └── review.md      ← created by /review
│   └── user-auth/
│       └── spec.md
└── bugs/
    └── payment-timeout/
        └── spec.md        ← created by /fix --trace
```

Use `/switch` to change the active spec. Use `/status` to see where you are in the pipeline.

### 3. Domain skills — available for all 3 agents

Each skill tells the agent exactly what to load and what to ignore.
Skills are tuned per agent: Claude for broad implementation, Codex for focused code
generation, Gemini for analysis and design.

| Skill | Domain | Claude | Codex | Gemini |
|---|---|---|---|---|
| `backend` | API, services, auth | implement | implement | analyze / review |
| `frontend` | UI, components, state | implement | implement | analyze / review |
| `data` | DB, migrations, models | implement | implement | analyze / review |
| `testing` | Tests, coverage, CI | implement | implement | strategy / gaps |
| `devops` | CI/CD, infra, secrets | implement | implement | analyze / review |

Create project-specific skills at any time with `/skill <name> <domain>`.

### 4. Commands — the full pipeline

#### Pipeline commands

| Command | Invoke as | Input | Output |
|---|---|---|---|
| `scan.md` | `/scan` | Repo (optional domain) | `.ai/project-context.md` |
| `spec.md` | `/spec` | Feature description | `specs/features/<slug>/spec.md` + sets `.ai/current` |
| `plan.md` | `/plan` | auto from `.ai/current` | `specs/features/<slug>/plan.md` |
| `tasks.md` | `/tasks` | auto from `.ai/current` | `specs/features/<slug>/tasks.md` |
| `implement.md` | `/implement` | auto from `.ai/current` | Code changes + progress report |
| `review.md` | `/review` | auto from `.ai/current` | `specs/<type>/<slug>/review.md` |
| `fix.md` | `/fix` | Bug description + file(s) | Fixed code + root cause |
| `skill.md` | `/skill` | Name + domain | `.claude/skills/<name>/SKILL.md` |

#### Navigation & ops commands

| Command | Invoke as | Input | Output |
|---|---|---|---|
| `status.md` | `/status` | none | Inline pipeline snapshot (read-only) |
| `switch.md` | `/switch` | Spec slug (optional) | Updates `.ai/current` |
| `harness.md` | `/harness` | `--minimal` or `--full` | `.claude/settings.json` + `.ai/log/` |

### 5. Harness integration (Claude Code)

`/harness` wires the Claude Code harness into the project:

```
.claude/settings.json    ← PostToolUse hooks log every file edit
                            Stop hook runs on-session-end.sh
                            Domain-scoped permissions (--full)
.ai/log/session.log      ← audit trail: timestamp | EDIT | filepath
.ai/scripts/
└── on-session-end.sh    ← customize: run tests, lint, auto-commit
```

Run `/harness` once per project. After that, hooks fire automatically every session —
no manual steps needed.

---

## Meet the team

You do not get one agent. You get a small dev team that lives in your repo. **Cody** is the lead and the only one you
talk to: Cody plans, writes code, hands each job to the right specialist and checks what comes back.

```
                                     YOU
                                      |  you only talk to Cody
                                      v
                               +-------------+
                               |     CODY    | plans, decides, writes code
                               |    (lead)   | checks all that comes back
                               +------+------+
                                      |
     +----------+----------+----------+----------+----------+----------+
     |          |          |          |          |          |          |
     v          v          v          v          v          v          v
  ARTEMIS     CLIO     HERACLES    ARIADNE     ARGUS      AEGIS      KERYX
 explores    writes     writes     traces     reviews    guards    docs and
 the code     specs      tests      bugs      changes   security    PR text
```

| | Teammate | What they do | May edit |
|---|---|---|---|
| 🧑‍💻 | **Cody** | Lead. Plans, decides, writes code and talks to you | the code |
| 🔭 | **Artemis** | Explores the code: where things are, what a change would touch | nothing |
| 📝 | **Clio** | Turns a request into a spec with numbered acceptance criteria | `specs/`, `.ai/current` |
| 🧪 | **Heracles** | Writes and runs tests, at least one per criterion | test files |
| 🐛 | **Ariadne** | Reproduces a bug and finds its root cause, without fixing it | nothing |
| 🔎 | **Argus** | Reviews a change against the spec: green, amber or red | `review.md` |
| 🔒 | **Aegis** | Looks for security problems | nothing |
| 📣 | **Keryx** | Changelog, docs, decision records and PR text | docs |

### How a feature moves through the team

```
SPEC -> OK? -> RESEARCH -> PLAN -> OK? -> BUILD -> TEST     -> REVIEW -> SHIP
Clio    you    Artemis     Cody    you    Cody     Heracles    Argus     Keryx

REVIEW red or amber -> new tasks -> BUILD -> TEST -> REVIEW again
Ariadne joins when something fails. Aegis joins when a change touches auth,
input, data or infrastructure.
```

### A day with the team

An illustration of the flow, not a real transcript:

```
YOU       I want free shipping above a minimum amount.
CODY      Clio, write the spec.
CLIO      Spec written. Three open questions, each with my recommendation.
CODY      (to you) Before we plan: a coupon code or automatic? Default: code.
YOU       Use the defaults.
CODY      Artemis, where does shipping live? Heracles, tests for AC1 to AC7.
ARTEMIS   Nothing yet: no cart, no shipping model in this repo.
HERACLES  Tests written, at least one per criterion.
CODY      (builds the feature)
ARGUS     Verdict: amber. AC5 is implemented but has no test.
CODY      Heracles, cover AC5. Argus, once more.
ARGUS     Verdict: green.
KERYX     Changelog entry and PR text are ready.
CODY      (to you) Done. What changed, who did what, and what I did not verify.
```

### House rules

- **You only talk to Cody.** The crew answers to Cody, who reports to you in one voice and says who did what.
- **Everyone gets only the tools of their job.** Artemis cannot edit a file, Argus writes only `review.md`, Heracles
  edits only tests. Claude, Gemini and Copilot enforce it; on Codex these are rules the agent follows.
- **Nobody grades their own homework.** The reviewer never writes the code it judges.
- **Specs first.** Cody stops for your approval twice, after the spec and after the plan and tasks. You can waive both.
- **Nobody commits, pushes or publishes unless you ask.**
- **A report is a claim, not proof.** Cody reads the diff and runs the validation before calling a task done.

### Calling Cody

Bootstrap installs the whole team for every selected brand.

| Brand | Agent file | How to call Cody | Delegation |
|---|---|---|---|
| Claude | `.claude/agents/cody.md` | `claude --agent cody`, or `"agent": "cody"` in `.claude/settings.json` | Agent tool |
| Codex | `.codex/agents/cody.toml` | "Cody, ..." | Codex subagents |
| Gemini | `.gemini/agents/cody.md` | "Cody, ..." (without `@`) | From the main session only: Gemini subagents cannot call other agents |
| Copilot | `.github/agents/cody.agent.md` | Agent picker | `agent` tool, where the surface allows it |

Run Cody as the **main agent** of the session. If you ask Claude to "use cody", it runs as a subagent: you only see
its final report, you cannot talk to it while it works, and it may not be able to delegate.

Cody asks your name once and remembers it (memory: project files, Engram or none, chosen in the installer), and is
creative and icon-rich by default (`style=plain` to quiet it). Both live in `.ai/cody.config`.

**Make it yours with `/cody-config`.** It is the wizard that sets Cody up and tunes the crew to your project: see
[Set up Cody for your project](#set-up-cody-for-your-project--cody-config). Prefer to edit by hand? Each agent file lists
its options commented out, ready to uncomment. The crew files are generated from one source each by
`.AIAgents/scripts/build-agents.py`.

Cody follows **SDD (spec-driven development)** with the same workflow steps: it reads `.ai/current` and the spec files
to know the current stage, so it can resume; every task lists the acceptance criteria it covers and keeps its status in
`tasks.md`; a red or amber review creates new tasks and is reviewed again; if the requirement changes, the spec changes
first. Handoff between brands goes through `.ai/current` and `specs/`, and Cody runs another vendor's CLI only if you ask.

📖 Full guide (the crew, settings you can change, memory, Engram): [`.AIAgents/CODY.md`](.AIAgents/CODY.md)

---

## Recommended workflow

### New project setup

```
1. bootstrap / install  →  copy commands + skills into project
2. /scan                →  populate .ai/project-context.md
3. /harness             →  set up hooks, audit log, domain permissions (Claude Code)
```

### New feature — single agent

```
4. /spec <description>  →  specs/features/<slug>/  +  .ai/current set
5. /plan                →  reads .ai/current automatically
6. /tasks               →  reads .ai/current automatically
7. /implement           →  executes tasks with TodoWrite + parallel sub-agents
8. /review              →  validates acceptance criteria: ✅ green / ⚠️ amber / ❌ red
```

### New feature — multi-agent

```
4. Gemini:  /spec       →  requirements analysis, creates spec.md + Handoff block
5. Claude:  /plan       →  architecture decisions, reads spec.md via .ai/current
6. Claude:  /tasks      →  dependency graph, parallelizable domain batches
7. Codex:   /implement  →  focused code generation per domain task
8. Gemini:  /review     →  gap analysis between spec intent and implementation
```

All agents share `.ai/project-context.md` and `specs/<type>/<slug>/`.
The `## Handoff` block at the end of every `spec.md` tells the next agent who picks up
and at what confidence level — no context needs to be re-explained.

### Bug fix

```
/fix <description> <file>          →  minimal fix, domain auto-detected
/fix <description> <file> --trace  →  fix + creates specs/bugs/<slug>/ for traceability
```

### Navigation

```
/status   →  stage, task counts, quality gates, recent activity, next step
/switch   →  list all specs + progress, or switch to a named spec instantly
```

---

## Agent roles

| Agent | Strength | Best for | Commands |
|---|---|---|---|
| **Claude** | Broad reasoning, orchestration, harness | Full pipeline, multi-file features, sub-agent spawning | all commands |
| **Codex** | Focused code generation | Domain-scoped implementation, tests, migrations | `/implement` `/fix` `/scan` `/spec` `/review` `/status` `/switch` |
| **Gemini** | Requirements analysis, gap detection | Spec writing, readiness review, code review | `/spec` `/implement` `/review` `/status` `/switch` |

### Multi-agent handoff

```
spec.md always ends with:

  ## Handoff
  - Spec owner: Gemini
  - Plan agent: Claude
  - Implementation agent: Codex
  - Spec confidence: high
  - Blocking questions: none
  - Ready for /plan: yes
```

Any agent can pick up where another left off — just open the project and run the next command.
`.ai/current` tells every command where the active spec lives.

---

## Supported agents

After bootstrap, each agent reads from the **project root**:

| Agent | Commands path | Skills path |
|---|---|---|
| Claude | `.claude/commands/` | `.claude/skills/` |
| Codex | `.codex/commands/` | `.codex/skills/` |
| Gemini | `.gemini/commands/` | `.gemini/skills/` |

Shared files: `.ai/project-context.md`, `.ai/current`, `specs/`.

---

## Getting started

### Option 1 — Install via curl (recommended)

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh)
```

### Option 2 — Bootstrap manually (if you cloned this repo)

```bash
./.AIAgents/scripts/bootstrap-commands.sh --repo /path/to/your/project
```

### Options

```
--agent AGENT   claude | codex | gemini | copilot | all  (default: all)
--mode  MODE    copy | link                    (default: copy)
--memory MODE   project | engram | none        (Cody memory; default: asks, or project without a terminal)
--target PATH   target project path            (install.sh only)
--repo  PATH    target project path            (bootstrap-commands.sh only)
```

`copy` — standalone files. `link` — symlinks; updating this repo updates all linked projects.

### What gets installed

```
<your-project>/
├── .claude/
│   ├── commands/    ← scan spec plan tasks implement review fix skill
│   │                  status switch harness
│   └── skills/      ← backend  frontend  data  testing  devops
├── .codex/
│   ├── commands/    ← scan spec plan tasks implement review fix skill
│   │                  status switch
│   └── skills/      ← backend  frontend  data  testing  devops
├── .gemini/
│   ├── commands/    ← scan spec plan tasks implement review fix skill
│   │                  status switch
│   └── skills/      ← backend  frontend  data  testing  devops
├── .ai/
│   └── project-context.md
├── specs/
│   ├── features/
│   └── bugs/
├── CLAUDE.md
├── AGENTS.md
└── GEMINI.md
```

### First session

```
1. /scan              →  scan repo, populate .ai/project-context.md
2. /harness           →  wire hooks + audit log (Claude Code, run once)
3. /spec <feature>    →  creates specs/features/<slug>/ + sets .ai/current
4. /plan              →  no args needed — reads .ai/current
5. /tasks             →  no args needed
6. /implement         →  no args needed — TodoWrite + parallel sub-agents
7. /review            →  validate acceptance criteria, save review.md
```

Check progress at any time: `/status`
Switch to another spec: `/switch`

---

## Repository structure

### Source (this repo)

```
.AIAgents/
├── COMMANDS.md
├── ROUTING.md
├── CODY.md
├── _shared/
│   ├── agents/src/        # one source per crew agent (artemis, argus, heracles, ...)
│   └── templates/
│       ├── project-context-template.md
│       ├── command-template.md
│       ├── skill-template.md
│       └── spec-template.md
│
├── Claude/
│   ├── commands/
│   │   ├── scan.md        harness.md
│   │   ├── spec.md        review.md
│   │   ├── plan.md        status.md
│   │   ├── tasks.md       switch.md
│   │   ├── implement.md   skill.md
│   │   └── fix.md
│   └── skills/
│       ├── backend/SKILL.md
│       ├── frontend/SKILL.md
│       ├── data/SKILL.md
│       ├── testing/SKILL.md
│       └── devops/SKILL.md
│
├── Codex/
│   ├── commands/
│   │   ├── scan.md        review.md
│   │   ├── spec.md        status.md
│   │   ├── plan.md        switch.md
│   │   ├── tasks.md       skill.md
│   │   ├── implement.md
│   │   └── fix.md
│   └── skills/
│       ├── backend/SKILL.md
│       ├── frontend/SKILL.md
│       ├── data/SKILL.md
│       ├── testing/SKILL.md
│       └── devops/SKILL.md
│
├── Gemini/
│   ├── commands/
│   │   ├── scan.md        review.md
│   │   ├── spec.md        status.md
│   │   ├── plan.md        switch.md
│   │   ├── tasks.md       skill.md
│   │   ├── implement.md   (readiness review mode)
│   │   └── fix.md
│   └── skills/
│       ├── backend/SKILL.md
│       ├── frontend/SKILL.md
│       ├── data/SKILL.md
│       ├── testing/SKILL.md
│       └── devops/SKILL.md
│
└── scripts/
    ├── bootstrap-commands.sh
    └── build-agents.py     # generates the crew agents for every brand
```

---

## Extending the kit

### Add a custom skill for your project

```bash
/skill <name> <domain>
```

The command reads your project context and generates a `SKILL.md` specific to your stack —
not a generic template.

### Add a new shared skill (across all projects)

1. Create `Claude/skills/<name>/SKILL.md`, mirror in `Codex/` and `Gemini/`.
2. Re-run bootstrap to deploy.

### Add a new command

1. Create `Claude/commands/<name>.md` from `_shared/templates/command-template.md`.
2. Mirror in `Codex/commands/` and `Gemini/commands/` as needed.
3. Re-run bootstrap to deploy.

---

## Design principles

- **Minimal context per call** — skills load only what they need, not the full project
- **Evidence-based context** — `/scan` extracts facts from the repo, not assumptions
- **Active spec pointer** — `.ai/current` keeps all pipeline commands in sync without passing paths
- **Structured for handoff** — every spec ends with a `## Handoff` block so any agent can resume
- **Harness-native** — `/harness` integrates with Claude Code hooks for automatic auditing
- **Composable** — commands and skills are independent; use only what fits your workflow
- **Portable** — plain Markdown files, works with any agent that reads files
- **Transparent** — every assumption is marked, every open question is surfaced
