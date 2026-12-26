# Two read-only tools

[Run the demo](../../README.md#run-the-read-only-tools) · [Design walkthrough](two-flows.html#tool-calling) · [Pilot handoff](../pilot.md)

A model can ask the application for facts it does not have. The request is data. Python checks whether the caller can obtain the answer and performs the lookup. The demo supplies both requests by hand so you can inspect that boundary before paying for a model.

| Example question | Requested tool | Local result |
| --- | --- | --- |
| Onde está a ilustração do conector? | `search_protocols(query="ilustracao conector")` | Guide v2, section s3, page 1 and the approved excerpt |
| Quantos alarmes do BiPAP foram registrados nos últimos sete dias? | `get_incident_summary(category="bipap_alarm", days=7)` | Two confirmed records. The fixture has a third outside that window. |

## Trace one call

```mermaid
sequenceDiagram
    participant M as Simulated model
    participant A as Converse adapter
    participant T as Python tools
    participant D as In-memory SQLite
    A->>D: Read permitted tools for server scope
    A-->>M: Names, descriptions and argument schemas
    M->>A: call_7, get_incident_summary, category and days
    A->>T: Validate envelope and pass trusted scope separately
    T->>T: Check tool name and Pydantic arguments
    T->>D: Recheck assignment in a read transaction
    alt Authorized
        T->>D: Count confirmed records within scope and time window
        D-->>T: 2
        T-->>A: Category, days, count
    else Revoked
        T-->>A: access_denied
    end
    A-->>M: toolResult correlated with call_7
```

The **Tool calling** scenario in the HTML walkthrough continues to a possible second model turn. The local demo stops at the result. No natural-language routing, model evaluation or clinical guidance is implemented.

## Read the code

1. [demo.py](../../api/homecare/demo.py) creates a fictional organization, two users with different grants and a fixed clock. It enables read-only mode after loading records. These grants illustrate a policy choice for tests only. A real server would derive identity from an authenticated session.
2. [converse.py](../../api/homecare/converse.py) exports permitted JSON schemas and translates one simulated request into a result with the same ID. The adapter isolates the Bedrock-shaped envelope. No provider has been selected.
3. [tools.py](../../api/homecare/tools.py) validates arguments and checks the current assignment on every call. Try adding a patient ID to the input. Extra arguments fail validation before a query runs. Even a well-formed request can fail if access changed.
4. [test_tools.py](../../api/tests/test_tools.py) exercises both success and refusal. Look for the test that revokes access after the offer, then compare an empty result with a storage failure.

## Limits of this exercise

- Search requires all normalized keywords and returns up to three matches, ordered by protocol and section. It ignores accents and case. It does not handle paraphrases. The SQL query restricts the candidate set by provider, patient, user, publication state and section grant for that revision. Before displaying a selected reference in a future UI, recheck that it remains current and permitted.
- Counts use the recorded occurrence time, from the server clock minus 1–30 days through the server clock, inclusive, in UTC. Zero means the query succeeded and found no matching records. A failed lookup returns an error. The count cannot establish how many physical alarms occurred.
- SQLite keeps the example repeatable and disposable. The schema is a test fixture. The planned PostgreSQL design needs separate migration, isolation and concurrency tests. The functions have no public HTTP endpoint. Never accept a scope from a model or browser as proof of authorization.
- For a known section or an explicit count button, the application can invoke the same lookup directly. Model selection is useful to evaluate only when interpreting a free-form request.
