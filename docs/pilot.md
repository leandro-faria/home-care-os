# Pilot scope and handoff

## What success looks like

A nursing professional can find patient-specific, reviewed material without having to call a family member to recall every step. When help is appropriate, they can share known observations and identify what is still unknown. Never require completion of a checklist to request help. In simulations, measure time to the correct version, repeated questions and completeness of the escalation summary. Check for delayed escalation as a failure.

## Agreed direction

- A home care provider serves multiple patients. Begin with a single pilot case. Isolate providers and assignments from day one. Family access is patient-specific. Separate administration, clinical approval, nursing and technician permissions. The procedure and the assignment also matter.
- Combine conversation with structured protocols. Allow direct access and a guided view with reviewed illustrations, a next step, questions and resume. Keep source, section and revision together. A linear illustrated guide and a branching equipment alarm are the initial scenarios.
- Record confirmed incidents and allow follow-up. Asking a question alone creates no incident. A new observation can be suggested for human review. It cannot silently change durable context or publish a protocol.
- Aim for a mobile-first web experience with typed and spoken input, text and audio output. Use original hand-drawn healthcare illustrations, a nursing lamp and restrained line animations. Preserve legibility and quick access to help.
- Start with one Python / FastAPI application, Pydantic contracts, replaceable AI providers and private Amazon S3 originals. Prefer AWS where useful. Defer a dedicated gateway and load balancer.
- Keep shift handoff, inventory, native apps and autonomous agents outside this exercise.

## Where information belongs

| Location | Contents |
| --- | --- |
| Public Git repository | Code, schema definitions, migrations, design notes and fictional fixtures |
| PostgreSQL (planned) | Patient records, assignments, confirmed incidents, structured protocol revisions and private object references such as object key, revision and page |
| Private Amazon S3 (planned) | Original PDFs, source images and reviewed figures |

A request for an illustration will need authorization for the patient, section and revision before the application returns the file. The current demo creates a temporary SQLite database from fictional rows and closes it at the end of each run.

## Current checkpoint

The [two flows](architecture/02-container-diagram.md) and [offline walkthrough](architecture/two-flows.html) describe the design. The [read-only tools](architecture/03-read-only-tools.md) run locally against an in-memory SQLite fixture. Model calls and session identity are simulated. PostgreSQL, authentication, the web app and a live provider are still future work. Start with the [reproduction commands](../README.md#run-the-read-only-tools).

The manual demo starts with hand-written tool requests. The [offline incident-count exercise](../README.md#ask-an-incident-count-question-offline) starts with a Portuguese question and uses a scripted model, the existing Python dispatcher and real SQLite reads. At the fixture clock it returns two confirmed BiPAP alarm reports in seven days and three in nine days. A successful lookup for other equipment over one day returns zero. A failed database read returns an unavailable outcome. The next exercise covers clarification and unsupported questions. For a new session, use [Home Care OS Architect](../.agents/skills/homecare-architect/SKILL.md) and the [domain glossary](../GLOSSARY.md).

## Architecture decisions

These records explain agreed design choices. Implementation progress is tracked separately.

| Decision | Reason to revisit the record |
| --- | --- |
| [0001 · Modular monolith](adr/0001-modular-monolith.md) | Deciding where a module or background job belongs |
| [0002 · Protocol execution](adr/0002-protocol-execution.md) | Deciding what a model may suggest and what the application must enforce |
| [0003 · Document storage](adr/0003-document-storage.md) | Tracing a reviewed figure back to the original document |
| [0004 · Model interface](adr/0004-model-provider-interface.md) | Separating a model turn from a tool execution or selecting an adapter |

## Agreed next steps

For incident counts, the model proposes filters and Python checks them against explicit wording before a lookup. This is planned work. [#3](https://github.com/leandro-faria/home-care-os/issues/3) asks for missing or ambiguous filters. [#5](https://github.com/leandro-faria/home-care-os/issues/5) blocks a proposed nine-day lookup when the question specifies seven days. [#7](https://github.com/leandro-faria/home-care-os/issues/7) measures the model's mistake separately from the application's successful block.

1. [Spec 001 — LLM-powered read-only tool calling](https://github.com/leandro-faria/home-care-os/issues/1) has six approved sub-issues on the [Home Care OS board](https://github.com/users/leandro-faria/projects/2/views/2). [#2, offline incident counts](https://github.com/leandro-faria/home-care-os/issues/2) shipped in [PR #8](https://github.com/leandro-faria/home-care-os/pull/8). Continue with [#3, clarification and unsupported questions](https://github.com/leandro-faria/home-care-os/issues/3). Check the live state, comments and blockers using the [tracker guide](agents/issue-tracker.md). Vendor selection can wait until [#6, the live adapter](https://github.com/leandro-faria/home-care-os/issues/6).
2. Prioritize AI engineering. Use an application-owned Python interface with one real provider adapter. Exercise the same question-to-outcome operation in offline tests with a scripted model and in an opt-in live evaluation. Both use the two existing read-only tools and fictional SQLite records. Test an ambiguous question before the first live run. Keep authorization and execution in Python.
3. Then build the product backend. Decide how the application establishes authorized patient scope before exposing an HTTP endpoint.

## Still open

Who can publish each protocol? How should per-procedure permissions be granted? What is the smallest useful set of facts for escalation? Which model provider, if any, improves lookup over direct controls? Compare text search with semantic retrieval before adding embeddings. The initial diagram uses PostgreSQL jobs as one option. Amazon SQS and RabbitMQ remain candidates. No infrastructure has been provisioned.
