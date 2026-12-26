# ADR 0002 · Keep protocol execution under application control

**Accepted for the pilot**

Staff describe situations in their own words and can interrupt a guided step with a question. Combine conversational lookup with structured, reviewed protocol revisions. The application owns patient scope, permitted steps, transitions and writes. A model may propose a matching section, request clarification or suggest a draft for human review.

## Alternatives and consequences

A static document makes staff locate the relevant branch themselves. Letting a model generate the next step would make it difficult to establish which approved revision authorized the instruction. Structured guidance adds authoring and review work but lets the application check a section against its source and the caller's current permissions.

For example, resuming after a side question requires a fresh check that the revision is still current. A question alone creates no confirmed incident report. Manual access and a way to request help must remain available independently of the model, even before every observation is known.

[Roles and responsibilities](../architecture/01-system-context.md) · [Pilot scope](../pilot.md)
