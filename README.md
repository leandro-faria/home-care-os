# Home Care OS

Help home nursing teams find the current approved guidance for their assigned patient and communicate what they already know when they need help. Contact options must remain available at every step.

**Stage** · Design and local learning exercises with fictional data. No clinical deployment.

## Start here

1. Read the [pilot scope and handoff](docs/pilot.md) for decisions, open questions and the next task.
2. Read the [system context](docs/architecture/01-system-context.md) and [container and sequence diagrams](docs/architecture/02-container-diagram.md). The diagrams describe a target design.
3. Open [two-flows.html](docs/architecture/two-flows.html) in a browser from a local checkout to explore five offline scenarios. Select **Tool calling** for the incident example.
4. Follow [AGENTS.md](AGENTS.md) when contributing with an assistant.

Keep all examples fictional. Private source files, identifying details, transcripts, credentials and clinical directives belong outside this repository.

## Run the read-only tools

With [uv](https://docs.astral.sh/uv/) installed, run these commands from the repository root. The first run downloads Python and locked dependencies as needed.

```sh
uv --directory api run --locked python -m homecare.demo
uv --directory api run --locked pytest -q
uv --directory api run --locked ruff check .
```

The demo prints two simulated model calls and their actual local SQL results. No credentials, network calls to a model, Docker or persistent database are needed. [Trace the code and decisions](docs/architecture/03-read-only-tools.md).
