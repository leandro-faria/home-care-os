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

## Current checkpoint

The [two flows](architecture/02-container-diagram.md) and [offline walkthrough](architecture/two-flows.html) describe the design. The [read-only tools](architecture/03-read-only-tools.md) run locally against an in-memory SQLite fixture. Model calls and session identity are simulated. PostgreSQL, authentication, the web app and a live provider are still future work. Start with the [reproduction commands](../README.md#run-the-read-only-tools).

**Suggested next exercise.** Use the same fictional records for three paths. A known section opens directly, a search request uses keywords, and a count request uses a category and time window. Design a test for an ambiguous question before connecting a real model. Discuss how the application obtains the authorized patient scope before adding an HTTP endpoint.

## Still open

Who can publish each protocol? How should per-procedure permissions be granted? What is the smallest useful set of facts for escalation? Which model provider, if any, improves lookup over direct controls? Compare text search with semantic retrieval before adding embeddings. The initial diagram uses PostgreSQL jobs as one option. Amazon SQS and RabbitMQ remain candidates. No infrastructure has been provisioned.
