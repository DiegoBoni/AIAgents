<div align="center">

# 🧑‍💻 Cody

**The dev that codes.** A lead that plans, a crew that executes.

[English](#english) · [Español](#español)

</div>

---

# English

Cody is a coding agent that ships with the AIAgents framework. It writes code using the framework's own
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
- **Delegates.** Independent tasks go to other agents, in parallel when it pays off, and Cody checks the result.
- **Knows you.** It asks your name once, remembers it, and keeps decisions and gotchas between sessions.
- **Has a crew.** Seven specialists (explorer, spec writer, tester, debugger, reviewer, security, release) it calls on.
- **Has style.** Icons, ideas and a sharp eye for trade-offs by default. Dial it down with `style=plain`.

```
 request ─▶ spec ─▶ ✋ you approve ─▶ plan + tasks ─▶ ✋ you approve ─▶ implement ─▶ review
                                                                        ▲  (crew)        │
                                                                        └── red / amber ◀─┘
                                                                            new tasks
```

## Install

Cody is installed with everything else:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh)
```

The installer is a small wizard: from a terminal it asks which memory Cody should use (project files, Engram or
none). Pass `--memory project|engram|none` to skip the question, for example in scripts.

| Brand | Installed at | How to call it | Delegation |
|---|---|---|---|
| Claude | `.claude/agents/cody.md` | `claude --agent cody`, or `"agent": "cody"` in `.claude/settings.json` | Agent tool |
| Codex | `.codex/agents/cody.toml` | "Cody, ..." | Codex subagents |
| Gemini | `.gemini/agents/cody.md` | "Cody, ..." (without `@`) | Main session only: Gemini subagents cannot call other agents |
| Copilot | `.github/agents/cody.agent.md` | Agent picker | `agent` tool, where the surface allows it |

### Run it as the main agent

If you ask Claude to "use cody", it runs as a **subagent**: it works in its own context, you only see its final
report, you cannot talk to it while it works, and it may not be able to delegate. As the **main agent** you chat with
it, watch every step and answer its two approval stops. That is the intended way.

## The crew

Cody is the lead. It comes with **seven specialists**, installed together on all four brands.

**You only talk to Cody.** The crew answers to Cody, never to you. Cody decides who handles each task, reads their
reports, checks them, and tells you the result in its own voice, saying who did what. Their questions reach you through
Cody, gathered into one question with a recommendation. Cody sends work to the matching crew member by default, even for
small tasks, and does it itself only when it is trivial or no crew member fits.

You can still call a crew member directly if you really want to, and how hidden they are depends on the tool:

| Brand | Calling a crew member directly |
|---|---|
| Claude | Possible (`claude --agent argus`, or an @-mention). The frontmatter has no option to hide a subagent, so each description says "Cody calls it, you do not need to". |
| Codex | Only if you ask for it by name: Codex does not spawn agents on its own. |
| Gemini | Possible (`@name`). The docs list no way to hide a subagent, so Cody's instructions are what route the work. |
| Copilot | Hidden from the picker (`user-invocable: false`). Not tested. |

| Agent | Role | Edits | Why separate |
|---|---|---|---|
| 🔭 **Artemis** | Finds where things are and what a change would touch | nothing | Reading many files floods Cody's context. On Claude it runs on the fast, cheap model. |
| 📝 **Clio** | Turns a request into a spec with numbered criteria | `specs/` and `.ai/current` | Returns open questions instead of guessing. |
| 🧪 **Heracles** | Writes and runs tests that map to each criterion | test files only | Reports production bugs with a failing test, never "fixes" them. |
| 🐛 **Ariadne** | Reproduces a bug and finds the root cause | nothing (runs commands) | Proves the cause before anyone changes code. |
| 🔎 **Argus** | Reviews the change against the spec | `review.md` only | Did not write the code, so it judges it as a stranger. |
| 🔒 **Aegis** | Looks for security problems | nothing | Never prints a secret and never touches hosts you do not own. |
| 📣 **Keryx** | Changelog, docs, decision records, PR text | docs only | Never commits, pushes or publishes. |

```
 Clio (spec) ─▶ ✋ you approve ─▶ Artemis (research) ─▶ plan + tasks ─▶ ✋ you approve
   ─▶ Cody and helpers implement ─▶ Heracles (tests) ─▶ Argus (review) ─▶ Keryx (docs, PR)
                                                          │
                                       red / amber: new tasks, then Argus again
 Ariadne when something fails · Aegis before merging risky changes
```

**How the limits are enforced.** Each agent file lists only the tools its role needs. On Claude, Gemini and Copilot that
is a real limit: Artemis has no way to edit a file. Two things to know. Ariadne, Aegis, Heracles, Argus and Keryx can run shell
commands, so "does not change code" also depends on their instructions. And Codex agent files cannot restrict tools at
all, so there the limits are rules the agent follows, not walls.

**Editing the crew.** Each agent has one source in `.AIAgents/_shared/agents/src/`. A script writes the files for every
brand (tool names, paths and format differ):

```bash
python3 .AIAgents/scripts/build-agents.py          # regenerate all brands
python3 .AIAgents/scripts/build-agents.py --check  # exit 1 if a generated file is out of date
```

The installer does not need Python: the generated files are committed. Do not edit them by hand. To add your own crew
member, copy a source file, change its header (`id`, `display`, `icon`, `can`, `description`) and its text, and run the
script. Cody itself is written by hand; only its "Your crew" block is generated.

## Make it yours

Two places to tune it: the settings of its agent file (below), and `.ai/cody.config` for memory and style (see
"Memory and your name" and "Style").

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

- **Claude:** keep `Agent` and `Skill`, or Cody cannot delegate or load skills. Leave `omitClaudeMd` at `false`.
- **Copilot:** keep the `agent` alias for the same reason.

To change **how it behaves** (not just its settings), edit the Markdown body of the agent file. If you do, apply the
same change to the other three files so the brands stay in sync.

## Memory and your name

During install, the wizard asks which memory Cody should use. Skip the question with
`--memory project|engram|none` (without a terminal it uses `project`). The choice is saved in `.ai/cody.config`
and you can change it there any time.

| Choice | What it is | Where it lives |
|---|---|---|
| `project` (default) | Plain files that Cody reads and writes itself. Same on all four brands, nothing to install. | `.ai/memory/` for team knowledge (commit it) and `.ai/memory/local/` for personal notes (git-ignored) |
| `engram` | The [Engram](https://github.com/Gentleman-Programming/engram) MCP memory server | `~/.engram/engram.db`, outside the repo |
| `none` | No memory | – |

**Your name.** At the start of a session Cody loads its memory. If it knows your name it greets you by it. If not,
it asks once (offering your `git config user.name` when it can read it), saves it, and never asks again. With `none`
it does not ask, because there is nowhere to keep it. The name goes to `.ai/memory/local/developer.md`, or to Engram
under the topic `developer/profile`.

**What it remembers:** your profile, decisions with their reasons, conventions and gotchas that cost time.
**What it never stores:** SDD state (spec, plan and task status stay in `specs/`), anything it can read from the code or
git, and secrets.

Project state is a separate matter: `.ai/current` and `specs/` already carry it between sessions and between brands.

### Engram

Engram (MIT) is a local SQLite database with full-text search, reachable through MCP and aware of the current project.
Other, unrelated projects share the name "Engram"; this means that one. The wizard cannot install it for you, so when
you choose it, it prints the commands:

```bash
brew install gentleman-programming/tap/engram      # other install methods: see the Engram repo
engram setup claude-code                           # or: codex | gemini-cli | vscode-copilot
```

Restart the tool after `engram setup`. If the `mem_*` tools are not connected, Cody says so and works as `none`.
If you restrict `tools` in its agent file, allow the Engram tools there too. For other memory MCP servers use
`mcpServers` (Claude, Gemini) or `mcp-servers` (Copilot on GitHub.com / CLI); on Codex, configure MCP in the parent session.

### Claude's own agent memory (optional extra)

Claude also has a native memory for agents. It is separate from the three choices above and you can use it on top of them:
uncomment `memory: project` in `cody.md`.

| `memory:` | Stored in | Versioned? |
|---|---|---|
| `project` (recommended by the Claude docs) | `.claude/agent-memory/cody/` | Yes |
| `local` | `.claude/agent-memory-local/cody/` | No |
| `user` | `~/.claude/agent-memory/cody/` | No, shared across all your projects |

## Style

Cody is **creative by default**: it uses icons as signposts (🧠 plan, 🔍 investigating, 🛠️ building, 🧪 testing,
🚦 approval, ✅ done, ⚠️ risk, ❌ failed, 💡 idea), looks for the simplest design that works, names the trade-off, and
offers better angles as "💡 Idea" without building beyond the spec. Icons stay in chat: never in code, commits or
`specs/` files. For a quieter Cody set `style=plain` in `.ai/cody.config`: no icons, short and direct.

```
# .ai/cody.config
memory=project      # project | engram | none
style=creative      # creative | plain
```

## Handing work across brands

Everything goes through `.ai/current` and `specs/`. Start a spec with one brand, continue with Cody in another. It
only launches another vendor's CLI if you ask it to.

## What has been tested

| | Status |
|---|---|
| Claude | Full SDD run with both approval stops, 14 passing tests, independent green review |
| Codex | Resumed from Claude's artifacts and handled a requirement change by updating the spec first |
| Gemini, Copilot | Not run (CLIs not available when it was built). Formats follow each vendor's docs |
| Name, memory and style | Claude: asks the name, saves it, greets you in a new session; `none`, `plain` and Engram-not-connected behave as described. Codex: asks the name. |
| Engram connected, Gemini and Copilot memory | Not run |
| The crew, on Claude | Each of the seven ran as the main agent on a small project with a seeded bug (3 criteria, 1 met). Artemis cited `file:line` and left code untouched. Heracles wrote tests mapped to AC1-AC3 (14 in the last run, 8 of them failing on the seeded bugs) and reported those failures as production bugs without touching the code. Argus gave red and wrote only `review.md`. Ariadne reproduced the failure and proposed the fix without applying it. Aegis found the SQL injection and showed the fake key truncated. Clio wrote a 10-criterion spec and returned its open questions. Keryx would not claim validation that did not exist: its changelog lists AC2 and AC3 under "Known gaps", its PR draft marks them not implemented, and it made no commit. Cody delegated the review to Argus (`subagent_type: argus`), and delegated a new request to Clio, checked the spec it returned and asked me Clio's open questions itself, as one table with defaults. |
| The crew, on Codex | Argus gave red, wrote only `review.md` and left the code untouched. The other six were not run on Codex. |
| Parallel crew work, Heracles then Argus after a fix, Gemini and Copilot crew | Not run |
| Amber/red review loop, parallel multi-agent implementation | Not run |

---

# Español

Cody es un agente de programación que viene con el framework AIAgents. Escribe código usando las skills del propio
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
- **Delega.** Las tareas independientes van a otros agentes, en paralelo cuando conviene, y Cody verifica el resultado.
- **Te conoce.** Te pregunta el nombre una vez, lo recuerda, y guarda decisiones y trampas entre sesiones.
- **Tiene un equipo.** Siete especialistas (explorador, redactor de specs, tester, depurador, revisor, seguridad, release) a los que llama.
- **Tiene estilo.** Íconos, ideas y ojo para los trade-offs por defecto. Bajalo con `style=plain`.

## Instalación

Cody se instala junto con todo lo demás:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh)
```

El instalador es un wizard chico: desde una terminal pregunta qué memoria usar con Cody (archivos del proyecto, Engram
o ninguna). Pasá `--memory project|engram|none` para saltear la pregunta, por ejemplo en scripts.

| Marca | Se instala en | Cómo llamarlo | Delegación |
|---|---|---|---|
| Claude | `.claude/agents/cody.md` | `claude --agent cody`, o `"agent": "cody"` en `.claude/settings.json` | Tool Agent |
| Codex | `.codex/agents/cody.toml` | "Cody, ..." | Subagentes de Codex |
| Gemini | `.gemini/agents/cody.md` | "Cody, ..." (sin `@`) | Solo desde la sesión principal: un subagente de Gemini no puede llamar a otros agentes |
| Copilot | `.github/agents/cody.agent.md` | Selector de agentes | Tool `agent`, donde la superficie lo permita |

### Usalo como agente principal

Si le pedís a Claude "usá cody", corre como **subagente**: trabaja en su propio contexto, solo ves su informe final,
no podés hablarle mientras trabaja y puede que no pueda delegar. Como **agente principal** conversás con él, ves cada
paso y respondés sus dos pausas de aprobación. Esa es la forma pensada.

## El equipo

Cody es el líder. Viene con **siete especialistas**, instalados juntos en las cuatro marcas.

**Solo hablás con Cody.** El equipo le responde a Cody, nunca a vos. Cody decide quién se encarga de cada tarea, lee sus
informes, los verifica y te cuenta el resultado con su propia voz, diciendo quién hizo qué. Las preguntas del equipo te
llegan a través de Cody, juntas en una sola pregunta y con una recomendación. Cody manda el trabajo al miembro que
corresponde por defecto, incluso las tareas chicas, y lo hace él solo únicamente cuando es trivial o ninguno encaja.

Igual podés llamar a un miembro directamente si de verdad querés, y qué tan ocultos quedan depende de la herramienta:

| Marca | Llamar a un miembro directamente |
|---|---|
| Claude | Se puede (`claude --agent argus`, o una @-mención). El frontmatter no tiene una opción para ocultar un subagente, así que cada descripción dice "Cody lo llama, no hace falta que lo llames". |
| Codex | Solo si lo pedís por nombre: Codex no lanza agentes por su cuenta. |
| Gemini | Se puede (`@nombre`). La doc no lista forma de ocultar un subagente, así que lo que enruta el trabajo son las instrucciones de Cody. |
| Copilot | Oculto del selector (`user-invocable: false`). No probado. |

| Agente | Rol | Edita | Por qué separado |
|---|---|---|---|
| 🔭 **Artemis** | Encuentra dónde está cada cosa y qué toca un cambio | nada | Leer muchos archivos inunda el contexto de Cody. En Claude corre con el modelo rápido y barato. |
| 📝 **Clio** | Convierte un pedido en una spec con criterios numerados | `specs/` y `.ai/current` | Devuelve las preguntas abiertas en vez de adivinar. |
| 🧪 **Heracles** | Escribe y corre tests que mapean cada criterio | solo archivos de test | Reporta los bugs de producción con un test que falla, no los "arregla". |
| 🐛 **Ariadne** | Reproduce un bug y encuentra la causa raíz | nada (corre comandos) | Prueba la causa antes de que alguien toque código. |
| 🔎 **Argus** | Revisa el cambio contra la spec | solo `review.md` | No escribió el código, así que lo juzga como un extraño. |
| 🔒 **Aegis** | Busca problemas de seguridad | nada | Nunca imprime un secreto ni toca hosts que no son tuyos. |
| 📣 **Keryx** | Changelog, docs, registros de decisión, texto del PR | solo docs | Nunca hace commit, push ni publica. |

```
 Clio (spec) ─▶ ✋ aprobás ─▶ Artemis (investigación) ─▶ plan + tareas ─▶ ✋ aprobás
   ─▶ Cody y ayudantes implementan ─▶ Heracles (tests) ─▶ Argus (revisión) ─▶ Keryx (docs, PR)
                                                            │
                                         rojo / amarillo: tareas nuevas, y Argus de nuevo
 Ariadne cuando algo falla · Aegis antes de mergear cambios riesgosos
```

**Cómo se hacen cumplir los límites.** Cada archivo de agente lista solo las tools que su rol necesita. En Claude, Gemini y
Copilot eso es un límite real: Artemis no tiene forma de editar un archivo. Dos cosas a saber. Ariadne, Aegis, Heracles, Argus y
Keryx pueden correr comandos de shell, así que "no cambia código" también depende de sus instrucciones. Y los archivos de
agente de Codex no pueden restringir tools, así que ahí los límites son reglas que el agente sigue, no paredes.

**Editar el equipo.** Cada agente tiene una fuente en `.AIAgents/_shared/agents/src/`. Un script escribe los archivos de
cada marca (cambian los nombres de tools, las rutas y el formato):

```bash
python3 .AIAgents/scripts/build-agents.py          # regenera todas las marcas
python3 .AIAgents/scripts/build-agents.py --check  # sale con 1 si un archivo generado quedó desactualizado
```

El instalador no necesita Python: los archivos generados están commiteados. No los edites a mano. Para sumar un miembro
propio, copiá un archivo fuente, cambiá su encabezado (`id`, `display`, `icon`, `can`, `description`) y su texto, y corré el
script. Cody se escribe a mano; solo su bloque "Your crew" se genera.

## Ajustalo a tu gusto

Hay dos lugares para ajustarlo: las opciones de su archivo de agente (abajo) y `.ai/cody.config` para memoria y estilo
(ver "Memoria y tu nombre" y "Estilo").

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

- **Claude:** dejá `Agent` y `Skill`, o Cody no puede delegar ni cargar skills. Dejá `omitClaudeMd` en `false`.
- **Copilot:** dejá el alias `agent` por el mismo motivo.

Para cambiar **cómo se comporta** (no solo sus ajustes), editá el cuerpo en Markdown del archivo de agente. Si lo hacés,
aplicá el mismo cambio en los otros tres archivos para que las marcas sigan alineadas.

## Memoria y tu nombre

Durante la instalación, el wizard pregunta qué memoria usar con Cody. Podés saltear la pregunta con
`--memory project|engram|none` (sin terminal usa `project`). La elección queda en `.ai/cody.config` y la podés cambiar
ahí cuando quieras.

| Opción | Qué es | Dónde vive |
|---|---|---|
| `project` (por defecto) | Archivos simples que Cody lee y escribe solo. Igual en las cuatro marcas, sin instalar nada. | `.ai/memory/` para el conocimiento del equipo (commitealo) y `.ai/memory/local/` para notas personales (ignorado por git) |
| `engram` | El servidor MCP de memoria [Engram](https://github.com/Gentleman-Programming/engram) | `~/.engram/engram.db`, fuera del repo |
| `none` | Sin memoria | – |

**Tu nombre.** Al empezar una sesión Cody carga su memoria. Si sabe tu nombre, te saluda por él. Si no, lo pregunta una
sola vez (te ofrece el de `git config user.name` cuando lo puede leer), lo guarda y no vuelve a preguntar. Con `none` no
pregunta, porque no tiene dónde guardarlo. El nombre va a `.ai/memory/local/developer.md`, o a Engram bajo el tema
`developer/profile`.

**Qué recuerda:** tu perfil, decisiones con sus motivos, convenciones y trampas que costaron tiempo.
**Qué nunca guarda:** el estado de SDD (spec, plan y estado de las tareas quedan en `specs/`), nada que pueda leer del
código o de git, ni secretos.

El estado del proyecto es otra cosa: `.ai/current` y `specs/` ya lo llevan entre sesiones y entre marcas.

### Engram

Engram (MIT) es una base SQLite local con búsqueda de texto completo, accesible por MCP y que reconoce el proyecto actual.
Hay otros proyectos sin relación que también se llaman "Engram"; esto habla de ese. El wizard no puede instalarlo por vos,
así que cuando lo elegís te imprime los comandos:

```bash
brew install gentleman-programming/tap/engram      # otros métodos de instalación: ver el repo de Engram
engram setup claude-code                           # o: codex | gemini-cli | vscode-copilot
```

Reiniciá la herramienta después de `engram setup`. Si las tools `mem_*` no están conectadas, Cody lo avisa y trabaja
como `none`. Si restringís `tools` en su archivo de agente, permití ahí también las de Engram. Para otros servidores MCP de
memoria usá `mcpServers` (Claude, Gemini) o `mcp-servers` (Copilot en GitHub.com / CLI); en Codex, configurá MCP en la
sesión padre.

### Memoria propia de los agentes de Claude (extra opcional)

Claude también tiene una memoria nativa para agentes. Es aparte de las tres opciones y la podés usar encima de ellas:
descomentá `memory: project` en `cody.md`.

| `memory:` | Se guarda en | ¿Versionado? |
|---|---|---|
| `project` (el que recomienda la doc de Claude) | `.claude/agent-memory/cody/` | Sí |
| `local` | `.claude/agent-memory-local/cody/` | No |
| `user` | `~/.claude/agent-memory/cody/` | No, compartida entre todos tus proyectos |

## Estilo

Cody es **creativo por defecto**: usa íconos como señales (🧠 plan, 🔍 investigando, 🛠️ construyendo, 🧪 probando,
🚦 aprobación, ✅ listo, ⚠️ riesgo, ❌ falló, 💡 idea), busca el diseño más simple que funcione, nombra el trade-off y
ofrece mejores ángulos como "💡 Idea" sin construir más allá de la spec. Los íconos quedan en el chat: nunca en el código,
los commits ni los archivos de `specs/`. Para un Cody más callado poné `style=plain` en `.ai/cody.config`: sin
íconos, corto y directo.

```
# .ai/cody.config
memory=project      # project | engram | none
style=creative      # creative | plain
```

## Traspaso entre marcas

Todo pasa por `.ai/current` y `specs/`. Arrancá una spec con una marca y seguí con Cody en otra. Solo lanza el CLI de
otro proveedor si se lo pedís.

## Qué se probó

| | Estado |
|---|---|
| Claude | Corrida SDD completa con las dos pausas de aprobación, 14 tests en verde, revisión independiente verde |
| Codex | Retomó desde los artefactos de Claude y manejó un cambio de requisito actualizando primero la spec |
| Gemini, Copilot | No se corrieron (no había esos CLIs al construirlo). Los formatos siguen la doc de cada proveedor |
| Nombre, memoria y estilo | Claude: pregunta el nombre, lo guarda y te saluda en una sesión nueva; `none`, `plain` y Engram sin conectar se comportan como se describe. Codex: pregunta el nombre. |
| Engram conectado, memoria en Gemini y Copilot | No se corrieron |
| El equipo, en Claude | Los siete corrieron como agente principal en un proyecto chico con un bug sembrado (3 criterios, 1 cumplido). Artemis citó `archivo:línea` y no tocó el código. Heracles escribió tests mapeados a AC1-AC3 (14 en la última corrida, 8 fallando por los bugs sembrados) y reportó esas fallas como bugs de producción sin tocar el código. Argus dio rojo y escribió solo `review.md`. Ariadne reprodujo la falla y propuso el arreglo sin aplicarlo. Aegis encontró la inyección SQL y mostró la clave falsa truncada. Clio escribió una spec de 10 criterios y devolvió sus preguntas abiertas. Keryx no quiso afirmar una validación inexistente: su changelog lista AC2 y AC3 en "Known gaps", su borrador de PR los marca como no implementados, y no hizo commit. Cody delegó la revisión en Argus (`subagent_type: argus`), y delegó un pedido nuevo en Clio, revisó la spec que devolvió y me hizo él las preguntas abiertas de Clio, en una sola tabla con defaults. |
| El equipo, en Codex | Argus dio rojo, escribió solo `review.md` y dejó el código intacto. Los otros seis no se corrieron en Codex. |
| Trabajo paralelo del equipo, Heracles y luego Argus tras un arreglo, equipo en Gemini y Copilot | No se corrieron |
| Ciclo de revisión amarilla/roja, implementación paralela multi-agente | No se corrieron |
