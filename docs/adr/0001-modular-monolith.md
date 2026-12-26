# ADR 0001 · Start with a modular monolith

**Accepted for the pilot**

Protocol authoring and lookup both depend on patient assignments and the same publication state. Keep these responsibilities in modules of one Python application with FastAPI as the planned HTTP entry point. This keeps a change to a revision and its access rules understandable within one application while we learn how the boundaries behave.

## Alternatives and consequences

Separate services could scale and deploy independently, at the cost of coordinating authorization, failures and version changes over the network. The pilot accepts a shared release cycle. A background process may reuse the same modules for slow document work. Its queue remains open.

Defer a dedicated API gateway and load balancer until hosting requirements justify them. Revisit service separation if independent scaling or isolation becomes a measured need.

[Container proposal and request paths](../architecture/02-container-diagram.md)
