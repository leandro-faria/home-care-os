# ADR 0004 · Own the model interface and start with one live adapter

**Accepted for [Spec 001](https://github.com/leandro-faria/home-care-os/issues/1)**

We want to learn tool calling while keeping a future vendor change local. Define the model turns, permitted tool descriptions, correlated results and available usage metadata in application terms. Keep SDK messages and credentials inside one real adapter. The existing Converse-shaped demonstration illustrates an exchange and leaves vendor selection open.

## Alternatives and consequences

Calling one SDK throughout the application would make the first exchange shorter but couple the question flow and tests to that vendor. A multi-provider library could help with many integrations while hiding the protocol details this exercise aims to teach. A narrow interface requires translation work now and lets us observe which differences actually matter before adding a second vendor.

Use the same question-to-outcome operation for deterministic offline tests and an explicitly enabled live evaluation. Substitute only the model in offline tests. Run real permission checks and read fictional records from SQLite. Keep SQL, evidence validation and [protocol authority](0002-protocol-execution.md) in the application.

An offline count proves the application can process a tool request. The live evaluation must separately show that the selected model can choose both reads and ask for clarification.
