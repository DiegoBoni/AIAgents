<div align="center">

# 🐙 KrakBot

**The octopus that codes.** One head that plans, many arms that execute.

[English](#english) · [Español](#español)

</div>

---

# English

KrakBot is a coding agent that ships with the AIAgents framework. It writes code using the framework's own
skills, follows **spec-driven development (SDD)**, and delegates independent work to other agents. It exists for
**Claude, Codex, Gemini and Copilot**: one source file per brand, installed together with the skills.

It is meant to be tuned: every setting your tool supports is already in its agent file, commented out.

## What it does

- **Programs with the framework's skills.** Workflow steps (`scan → spec → plan → tasks → implement → review`)
  plus the domain skills (backend, frontend, data, testing, devops).
- **Works spec-first.** It reads `.ai/current` and `specs/` to know which stage you are in, so it can resume any time.
- **Stops twice for you.** After the spec, and after plan + tasks. You can waive both.
- **Keeps the paperwork honest.** Every task lists the acceptance criteria it covers (`Covers: AC1`) and its status
  (`todo | in-progress | done | blocked`) lives in `tasks.md`.
- **Reviews its own work.** A red or amber review creates new tasks and is reviewed again. If a requirement changes,
  the spec changes first.
- **Delegates.** Independent tasks go to other agents, in parallel when it pays off, and KrakBot checks the result.

```
 request ─▶ spec ─▶ ✋ you approve ─▶ plan + tasks ─▶ ✋ you approve ─▶ implement ─▶ review
                                                                        ▲  (arms)        │
                                                                        └── red / amber ◀─┘
                                                                            new tasks
```

## Install

KrakBot is installed with everything else:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh)
```

| Brand | Installed at | How to call it | Delegation |
|---|---|---|---|
| Claude | `.claude/agents/krakbot.md` | `claude --agent krakbot`, or `"agent": "krakbot"` in `.claude/settings.json` | Agent tool |
| Codex | `.codex/agents/krakbot.toml` | "KrakBot, ..." | Codex subagents |
| Gemini | `.gemini/agents/krakbot.md` | "KrakBot, ..." (without `@`) | Main session only: Gemini subagents cannot call other agents |
| Copilot | `.github/agents/krakbot.agent.md` | Agent picker | `agent` tool, where the surface allows it |

### Run it as the main agent

If you ask Claude to "use krakbot", it runs as a **subagent**: it works in its own context, you only see its final
report, you cannot talk to it while it works, and it may not be able to delegate. As the **main agent** you chat with
it, watch every step and answer its two approval stops. That is the intended way.

## Make it yours

The top of each agent file has an **Optional settings** block, commented out. Uncomment a line to change it. Only
`name` and `description` are required. This table maps what you may want to the setting that does it:

| I want to... | Claude | Codex | Gemini | Copilot |
|---|---|---|---|---|
| Pick the model | `model` | `model` | `model` | `model` |
| Reasoning effort | `effort` | `model_reasoning_effort` | – | – |
| Randomness | – | – | `temperature` | – |
| Limit tools | `tools`, `disallowedTools` | `features.*` | `tools` | `tools` |
| Cap turns / time | `maxTurns` | – | `max_turns`, `timeout_mins` | – |
| Permission mode | `permissionMode` | from the parent session | – | – |
| Add MCP servers | `mcpServers` | from the parent session | `mcpServers` | `mcp-servers` (GitHub.com / CLI) |
| Persistent memory | `memory` | `features.memories` (toggle) | – | – |
| Preload skills | `skills` | `[[skills.config]]` (disable) | – | – |
| Isolated git worktree | `isolation: worktree` | – | – | – |
| Background run / display color | `background`, `color` | – | – | – |
| Control who can start it | – | – | – | `disable-model-invocation`, `user-invocable` |

`–` means there is no equivalent in that brand's agent file. The agent files hold the complete list with allowed values.

Two things to keep in mind when you change `tools`:

- **Claude:** keep `Agent` and `Skill`, or KrakBot cannot delegate or load skills. Leave `omitClaudeMd` at `false`.
- **Copilot:** keep the `agent` alias for the same reason.

To change **how it behaves** (not just its settings), edit the Markdown body of the agent file. If you do, apply the
same change to the other three files so the brands stay in sync.

## Memory

KrakBot has **no memory feature of its own** today. There are two different things people call memory:

**1. Project state: already handled, with files.** What SDD needs between sessions lives in the repo: `.ai/current`,
`specs/<type>/<slug>/{spec,plan,tasks,review}.md` and `.ai/project-context.md`. It is versioned, it works the same on
every brand, and any session (even another brand) picks it up. Keep it there, **not** in a memory tool.

**2. Learned knowledge: decisions, gotchas, preferences.** Off by default. You can switch it on in two ways:

| Option | Brands | How |
|---|---|---|
| **Agent's own memory** | Claude | Uncomment `memory: project` in `krakbot.md`. |
| **Engram** (MCP memory server) | Claude, Codex, Gemini, Copilot | Install it, run `engram setup <agent>`, restart. |

### Agent's own memory (Claude)

| `memory:` | Stored in | Versioned? |
|---|---|---|
| `project` (recommended by the Claude docs) | `.claude/agent-memory/krakbot/` | Yes, shareable with the team |
| `local` | `.claude/agent-memory-local/krakbot/` | No |
| `user` | `~/.claude/agent-memory/krakbot/` | No, shared across all your projects |

When enabled, Claude adds memory instructions to the agent, loads the first 200 lines / 25 KB of its `MEMORY.md`, and
turns on `Read`, `Write` and `Edit` so it can maintain the files. The Claude docs also suggest telling the agent when to
use it. Paste this into the body of `krakbot.md`:

```markdown
## Memory
Before starting, check your memory for decisions and pitfalls about this project. When you finish, save what a future
session would need: decisions and their reasons, conventions, gotchas. Never store SDD state (spec, plan, task status)
in memory: the files in specs/ are the source of truth.
```

> Not tested here: the Claude docs describe `memory` for subagents and do not say whether it also applies when
> KrakBot runs as the main agent with `--agent`. Try it and check that `.claude/agent-memory/krakbot/` gets files.

### Engram

[Engram](https://github.com/Gentleman-Programming/engram) (MIT) gives agents persistent memory through MCP: a local
SQLite database at `~/.engram/engram.db` with full-text search, aware of the current project. Other, unrelated projects
share the name "Engram"; this section means that one.

```bash
brew install gentleman-programming/tap/engram      # other install methods: see the Engram repo
engram setup claude-code                           # or: codex | gemini-cli | vscode-copilot
```

Restart the agent after `engram setup`. It works at the session level, so **KrakBot needs no change** to use it. The
Engram project describes a protocol for agents: orient with `mem_context`, `mem_search` before repeating work,
`mem_save` for durable knowledge, `mem_session_summary` before ending. If your tool does not apply that protocol on its
own, paste this into the body of the agent file:

```markdown
## Memory
If the Engram tools (mem_*) are available: call mem_context at the start, mem_search before repeating work, mem_save
for decisions and gotchas worth keeping, and mem_session_summary before you finish. Never store SDD state in memory:
the files in specs/ are the source of truth.
```

If you restrict `tools`, allow the Engram tools there too. Other memory MCP servers work the same way: configure them in
the session, or per agent with `mcpServers` (Claude, Gemini) or `mcp-servers` (Copilot on GitHub.com / CLI). For Codex,
configure MCP servers in the parent session.

> Not tested here: I have not run Engram together with KrakBot on any brand, and the `engram setup` commands come from
> the Engram README.

## Handing work across brands

Everything goes through `.ai/current` and `specs/`. Start a spec with one brand, continue with KrakBot in another. It
only launches another vendor's CLI if you ask it to.

## What has been tested

| | Status |
|---|---|
| Claude | Full SDD run with both approval stops, 14 passing tests, independent green review |
| Codex | Resumed from Claude's artifacts and handled a requirement change by updating the spec first |
| Gemini, Copilot | Not run (CLIs not available when it was built). Formats follow each vendor's docs |
| Amber/red review loop, parallel multi-agent implementation | Not run |

---

# Español

KrakBot es un agente de programación que viene con el framework AIAgents. Escribe código usando las skills del propio
framework, trabaja con **desarrollo guiado por specs (SDD)** y delega el trabajo independiente a otros agentes. Existe
para **Claude, Codex, Gemini y Copilot**: un archivo fuente por marca, instalado junto con las skills.

Está pensado para ajustarlo a tu gusto: todas las opciones que soporta tu herramienta ya están en su archivo de agente,
comentadas.

## Qué hace

- **Programa con las skills del framework.** Pasos de workflow (`scan → spec → plan → tasks → implement → review`)
  más las skills de dominio (backend, frontend, data, testing, devops).
- **Trabaja primero con la spec.** Lee `.ai/current` y `specs/` para saber en qué etapa estás, así puede retomar cuando sea.
- **Frena dos veces para vos.** Después de la spec y después de plan + tasks. Podés omitir ambas.
- **Mantiene el papeleo al día.** Cada tarea lista los criterios de aceptación que cubre (`Covers: AC1`) y su estado
  (`todo | in-progress | done | blocked`) queda en `tasks.md`.
- **Revisa su propio trabajo.** Una revisión roja o amarilla crea tareas nuevas y se revisa de nuevo. Si cambia un
  requisito, primero cambia la spec.
- **Delega.** Las tareas independientes van a otros agentes, en paralelo cuando conviene, y KrakBot verifica el resultado.

## Instalación

KrakBot se instala junto con todo lo demás:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh)
```

| Marca | Se instala en | Cómo llamarlo | Delegación |
|---|---|---|---|
| Claude | `.claude/agents/krakbot.md` | `claude --agent krakbot`, o `"agent": "krakbot"` en `.claude/settings.json` | Tool Agent |
| Codex | `.codex/agents/krakbot.toml` | "KrakBot, ..." | Subagentes de Codex |
| Gemini | `.gemini/agents/krakbot.md` | "KrakBot, ..." (sin `@`) | Solo desde la sesión principal: un subagente de Gemini no puede llamar a otros agentes |
| Copilot | `.github/agents/krakbot.agent.md` | Selector de agentes | Tool `agent`, donde la superficie lo permita |

### Usalo como agente principal

Si le pedís a Claude "usá krakbot", corre como **subagente**: trabaja en su propio contexto, solo ves su informe final,
no podés hablarle mientras trabaja y puede que no pueda delegar. Como **agente principal** conversás con él, ves cada
paso y respondés sus dos pausas de aprobación. Esa es la forma pensada.

## Ajustalo a tu gusto

Arriba de cada archivo de agente hay un bloque **Optional settings**, comentado. Descomentá una línea para cambiarla.
Solo `name` y `description` son obligatorios. Esta tabla relaciona lo que querés con el ajuste que lo hace:

| Quiero... | Claude | Codex | Gemini | Copilot |
|---|---|---|---|---|
| Elegir el modelo | `model` | `model` | `model` | `model` |
| Esfuerzo de razonamiento | `effort` | `model_reasoning_effort` | – | – |
| Aleatoriedad | – | – | `temperature` | – |
| Limitar tools | `tools`, `disallowedTools` | `features.*` | `tools` | `tools` |
| Tope de turnos / tiempo | `maxTurns` | – | `max_turns`, `timeout_mins` | – |
| Modo de permisos | `permissionMode` | de la sesión padre | – | – |
| Sumar servidores MCP | `mcpServers` | de la sesión padre | `mcpServers` | `mcp-servers` (GitHub.com / CLI) |
| Memoria persistente | `memory` | `features.memories` (interruptor) | – | – |
| Precargar skills | `skills` | `[[skills.config]]` (desactivar) | – | – |
| Git worktree aislado | `isolation: worktree` | – | – | – |
| Correr en segundo plano / color | `background`, `color` | – | – | – |
| Controlar quién lo puede iniciar | – | – | – | `disable-model-invocation`, `user-invocable` |

`–` significa que esa marca no tiene un equivalente en su archivo de agente. Los archivos de agente tienen la lista
completa con los valores permitidos.

Dos cosas a tener en cuenta si cambiás `tools`:

- **Claude:** dejá `Agent` y `Skill`, o KrakBot no puede delegar ni cargar skills. Dejá `omitClaudeMd` en `false`.
- **Copilot:** dejá el alias `agent` por el mismo motivo.

Para cambiar **cómo se comporta** (no solo sus ajustes), editá el cuerpo en Markdown del archivo de agente. Si lo hacés,
aplicá el mismo cambio en los otros tres archivos para que las marcas sigan alineadas.

## Memoria

KrakBot **hoy no tiene una función de memoria propia**. Hay dos cosas distintas que la gente llama memoria:

**1. Estado del proyecto: ya resuelto, con archivos.** Lo que SDD necesita entre sesiones vive en el repo: `.ai/current`,
`specs/<tipo>/<slug>/{spec,plan,tasks,review}.md` y `.ai/project-context.md`. Está versionado, funciona igual en todas las
marcas y cualquier sesión (incluso de otra marca) lo retoma. Dejalo ahí, **no** en una herramienta de memoria.

**2. Conocimiento aprendido: decisiones, trampas, preferencias.** Viene apagado. Lo podés prender de dos formas:

| Opción | Marcas | Cómo |
|---|---|---|
| **Memoria propia del agente** | Claude | Descomentá `memory: project` en `krakbot.md`. |
| **Engram** (servidor MCP de memoria) | Claude, Codex, Gemini, Copilot | Instalalo, corré `engram setup <agente>` y reiniciá. |

### Memoria propia del agente (Claude)

| `memory:` | Se guarda en | ¿Versionado? |
|---|---|---|
| `project` (el que recomienda la doc de Claude) | `.claude/agent-memory/krakbot/` | Sí, se comparte con el equipo |
| `local` | `.claude/agent-memory-local/krakbot/` | No |
| `user` | `~/.claude/agent-memory/krakbot/` | No, compartida entre todos tus proyectos |

Activada, Claude le agrega al agente las instrucciones de memoria, carga las primeras 200 líneas / 25 KB de su
`MEMORY.md` y habilita `Read`, `Write` y `Edit` para que mantenga los archivos. La doc de Claude también sugiere decirle
al agente cuándo usarla. Pegá esto en el cuerpo de `krakbot.md`:

```markdown
## Memory
Before starting, check your memory for decisions and pitfalls about this project. When you finish, save what a future
session would need: decisions and their reasons, conventions, gotchas. Never store SDD state (spec, plan, task status)
in memory: the files in specs/ are the source of truth.
```

> No probado acá: la doc de Claude describe `memory` para subagentes y no aclara si también aplica cuando KrakBot corre
> como agente principal con `--agent`. Probalo y verificá que `.claude/agent-memory/krakbot/` se llene de archivos.

### Engram

[Engram](https://github.com/Gentleman-Programming/engram) (MIT) le da memoria persistente a los agentes vía MCP: una base
SQLite local en `~/.engram/engram.db` con búsqueda de texto completo, que reconoce el proyecto actual. Hay otros
proyectos sin relación que también se llaman "Engram"; esta sección habla de ese.

```bash
brew install gentleman-programming/tap/engram      # otros métodos de instalación: ver el repo de Engram
engram setup claude-code                           # o: codex | gemini-cli | vscode-copilot
```

Reiniciá el agente después de `engram setup`. Funciona a nivel de sesión, así que **KrakBot no necesita cambios** para
usarlo. El proyecto Engram describe un protocolo para agentes: orientarse con `mem_context`, `mem_search` antes de repetir
trabajo, `mem_save` para conocimiento duradero y `mem_session_summary` antes de terminar. Si tu herramienta no aplica ese
protocolo sola, pegá esto en el cuerpo del archivo de agente:

```markdown
## Memory
If the Engram tools (mem_*) are available: call mem_context at the start, mem_search before repeating work, mem_save
for decisions and gotchas worth keeping, and mem_session_summary before you finish. Never store SDD state in memory:
the files in specs/ are the source of truth.
```

Si restringís `tools`, permití también las tools de Engram. Otros servidores MCP de memoria funcionan igual: se
configuran en la sesión, o por agente con `mcpServers` (Claude, Gemini) o `mcp-servers` (Copilot en GitHub.com / CLI).
En Codex, los servidores MCP se configuran en la sesión padre.

> No probado acá: no corrí Engram junto con KrakBot en ninguna marca, y los comandos `engram setup` salen del README de
> Engram.

## Traspaso entre marcas

Todo pasa por `.ai/current` y `specs/`. Arrancá una spec con una marca y seguí con KrakBot en otra. Solo lanza el CLI de
otro proveedor si se lo pedís.

## Qué se probó

| | Estado |
|---|---|
| Claude | Corrida SDD completa con las dos pausas de aprobación, 14 tests en verde, revisión independiente verde |
| Codex | Retomó desde los artefactos de Claude y manejó un cambio de requisito actualizando primero la spec |
| Gemini, Copilot | No se corrieron (no había esos CLIs al construirlo). Los formatos siguen la doc de cada proveedor |
| Ciclo de revisión amarilla/roja, implementación paralela multi-agente | No se corrieron |
