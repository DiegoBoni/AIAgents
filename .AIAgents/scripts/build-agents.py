#!/usr/bin/env python3
"""Generate Cody's crew agents for every brand from one source file each.

Sources:   .AIAgents/_shared/agents/src/<id>.md
Output:    .AIAgents/<Brand>/agents/<id>.{md,toml,agent.md}
           and the generated "Your crew" block inside each brand's Cody file.

Sources:   .AIAgents/_shared/commands/<id>.md  (workflow steps shared by all brands, e.g. cody-config)
Output:    Claude/skills/<id>/SKILL.md and <Brand>/commands/<id>.md for Codex, Gemini and Copilot.

Run it after editing a source:      python3 .AIAgents/scripts/build-agents.py
Verify nothing is out of date:      python3 .AIAgents/scripts/build-agents.py --check

Only needs Python 3 (standard library). The installer does not run this script:
the generated files are committed, so installing never needs Python.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # .AIAgents
SRC = ROOT / "_shared" / "agents" / "src"
REL_SRC = ".AIAgents/_shared/agents/src"
CMD_SRC = ROOT / "_shared" / "commands"
REL_CMD_SRC = ".AIAgents/_shared/commands"

BRANDS = {
    "claude":  {"dir": "Claude",  "file": "{id}.md",         "skills": ".claude/skills",  "commands": None},
    "codex":   {"dir": "Codex",   "file": "{id}.toml",       "skills": ".codex/skills",   "commands": ".codex/commands"},
    "gemini":  {"dir": "Gemini",  "file": "{id}.md",         "skills": ".gemini/skills",  "commands": ".gemini/commands"},
    "copilot": {"dir": "Copilot", "file": "{id}.agent.md",   "skills": ".github/skills",  "commands": ".copilot/commands"},
}

# What each capability means as a tool in each brand. Codex agent files cannot limit tools.
TOOLS = {
    "claude":  {"read": ["Read"], "search": ["Grep", "Glob"], "shell": ["Bash"], "edit": ["Edit", "Write"], "skill": ["Skill"]},
    "gemini":  {"read": ["read_file", "read_many_files", "list_directory"], "search": ["grep_search", "glob"],
                "shell": ["run_shell_command"], "edit": ["replace", "write_file"], "skill": ["activate_skill"]},
    "copilot": {"read": ["read"], "search": ["search"], "shell": ["execute"], "edit": ["edit"], "skill": []},
}

# Optional settings, commented out. (key, line). A key that is already set is left out.
OPTIONS = {
    "claude": [
        ("tools", "# tools: Read, Grep, Glob                             # allowlist; omit = inherit all (set above on purpose for this role)"),
        ("disallowedTools", "# disallowedTools: WebSearch, WebFetch                      # denylist, removed from the allowed tools"),
        ("model", "# model: inherit                                            # sonnet | opus | haiku | fable | full model ID | inherit"),
        ("effort", "# effort: high                                              # low | medium | high | xhigh | max (levels depend on model)"),
        ("permissionMode", "# permissionMode: default                                   # default | acceptEdits | auto | dontAsk | bypassPermissions | plan | manual"),
        ("maxTurns", "# maxTurns: 50                                              # agentic turns before stopping"),
        ("skills", "# skills: [scan]                                            # skills preloaded in full at startup (uses context)"),
        ("mcpServers", "# mcpServers: [my-server]                                   # configured server names, or inline {name: config}"),
        ("hooks", "# hooks: {}                                                 # lifecycle hooks scoped to this agent"),
        ("memory", "# memory: project                                           # user | project | local: persistent memory for this agent"),
        ("background", "# background: false                                         # true = always run in the background"),
        ("isolation", "# isolation: worktree                                       # run in a temporary git worktree (only value)"),
        ("color", "# color: orange                                             # red | blue | green | yellow | purple | orange | pink | cyan"),
    ],
    "gemini": [
        ("kind", "# kind: local                    # local (default) | remote"),
        ("tools", "# tools: [\"*\"]                   # wildcards: \"*\", \"mcp_*\", \"mcp_<server>_*\" (set above on purpose for this role)"),
        ("model", "# model: gemini-3-preview        # any available model ID; default = inherit the main session model"),
        ("temperature", "# temperature: 1                 # 0.0 to 2.0 (default 1)"),
        ("max_turns", "# max_turns: 30                  # default 30"),
        ("timeout_mins", "# timeout_mins: 10               # default 10"),
        ("mcpServers", "# mcpServers: {}                 # inline MCP servers, isolated to this agent"),
    ],
    "copilot": [
        ("target", "# target: github-copilot                                   # vscode | github-copilot (unset = both)"),
        ("tools", "# tools: [read, edit, search, execute, agent, web, todo]   # aliases; unset or [\"*\"] = all, [] = none (set above on purpose for this role)"),
        ("model", "# model: <model-name>                                      # unset = inherits the default model"),
        ("disable-model-invocation", "# disable-model-invocation: false                          # true = never auto-picked, only selected manually"),
        ("user-invocable", "# user-invocable: true                                     # false = hidden from the picker, reachable only programmatically"),
        ("mcp-servers", "# mcp-servers: {}                                          # extra MCP servers (GitHub.com and Copilot CLI only)"),
        ("metadata", "# metadata: {}                                             # annotations (GitHub.com and Copilot CLI only)"),
    ],
    "codex": [
        ("model", "# model = \"<model-id>\"                    # overrides the session/spawn default"),
        ("model_reasoning_effort", "# model_reasoning_effort = \"high\"         # low | medium | high | xhigh | max (values depend on the model)"),
        ("features", "# features.shell_tool = false             # also: features.apps, features.plugins, features.memories (false = fewer capabilities)"),
        ("skills", "# skills.bundled.enabled = false          # false disables Codex's bundled skills for this agent"),
    ],
}

CALL_HOW = {
    "claude": "Use the Agent tool and set `subagent_type` to the agent's name (for example `argus`).",
    "codex": "Ask Codex to spawn the custom agent by name (for example `argus`).",
    "gemini": ("Call the subagent by name (for example `argus`). This works only when you run as the main session, "
               "because Gemini subagents cannot call other subagents."),
    "copilot": "Use the `agent` tool and pick the agent by name (for example `Argus`).",
}

COMMON = """## Working with Cody

You are part of Cody's crew, and you answer to Cody only. The user talks to Cody, never to you: your reader is Cody.
Work from the brief you receive: it is self-contained, and you cannot see Cody's conversation.

- Write your report for Cody, not for the user: no greetings, no sales talk, no questions addressed to the user.
  Cody puts it in its own words, so make the facts and the evidence easy to lift.
- If the brief lacks something you need, say exactly what is missing instead of guessing. Do not ask the user:
  return your questions to Cody.
- Do not delegate to other agents. Do not commit, push or run destructive commands.
- Never hardcode or print secrets.
- Never report something as working if you did not run it. Say what you did not verify.
- Write in the language of the brief. Start your report with `{icon} {display}:` and a one-line outcome.
{{#codex}}
- Codex does not let an agent file limit tools, so the limits above are rules you follow, not walls.
{{/}}
"""


def parse_source(path, required=("id", "display", "icon", "order", "role", "use", "edits", "can", "description")):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)\Z", text, re.S)
    if not m:
        sys.exit(f"{path}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if line.strip():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    for k in required:
        if k not in meta:
            sys.exit(f"{path}: missing '{k}'")
    for k, v in meta.items():
        if re.search(r'["\\]', v):
            sys.exit(f"{path}: '{k}' must not contain quotes or backslashes")
    if "order" in meta:
        meta["order"] = int(meta["order"])
    if "can" in meta:
        meta["can"] = [c.strip() for c in meta["can"].split(",") if c.strip()]
    meta["body"] = m.group(2).strip("\n")
    return meta


def step_phrase(brand, name):
    b = BRANDS[brand]
    if brand == "claude":
        skill = {"review": "spec-review"}.get(name, name)
        return f"the `{skill}` skill (Skill tool, or read `.claude/skills/{skill}/SKILL.md`)"
    return f"`{b['commands']}/{name}.md` (read it and follow it)"


def expand(text, brand):
    b = BRANDS[brand]
    # brand blocks: {{#codex,gemini}}...{{/}}
    def block(m):
        return m.group(2) if brand in m.group(1).split(",") else ""
    text = re.sub(r"\{\{#([a-z,]+)\}\}\n(.*?)\{\{/\}\}\n", block, text, flags=re.S)
    if brand == "claude":
        review = "Use the `spec-review` skill (Skill tool) for the criteria check"
    elif brand == "copilot":
        review = "There is no review prompt on Copilot: check each criterion against the code by hand"
    else:
        review = f"Read and follow `{b['commands']}/review.md`"
    text = text.replace("{{step_review}}", review)
    text = re.sub(r"\{\{step:([a-z-]+)\}\}", lambda m: step_phrase(brand, m.group(1)), text)
    text = re.sub(r"\{\{skill:([a-z-]+)\}\}", lambda m: f"{b['skills']}/{m.group(1)}/SKILL.md", text)
    text = text.replace("{{skills_dir}}", b["skills"])
    if "{{" in text:
        sys.exit(f"unresolved placeholder in {brand}: {re.findall(r'{{[^}]*}}', text)[:3]}")
    return text


def tools_for(brand, meta):
    out = []
    for cap in meta["can"]:
        out += TOOLS[brand][cap]
    return out


def options_block(brand, set_keys):
    lines = [ln for key, ln in OPTIONS[brand] if key not in set_keys]
    head = ["# ---- Optional settings (commented out, uncomment to change) ----"]
    if brand == "codex":
        head.append("# Codex agent files cannot limit tools, sandbox_mode or mcp_servers: those come from the parent session.")
    return "\n".join(head + lines)


def render_agent(brand, meta):
    gen = (f"Generated by .AIAgents/scripts/build-agents.py from {REL_SRC}/{meta['id']}.md. "
           f"Edit the source, then run the script.")
    body = f"# {meta['display']} {meta['icon']}\n\n{meta['body']}\n\n" + COMMON.replace("{icon}", meta["icon"]).replace("{display}", meta["display"])
    body = expand(body, brand).rstrip("\n") + "\n"
    desc = meta["description"]

    if brand == "codex":
        if "'''" in body:
            sys.exit("body contains ''' (breaks the TOML literal string)")
        opts = options_block("codex", set())
        return (f"# {gen}\nname = \"{meta['id']}\"\ndescription = \"{desc}\"\n{opts}\n"
                f"developer_instructions = '''\n{body}'''\n")

    tools = tools_for(brand, meta)
    set_keys = {"tools"}
    if brand == "claude":
        fm = [f"name: {meta['id']}", f'description: "{desc}"', f"tools: {', '.join(tools)}"]
        if "model_claude" in meta:
            fm.append(f"model: {meta['model_claude']}")
            set_keys.add("model")
    elif brand == "gemini":
        fm = [f"name: {meta['id']}", f'description: "{desc}"', "tools:"] + [f"  - {t}" for t in tools]
    else:
        fm = [f"name: {meta['display']}", f'description: "{desc}"', f"tools: [{', '.join(tools)}]", "user-invocable: false"]
        set_keys.add("user-invocable")
    fm.append(options_block(brand, set_keys))
    return "---\n" + "\n".join(fm) + f"\n---\n<!-- {gen} -->\n\n{body}"


def render_command(brand, meta):
    """A workflow step shared by every brand: a skill on Claude, a command file elsewhere."""
    gen = (f"Generated by .AIAgents/scripts/build-agents.py from {REL_CMD_SRC}/{meta['id']}.md. "
           f"Edit the source, then run the script.")
    body = expand(meta["body"], brand).rstrip("\n") + "\n"
    if brand == "claude":
        fm = f"---\nname: {meta['id']}\ndescription: \"{meta['description']}\"\n---"
        head = f"# {meta['id'].replace('-', ' ').capitalize()}\n\n## Arguments\n\n{meta['arguments']}\n\n## Output\n\n{meta['output']}\n\n"
    else:
        lines = [f"description: \"{meta['description']}\"", f"arguments: \"{meta['arguments']}\"", f"output: \"{meta['output']}\""]
        if brand == "copilot":
            lines.append(f"usage: \"{meta.get('usage', 'Paste this prompt into Copilot Chat')}\"")
        fm = "---\n" + "\n".join(lines) + "\n---"
        head = ""
    return f"{fm}\n<!-- {gen} -->\n\n{head}{body}"


def command_path(brand, cid):
    b = BRANDS[brand]
    if brand == "claude":
        return ROOT / b["dir"] / "skills" / cid / "SKILL.md"
    return ROOT / b["dir"] / "commands" / f"{cid}.md"


def crew_block(brand, metas):
    who = {m["role"]: m["display"] for m in metas}
    need = ["explorer", "spec", "tester", "debugger", "reviewer", "security", "release"]
    missing = [r for r in need if r not in who]
    if missing:
        sys.exit(f"no crew member with role: {', '.join(missing)}")
    rows = "\n".join(
        f"| `{m['id']}` | {m['icon']} {m['display']} | {m['use']} | {m['edits']} |"
        for m in sorted(metas, key=lambda x: x["order"])
    )
    return f"""<!-- crew:start (generated by .AIAgents/scripts/build-agents.py from {REL_SRC}: do not edit by hand) -->
## Your crew

Specialists installed with you. When a task fits one of them, prefer it over a general-purpose agent:

| Agent | Who | Use it for | Edits |
|---|---|---|---|
{rows}

Route by default, do not wait to be asked:

- A request to build or change something that has no spec yet: {who["spec"]} writes it.
- Before reading many files to answer "where" or "what does this touch": {who["explorer"]}.
- Tests for a task or for the gaps a review found: {who["tester"]}.
- Something fails and the cause is not obvious: {who["debugger"]}, before you write a fix.
- After every implementation, and again after every fix: {who["reviewer"]}. Always, because it did not write the code.
- A change that touches authentication, input handling, data access, infrastructure or dependencies: {who["security"]}.
- A finished change that needs a changelog, docs or PR text: {who["release"]}.

How to call one: {CALL_HOW[brand].replace("argus", who["reviewer"].lower()).replace("Argus", who["reviewer"])}
Send the same self-contained brief as below, plus what the role needs (for example the spec directory for {who["reviewer"]}).
If a crew agent is not available, use a general-purpose agent or do the task yourself, and say so in your report.
<!-- crew:end -->"""


def patch_cody(brand, metas):
    path = ROOT / BRANDS[brand]["dir"] / "agents" / ("cody.toml" if brand == "codex" else "cody.agent.md" if brand == "copilot" else "cody.md")
    text = path.read_text(encoding="utf-8")
    block = crew_block(brand, metas)
    if "<!-- crew:start" in text:
        new = re.sub(r"<!-- crew:start.*?<!-- crew:end -->", lambda _: block, text, flags=re.S)
    else:
        anchor = "## Delegating (the crew)"
        if text.count(anchor) != 1:
            sys.exit(f"{path}: anchor '{anchor}' not found exactly once")
        new = text.replace(anchor, block + "\n\n" + anchor)
    return path, new


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="exit 1 if any generated file is out of date")
    args = ap.parse_args()

    metas = [parse_source(p) for p in sorted(SRC.glob("*.md"))]
    if not metas:
        sys.exit(f"no sources in {SRC}")
    ids = [m["id"] for m in metas]
    if len(set(ids)) != len(ids):
        sys.exit("duplicate agent ids")

    outputs = {}
    cmd_metas = [parse_source(p, ("id", "description", "arguments", "output")) for p in sorted(CMD_SRC.glob("*.md"))]
    for brand, b in BRANDS.items():
        for c in cmd_metas:
            outputs[command_path(brand, c["id"])] = render_command(brand, c)
        for m in metas:
            outputs[ROOT / b["dir"] / "agents" / b["file"].format(id=m["id"])] = render_agent(brand, m)
        path, text = patch_cody(brand, metas)
        outputs[path] = text

    stale = [p for p, t in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
    # generated files whose source was removed or renamed
    orphans = []
    for b in BRANDS.values():
        for p in sorted((ROOT / b["dir"] / "agents").glob("*")):
            if p not in outputs and p.is_file() and "Generated by .AIAgents/scripts/build-agents.py from " in p.read_text(encoding="utf-8"):
                orphans.append(p)
    if args.check:
        if orphans:
            print("Orphaned generated files (source removed; run scripts/build-agents.py):")
            for p in orphans:
                print("  " + str(p.relative_to(ROOT.parent)))
        if stale or orphans:
            if not stale:
                sys.exit(1)
            print("Out of date (run scripts/build-agents.py):")
            for p in stale:
                print("  " + str(p.relative_to(ROOT.parent)))
            sys.exit(1)
        print(f"OK: {len(outputs)} files up to date")
        return
    for p in stale:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(outputs[p], encoding="utf-8")
        print("wrote " + str(p.relative_to(ROOT.parent)))
    for p in orphans:
        p.unlink()
        print("removed " + str(p.relative_to(ROOT.parent)))
    print(f"{len(stale)} written, {len(outputs) - len(stale)} unchanged, {len(orphans)} removed")


if __name__ == "__main__":
    main()
