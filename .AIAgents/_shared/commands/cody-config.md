---
id: cody-config
description: Wizard to configure Cody and tune his crew to the project. Asks about model, effort, limits, tools, permissions, memory, style and whether Cody is the default agent, then interviews you about the project and proposes settings for each crew agent. Use it when the user wants to change how Cody or the crew work, or to set up Cody after installing.
arguments: cody (only Cody's settings) | crew (only the crew tuning) | show (print current settings) | apply (re-apply .ai/crew.config after a reinstall). No argument = full wizard.
output: Edits to the agent files, .ai/cody.config and .ai/crew.config, plus the default-agent setting. Nothing else.
usage: Paste this prompt into Copilot Chat, in Agent mode
---
## Goal

Let the user set up Cody and the crew without opening a single agent file. Two parts:

1. **Cody's own settings**: every optional setting that ships commented out in his agent file, plus whether Cody is the default agent.
2. **Crew tuning**: ask about the project and the way the user works, then propose settings for each crew agent
   (artemis, clio, heracles, ariadne, argus, aegis, keryx) that fit.

The user decides. You propose, they confirm, then you apply.

## Rules

- Change nothing before the user has seen the table of changes (step 4) and said yes. `show` never changes anything.
- If the request already contains an answer (for example "use opus, high effort"), do not ask that question again.
- Ask in rounds of at most four questions. Give two to four options, your recommendation first and marked "(Recommended)".
  Reply in the user's language.
- Never invent a value. Use only values listed in "Settings reference". For a model id that is not listed, ask the user
  for it. If you are unsure that a setting exists in the user's version of the tool, say so and leave it out.
- Edit only the lines you are changing. Keep every other line, the comments, the body and the generated crew block
  of the agent file exactly as they are.
- A crew agent that cannot edit files keeps it that way: never add an edit or shell tool to `artemis`, `ariadne` or
  `aegis`, never widen `argus`, `heracles`, `clio` or `keryx` beyond the folders their role allows. If the user asks
  for it anyway, say that it breaks the role and ask once more.
- Never write secrets (tokens, keys) into an agent file or into `.ai/crew.config`. Reference an environment variable instead.
- Do not offer `bypassPermissions` (or any "never ask" mode). If the user asks for it, warn that it lets the agent
  run any command without asking, and apply it only to the agent they name.
- Do not commit, push or install anything.

## Step 1: Read the current state

1. Check that Cody is installed for this tool:
{{#claude}}
   `.claude/agents/cody.md` and the crew files next to it.
{{/}}
{{#codex}}
   `.codex/agents/cody.toml` and the crew files next to it.
{{/}}
{{#gemini}}
   `.gemini/agents/cody.md` and the crew files next to it.
{{/}}
{{#copilot}}
   `.github/agents/cody.agent.md` and the crew files next to it.
{{/}}
   If they are missing, say the installer has to run first (`bootstrap-commands.sh`) and stop.
   This workflow changes only this tool's files: models and settings differ per tool. If the other tools have Cody too,
   say that each one needs its own run of `cody-config`, started from that tool.
2. Read `.ai/cody.config` (`memory=`, `style=`) and `.ai/crew.config` if they exist.
3. Read the top of each agent file you may change, to see what is already set and what is still commented.
4. If `.ai/project-context.md` is filled in, read its Stack and `[context.testing]` sections: they answer some
   interview questions (step 3) and you can skip those.

`show`: print, for Cody and each crew agent, the settings that are set now and the default agent, then stop.
`apply`: skip to step 5 and replay every line of `.ai/crew.config`, then step 6. Nothing is asked.

## Step 2: Cody's own settings (skip when the argument is `crew`)

Walk through these rounds. For each setting say what it does in one line and what happens if left unset.
Nothing is set unless the user picks a value: "keep the default" is always an option.

| Round | Setting | Question |
|---|---|---|
| 1 Model | model | Which model should Cody use? |
| 1 Model | effort | How hard should he think? |
| 2 Limits | turns, time | How many steps (or minutes) may he run before stopping? |
| 2 Limits | tools | Everything, or without web access, or a custom list? |
{{#claude}}
| 2 Limits | permissionMode | Ask before each edit, or accept edits? |
{{/}}
| 3 Behaviour | style | `creative` (icons, ideas) or `plain` (short, no icons)? Lives in `.ai/cody.config` |
| 3 Behaviour | memory | `project` files, `engram` or `none`? Lives in `.ai/cody.config` |
| 4 Default agent | default | Should every session start as Cody? |
{{#claude}}
| 4 Default agent | scope | For everyone on the project (`.claude/settings.json`, committed) or only you (`.claude/settings.local.json`)? |
{{/}}
| 5 Advanced | the rest | Only if asked ("show me everything"): go through the remaining settings in "Settings reference" one by one |

{{#claude}}
Use the AskUserQuestion tool for the rounds if you have it.
{{/}}
{{#gemini}}
Use your question tool for the rounds if you have one.
{{/}}
Otherwise ask in chat with numbered options and wait for the answer.

**Limits and tools, how to talk about them:** a turn limit protects from runaway work but cuts long SDD runs
short, so recommend leaving it unset for Cody and setting it for the crew. For `tools`: restricting them removes
everything not listed, MCP tools included, so prefer the denylist when the goal is "no web". Cody always needs the
delegation tool and the skill tool.

**Memory:** switching to `project` also needs the folder `.ai/memory/` (an index `MEMORY.md` and a `local/` folder with a
`.gitignore` containing `*` and `!.gitignore`): create what is missing. Switching to `engram` needs the Engram server
connected to the tool (`engram setup <tool>`): tell the user, you cannot connect it.

**Default agent:**
{{#claude}}
Set `"agent": "cody"` in `.claude/settings.json` (or `.claude/settings.local.json`). Merge into the existing JSON:
keep all other keys. To go back, remove the key.
{{/}}
{{#codex}}
Codex has no setting that makes a custom agent the session's default. What you can do is add an instruction to
`AGENTS.md`, outside the `.AIAgents Autoload` block (that block is rewritten on every install):

    <!-- cody-default:start -->
    Act as Cody from the first message of every session: read `.codex/agents/cody.toml` and follow its
    developer_instructions, unless the user asks for something else.
    <!-- cody-default:end -->

Say clearly that this is an instruction the model follows, not a switch. To go back, delete the block.
{{/}}
{{#gemini}}
Gemini CLI has no setting that makes a custom agent the session's default. What you can do is add an instruction to
`GEMINI.md`, outside the `.AIAgents Autoload` block (that block is rewritten on every install):

    <!-- cody-default:start -->
    Act as Cody from the first message of every session: read `.gemini/agents/cody.md` and follow it in this main
    session (do not run it as a subagent: subagents cannot delegate), unless the user asks for something else.
    <!-- cody-default:end -->

Say clearly that this is an instruction the model follows, not a switch. To go back, delete the block.
{{/}}
{{#copilot}}
Copilot has no documented setting that makes a custom agent the default. The user picks Cody in the agent picker. What
you can do is add an instruction to `.github/copilot-instructions.md`, outside the `.AIAgents Autoload` block (that block
is rewritten on every install):

    <!-- cody-default:start -->
    Act as Cody from the first message: read `.github/agents/cody.agent.md` and follow it, unless the user asks for
    something else.
    <!-- cody-default:end -->

Say clearly that this is an instruction the model follows, not a switch: the picker still decides. To go back, delete the block.
{{/}}

## Step 3: Interview about the project (skip when the argument is `cody`)

Ask these in two rounds. Skip any question the project context already answers, and say what you inferred.

| # | Question | Options |
|---|---|---|
| 1 | What matters most? (`priority`) | `economy`: spend as little as possible. `balanced`. `quality`: best result, cost is secondary |
| 2 | What stage is the project in? (`stage`) | `prototype`. `production`. `regulated`: sensitive or regulated data (payments, health, personal data) |
| 3 | How good are the tests? (`tests`) | `strong`. `some`. `few`: few or none |
| 4 | Who works on it? (`team`) | `solo`. `team`: several people, changes go through pull requests |
| 5 | How much freedom does the crew get? (`autonomy`) | `ask`: ask before each edit. `accept-edits`: edit without asking, still ask for commands |
| 6 | Anything the crew should know? (free text, optional) | for example "monorepo", "payments code is critical", "no network in tests" |

## Step 4: Propose

Turn the answers into settings, as a table, one row per change:

`Agent | Setting | Now | Proposed | Why`

Show only rows that change something. Put Cody first, then the crew. Then ask: apply all, apply some (let the user
strike rows), change something, or cancel. Wait for the answer.

### How to turn the answers into settings

Start from the profile for `priority`, then apply the adjustments. These are recommendations: the user can overrule any row.

{{#claude}}
| Agent | `economy` | `balanced` (as shipped) | `quality` |
|---|---|---|---|
| cody | `model: sonnet` | nothing | `model: opus`, `effort: high` |
| artemis | `model: haiku` | `model: haiku` | `model: sonnet` |
| clio | `model: sonnet` | nothing | `model: opus` |
| heracles | `model: sonnet` | nothing | `model: sonnet`, `effort: high` |
| ariadne | `model: sonnet` | nothing | `model: opus`, `effort: high` |
| argus | `model: sonnet` | nothing | `model: opus`, `effort: high` |
| aegis | `model: sonnet` | nothing | `model: opus`, `effort: high` |
| keryx | `model: haiku` | nothing | `model: sonnet` |

"nothing" means the agent inherits the session model. `effort` levels depend on the model: if unsure, leave it unset.
{{/}}
{{#codex}}
Codex model ids change often and agent files take any id, so do not guess them: ask the user for the id of a
cheaper model and of a stronger model, then use:

| Agent | `economy` | `balanced` (as shipped) | `quality` |
|---|---|---|---|
| cody | cheaper `model` | nothing | stronger `model`, `model_reasoning_effort = "high"` |
| artemis, keryx | cheaper `model` | nothing | nothing |
| clio, heracles | cheaper `model` | nothing | stronger `model` |
| ariadne, argus, aegis | cheaper `model` | nothing | stronger `model`, `model_reasoning_effort = "high"` |
{{/}}
{{#gemini}}
Gemini model ids change often and agent files take any id, so do not guess them: ask the user for the id of a
cheaper model and of a stronger model, then use:

| Agent | `economy` | `balanced` (as shipped) | `quality` |
|---|---|---|---|
| cody | cheaper `model` | nothing | stronger `model` |
| artemis, keryx | cheaper `model` | nothing | nothing |
| clio, heracles | cheaper `model` | nothing | stronger `model` |
| ariadne, argus, aegis | cheaper `model` | nothing | stronger `model`, `max_turns: 50` |
{{/}}
{{#copilot}}
Copilot model names depend on the plan and the surface, so do not guess them: ask the user for the name of a
cheaper model and of a stronger model, then use:

| Agent | `economy` | `balanced` (as shipped) | `quality` |
|---|---|---|---|
| cody | cheaper `model` | nothing | stronger `model` |
| artemis, keryx | cheaper `model` | nothing | nothing |
| clio, heracles | cheaper `model` | nothing | stronger `model` |
| ariadne, argus, aegis | cheaper `model` | nothing | stronger `model` |
{{/}}

Adjustments, applied on top:

| Answer | Adjustment |
|---|---|
| `stage=regulated` | aegis gets the strongest setting of the profile whatever `priority` says. Record the profile: Cody then runs aegis on every change |
| `stage=prototype` and `priority=economy` | nothing extra: Cody may skip aegis and keryx unless asked |
| `tests=few` | heracles gets the `balanced` setting at least, never `economy`. Record the profile: Cody then asks heracles for tests with every task |
{{#claude}}
| `autonomy=accept-edits` | `permissionMode: acceptEdits` on cody, clio, heracles, argus and keryx (the agents that edit files). Never on the read-only ones |
| crew agents in a long project | `maxTurns: 40` on the crew agents is a reasonable guard. Leave cody unset |
{{/}}
{{#codex}}
| `autonomy` | Not an agent setting in Codex: it comes from the session's approval policy and sandbox. Tell the user, do not change it |
| many parallel agents | `[agents] max_concurrent_threads_per_session = N` in `.codex/config.toml` (see "Settings reference") |
{{/}}
{{#gemini}}
| `autonomy` | Not an agent setting in Gemini: it comes from the session's approval mode. Tell the user, do not change it |
| crew agents in a long project | `max_turns: 30` and `timeout_mins: 10` are the defaults; raise them for ariadne and argus if the user reports early stops |
{{/}}
{{#copilot}}
| `autonomy` | Not an agent setting in Copilot: it comes from the surface's approval settings. Tell the user, do not change it |
{{/}}
| `team=solo` | keryx is only used when asked (nothing to set: record the profile) |
| a crew agent the user does not want | turn it off (see "Turning a crew agent off") |

### Turning a crew agent off

Only when the user asks, or when the profile makes an agent pointless (for example no keryx for a solo prototype): offer it, do not do it unasked.
Cody falls back to a general-purpose agent or does the task himself, and says so.

{{#claude}}
Add `Agent(<id>)` to `permissions.deny` in `.claude/settings.json` (or `settings.local.json`), keeping the other entries.
To turn it on again, remove the entry.
{{/}}
{{#codex}}
Codex agent files have no off switch. Offer to delete `.codex/agents/<id>.toml`, and say it comes back on the next install
unless the user keeps it out of the repo.
{{/}}
{{#gemini}}
In `.gemini/settings.json` set `agents.overrides.<id>.enabled` to `false`, merging into the existing JSON.
{{/}}
{{#copilot}}
Set `disable-model-invocation: true` in `.github/agents/<id>.agent.md`: Cody can no longer pick it automatically.
{{/}}

## Step 5: Apply

Apply only the rows the user accepted.

1. **Agent files.**
{{#claude}}
   Each agent file starts with YAML front matter between `---` lines. To set a key: if a commented line `# key: value  # note`
   exists, replace that whole line with `key: value` (drop the note). If the key is already set, change its value. If the key
   is not in the file, add it as a new line just before the closing `---`. `tools` and `disallowedTools` are a comma-separated
   list: `tools: Read, Grep, Glob`.
{{/}}
{{#codex}}
   Each agent file is TOML. Settings go in the top part, before `developer_instructions`. To set a key: replace its commented
   line `# key = value  # note` with `key = value`, or change the value if it is already set. Strings are quoted:
   `model = "<id>"`. Never add a `[table]` or `[[table]]` header above `developer_instructions`: every line after a table
   header belongs to that table, so the instructions would be lost. Tables, if ever needed, go after the closing `'''`.
{{/}}
{{#gemini}}
   Each agent file starts with YAML front matter between `---` lines. To set a key: if a commented line `# key: value  # note`
   exists, replace that whole line with `key: value` (drop the note). If the key is already set, change its value. If the key
   is not in the file, add it as a new line just before the closing `---`. `tools` is a YAML list, one `  - name` per line,
   or `["*"]` for all.
{{/}}
{{#copilot}}
   Each agent file starts with YAML front matter between `---` lines. To set a key: if a commented line `# key: value  # note`
   exists, replace that whole line with `key: value` (drop the note). If the key is already set, change its value. If the key
   is not in the file, add it as a new line just before the closing `---`. `tools` is a list of aliases: `tools: [read, search]`.
{{/}}
2. **`.ai/cody.config`**: change only the value after `memory=` or `style=`. Keep the comments. Create the file with both keys if it is missing.
3. **Default agent and roster**: as described in steps 2 and 4.
4. **`.ai/crew.config`**: write the record, so the settings survive a reinstall (the installer overwrites agent files with the
   factory version). Format:

       # Cody crew settings, written by cody-config. Replay them after a reinstall with: cody-config apply
       # <tool>.<agent>.<key>=<value>   Removing a line does not undo it: reinstall, then apply.
       [profile]
       priority=quality
       stage=production
       tests=few
       team=solo
       autonomy=ask
       note=<the free text, one line>
       [settings]
       <tool>.cody.model=opus
       <tool>.argus.effort=high
       <tool>.default_agent=cody
       <tool>.aegis.enabled=false

   `<tool>` is `claude`, `codex`, `gemini` or `copilot`. Keep lines of other tools that are already in the file. The
   profile is a hint for Cody: it never overrides what the user asks for in a session.
   This file has no secrets and is meant to be committed.

## Step 6: Verify and report

1. Read every file you changed and check: the front matter (or the TOML header) is still intact, each changed line has the
   form you meant, nothing outside those lines moved.
{{#claude}}
2. Check that Cody still has the `Agent` and `Skill` tools if `tools` is set, and that no read-only agent gained an edit tool.
{{/}}
{{#codex}}
2. Check that no `[table]` header appears above `developer_instructions`.
{{/}}
{{#gemini}}
2. Check that Cody's `tools`, if set, still allows running other agents, and that no read-only agent gained an edit tool.
{{/}}
{{#copilot}}
2. Check that Cody's `tools`, if set, still includes `agent`, and that no read-only agent gained `edit` or `execute`.
{{/}}
3. Report: what changed (the table, with the files), what was left at its default, what you could not do (and why), and
   that the tool reads agent files when a session starts, so the user must start a new session to see the change.
4. Say once that the user can run `cody-config` again at any time, and that Cody can propose a re-tune when the project changes.

## Settings reference

What you may set, and the values that are valid. Anything not listed here is not offered.

{{#claude}}
Agent file (`.claude/agents/<id>.md`, front matter):

| Key | What it does | Values |
|---|---|---|
| `model` | model of the agent | `sonnet`, `opus`, `haiku`, `fable`, a full model id, `inherit` (default) |
| `effort` | reasoning effort | `low`, `medium`, `high`, `xhigh`, `max` (levels depend on the model) |
| `maxTurns` | steps before it stops | a number |
| `tools` | allowlist: only these tools | comma list, for example `Read, Grep, Glob, Edit, Write, Bash, Agent, Skill`; unset = all |
| `disallowedTools` | denylist, removed from the tools | comma list, for example `WebSearch, WebFetch` |
| `permissionMode` | how it asks for permission | `default`, `acceptEdits`, `auto`, `dontAsk`, `plan`, `manual` (`bypassPermissions` exists: see Rules) |
| `skills` | skills preloaded in full at start (costs context) | list of skill names |
| `mcpServers` | MCP servers for this agent | configured server names, or an inline definition (no secrets) |
| `hooks` | lifecycle hooks for this agent | a hooks object |
| `memory` | the agent's own persistent memory | `user`, `project` (`.claude/agent-memory/<id>/`, shareable via git), `local` |
| `background` | always run in the background | `true` |
| `isolation` | run in a temporary git worktree | `worktree` |
| `color` | label color | `red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink`, `cyan` |
| `initialPrompt` | first message sent when run as the main agent | text |
| `omitClaudeMd` | skip CLAUDE.md (Cody relies on it: leave it off) | `true` |
| `autoCompactWindow` | context size at which it compacts | a number, 100000 or more; newer versions only |

Project settings (`.claude/settings.json`, or `settings.local.json` for personal): `"agent": "cody"` is the default agent;
`"permissions": {"deny": ["Agent(<id>)"]}` turns a crew agent off.
{{/}}
{{#codex}}
Agent file (`.codex/agents/<id>.toml`, top part):

| Key | What it does | Values |
|---|---|---|
| `model` | model of the agent | a model id (ask the user) |
| `model_reasoning_effort` | reasoning effort | `low`, `medium`, `high`, `xhigh`, `max` (depends on the model) |
| `model_reasoning_summary` | reasoning summary | see the Codex configuration reference |
| `model_verbosity` | answer length | see the Codex configuration reference |
| `features.shell_tool` | shell access | `false` removes it |
| `features.apps`, `features.plugins`, `features.memories`, `features.request_permissions_tool` | other capabilities | `false` removes them |
| `skills.bundled.enabled` | Codex's bundled skills | `false` disables them for this agent |
| `skills.include_instructions` | the automatic skills instructions block | `false` omits it |

Codex agent files cannot set the tools list, `sandbox_mode`, `approval_policy`, `model_provider` or `mcp_servers`: they come from the
parent session. That also means a read-only crew agent is read-only by rule, not by enforcement.

Project config (`.codex/config.toml`, read only for trusted projects), table `[agents]`:
`max_concurrent_threads_per_session` (how many subagents may run at once), `default_subagent_model`,
`default_subagent_reasoning_effort`, `enabled` (`false` turns subagents off for the project). Edit the table if it exists,
otherwise append it at the end of the file.
{{/}}
{{#gemini}}
Agent file (`.gemini/agents/<id>.md`, front matter):

| Key | What it does | Values |
|---|---|---|
| `kind` | where it runs | `local` (default), `remote` |
| `model` | model of the agent | a model id (ask the user); unset = the session's model |
| `temperature` | randomness | 0.0 to 2.0 (default 1) |
| `max_turns` | steps before it stops | a number (default 30) |
| `timeout_mins` | minutes before it stops | a number (default 10) |
| `tools` | tools it may use | names; `"*"` all, `"mcp_*"` all MCP tools, `"mcp_<server>_*"` one server |
| `mcpServers` | inline MCP servers, isolated to this agent | an object (no secrets) |

Project settings (`.gemini/settings.json`): `agents.overrides.<id>.enabled` (`false` turns an agent off). Gemini CLI has no
setting for a default agent.
{{/}}
{{#copilot}}
Agent file (`.github/agents/<id>.agent.md`, front matter):

| Key | What it does | Values |
|---|---|---|
| `model` | model of the agent | a model name (ask the user); unset = the default model |
| `tools` | tools it may use | aliases `read`, `edit`, `search`, `execute`, `agent`, `web`, `todo`; unset or `["*"]` = all, `[]` = none; MCP: `"server/tool"` or `"server/*"` |
| `target` | where it is available | `vscode`, `github-copilot` (unset = both) |
| `disable-model-invocation` | never picked automatically | `true` |
| `user-invocable` | shown in the picker | `false` hides it (the crew is hidden on purpose: leave it) |
| `mcp-servers` | extra MCP servers | an object, GitHub.com and Copilot CLI only (no secrets) |
| `metadata` | annotations | an object, GitHub.com and Copilot CLI only |

Copilot has no turn limit or effort setting in the agent file. Tell the user instead of making one up.
{{/}}

`.ai/cody.config`: `memory=project|engram|none`, `style=creative|plain`.
