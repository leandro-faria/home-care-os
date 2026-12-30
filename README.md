# Home Care OS

Help home nursing teams find the current approved guidance for their assigned patient and communicate what they already know when they need help. Contact options must remain available at every step.

**Stage** · Design and local learning exercises with fictional data. No clinical deployment.

## Start here

Specs and tickets live in [GitHub Issues](https://github.com/leandro-faria/home-care-os/issues). Open [Spec 001 — LLM-powered read-only tool calling](https://github.com/leandro-faria/home-care-os/issues/1) for the full requirements and six linked sub-issues. The [project board](https://github.com/users/leandro-faria/projects/2/views/2) requires access.

1. Read the [pilot scope and handoff](docs/pilot.md) for decisions, open questions and the next task.
2. Read the [system context](docs/architecture/01-system-context.md) and [container and sequence diagrams](docs/architecture/02-container-diagram.md). The diagrams describe a target design.
3. Open [two-flows.html](docs/architecture/two-flows.html) in a browser from a local checkout to explore five offline scenarios. Select **Tool calling** for the incident example.
4. Study [Lesson 1 · From a tool request to a SQL result](docs/lessons/01-tool-calling.md) for a file-by-file exercise.
5. Open the repository root when working with a coding agent. [AGENTS.md](AGENTS.md) holds the shared workflow for Codex and Cursor. [CLAUDE.md](CLAUDE.md) imports it for Claude Code. In a fresh session, ask the agent to explain who controls Git and how to finish an implementation before it edits anything.

Keep all examples fictional. Private source files, identifying details, transcripts, credentials and clinical directives belong outside this repository.

## Resume an architecture session

Open this checkout in a fresh conversation and ask `$homecare-architect Vamos continuar de onde paramos.` If your client does not list the skill, ask it to read [the same instructions](.agents/skills/homecare-architect/SKILL.md) directly. The first response should identify the working behavior, the next unblocked action and the decision that can wait.

Use the [glossary](GLOSSARY.md) for domain vocabulary and the [decision index](docs/pilot.md#architecture-decisions) for rationale. The [pilot handoff](docs/pilot.md#current-checkpoint) records progress. Verify ticket state on GitHub before starting work.

## Run the read-only tools

With [uv](https://docs.astral.sh/uv/) installed, run these commands from the repository root. The first run downloads Python and locked dependencies as needed.

```sh
uv --directory api run --locked python -m homecare.demo
uv --directory api run --locked pytest -q
uv --directory api run --locked ruff check .
```

The demo prints two simulated model calls and their actual local SQL results. No credentials, network calls to a model, Docker or persistent database are needed. [Trace the code and decisions](docs/architecture/03-read-only-tools.md).

### Ask an incident-count question offline

Once the locked dependencies are installed, run these from the repository root:

```sh
uv --directory api run --locked --offline python -m homecare.ask_demo
uv --directory api run --locked --offline python -m homecare.ask_demo 'Quantos alarmes do BiPAP foram registrados nos últimos nove dias?'
uv --directory api run --locked --offline python -m homecare.ask_demo 'Na última semana, quantos registros confirmados de alarme do BiPAP tivemos?'
uv --directory api run --locked --offline python -m homecare.ask_demo 'Quantos alarmes de outros equipamentos foram registrados no último dia?'
```

The first command uses the seven-day question and reports two confirmed reports. The next three report three, two and zero, respectively. Python checks the fictional nursing assignment, reads the same in-memory SQLite fixture and renders the verified period, category and count. The scripted model supports the listed questions. Each run uses the fixed fixture clock and needs no model credentials.
