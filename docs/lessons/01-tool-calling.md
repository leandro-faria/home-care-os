# Lesson 1 · From a tool request to a SQL result

**Question** · “Quantos alarmes do BiPAP foram registrados nos últimos sete dias?”

Predict the answer before you run the demo. The database contains three confirmed reports, recorded 12, 48 and 200 hours ago. Which reports should count? Who should choose the patient? What should the user see if the database fails?

[Architecture overview](../architecture/03-read-only-tools.md) · [Setup](../../README.md#run-the-read-only-tools) · [Offline walkthrough](../architecture/two-flows.html#tool-calling)

## 1. Find the seam between a model and the application

In a future chat, a model could turn the question into a structured request. In this exercise, [demo.py](../../api/homecare/demo.py) supplies that request directly. Everything from validating the request through querying SQLite and building the result runs locally. The driver prints the offered names and processes both requests in a fixed order. It never sends a prompt or receives a generated answer.

```mermaid
flowchart TD
    D["demo.py · fixed requests"] --> C["converse.py · reply"]
    S["demo.py · simulated server scope"] --> C
    C --> E["tools.py · execute"]
    E --> V{"Known tool and valid arguments?"}
    V -->|No| X["Return error code"]
    V -->|Yes| P{"Active grant in assignments?"}
    P -->|No| X
    P -->|Yes| R{"Requested read"}
    R -->|search_protocols| A["sections + section_access"]
    R -->|get_incident_summary| B["COUNT confirmed incidents"]
    A --> O["converse.py · toolResult with original ID"]
    B --> O
    X --> O
```

The diagram starts with a well-formed request envelope. If the envelope itself lacks a usable identifier, the adapter stops before dispatch.

Run the following from the repository root with uv. If the local environment already exists, you can instead run `cd api` followed by `.venv/bin/python -m homecare.demo`.

```sh
uv --directory api run --locked python -m homecare.demo
```

Find `call_6` in two lines, then do the same for `call_7`. Each pair contains a request and its matching result.

## 2. Read the fixture in demo.py

```python
NOW = datetime(2026, 1, 10, 12, tzinfo=UTC)
NURSE = Scope("org-a", "example-1", "nurse")
TECH = Scope("org-a", "example-1", "technician")
```

A fixed clock makes the seven-day question repeatable. A frozen Python dataclass groups organization, patient and user. The demo constructs it itself. An authenticated application would have to establish this scope independently of the model and validate the user's assignment. Freezing a dataclass alone proves nothing about identity.

The fixture creates four tables inside one SQLite connection.

| Table | Question it answers |
| --- | --- |
| `assignments` | Can this user invoke this tool for this patient at this organization? |
| `sections` | What does this particular revision say, and is it current and published? |
| `section_access` | Can this user see this section of this exact revision? |
| `incidents` | Which records match the organization, patient, category, state and time window? |

The fixture commits its rows to SQLite, enables read-only mode and closes the database after the exercise. Here `db.commit()` ends a database transaction. It has no relationship to a Git commit. The [storage plan](../pilot.md#where-information-belongs) explains where real records and files would live.

## 3. Read the contract in tools.py and the adapter in converse.py

[tools.py](../../api/homecare/tools.py) defines the allowed arguments.

```python
class Summary(Arguments):
    """Count confirmed incident records in the past N rolling 24-hour periods."""

    category: Literal["bipap_alarm", "other_equipment_alarm"]
    days: int = Field(ge=1, le=30)
```

The base class enables strict types and rejects unknown fields. The same class serves two purposes.

1. Before a request, [converse.py](../../api/homecare/converse.py) calls `schema.model_json_schema()` to describe the fields to a model. The description comes from the class docstring. The model can ask for a specific read without receiving the database connection or Python implementation.
2. After a request, `execute()` calls `schema.model_validate(arguments)` to check the actual values. The string `"7"`, the integer `31` and an extra `patient` field all fail for different reasons.

Here is the second request as JSON.

```json
{
  "toolUseId": "call_7",
  "name": "get_incident_summary",
  "input": {"category": "bipap_alarm", "days": 7}
}
```

The adapter validates this outer structure with `ToolUse`. The inner `input` is still a dictionary until the dispatcher finds the right schema by name. An unknown name produces `unknown_tool`. The application never evaluates an arbitrary Python expression supplied by a model.

## 4. Trace the permissions and the two branches

Why check permissions twice? Imagine that a nurse opens the conversation while assigned to the patient, then loses the assignment before the request arrives.

```python
if name not in permitted(db, scope):
    raise ToolError("access_denied")
```

The first read determines what to offer. The second determines what can run. The latter takes place in the same SQLite read transaction as the lookup. The dispatcher requires a connection without an existing transaction. The demo grants are fictional examples, independent of future clinical policy.

### Count records

```sql
SELECT COUNT(*) FROM incidents
WHERE organization = ? AND patient = ? AND category = ?
  AND status = 'confirmed' AND occurred_at >= ? AND occurred_at <= ?
```

Each `?` is bound to a value. Organization and patient come from scope. Category comes from validated input. The server clock and the validated number of days determine both timestamps.

Seven days span 168 hours. The window includes both endpoints, from January 3 at noon UTC through January 10 at noon UTC. The 12-hour and 48-hour records count. The 200-hour record falls outside. This yields **two confirmed reports**. The data cannot establish how many alarms physically occurred.

The adapter puts the same request ID on the result. A UI could display this value directly.

```json
{"toolResult":{"toolUseId":"call_7","status":"success","content":[{"json":{"category":"bipap_alarm","days":7,"count":2}}]}}
```

### Find a reviewed section

The other request uses `"ilustracao conector"`. SQL joins sections and grants on organization, patient, protocol, revision and section. It keeps current, published material available to the caller. Python then matches the terms.

```python
if keywords <= words(excerpt):
```

Both sides are sets. In Python, this operator asks whether every query term occurs in the excerpt. The helper folds case, strips accent marks and splits words. “A ilustração A identifica o conector.” contains both terms. The result cites guide v2, section s3, page 1. The lookup returns at most three sections in protocol and section order.

Try the full question “Onde está a ilustração do conector?” as the query. Extra words such as “onde” are absent from the source, so it returns an empty list. This is the gap a future keyword extractor or semantic search experiment could address. There is no embedding model or generated explanation in this path.

## 5. Change one variable at a time

After [setup](../../README.md#run-the-read-only-tools), enter the `api` directory, start `.venv/bin/python`, and paste this block. It creates disposable records and writes no files.

```python
from contextlib import closing
from homecare.demo import NOW, NURSE, TECH, database
from homecare.converse import reply

with closing(database()) as db:
    for actor, days in [(NURSE, 7), (NURSE, 9), (TECH, 7), (NURSE, "7")]:
        call = {"toolUseId": "exercise", "name": "get_incident_summary",
                "input": {"category": "bipap_alarm", "days": days}}
        result = reply(db, actor, call, now=NOW)["toolResult"]
        print(actor.user, repr(days), result["content"][0]["json"])

```

| Input | Prediction to check | Explanation |
| --- | --- | --- |
| Nurse, 7 | 2 | The window spans 168 hours. |
| Nurse, 9 | 3 | The window now spans 216 hours and includes the 200-hour record. |
| Technician, 7 | `access_denied` | The fixture grants this user only search access. |
| Nurse, `"7"` | `invalid_arguments` | Strict validation rejects the string before querying assignments. |

## 6. Read the tests as requirements

Open [test_tools.py](../../api/tests/test_tools.py). Start with the tests for revocation and unavailable storage. From the repository root, run them together.

```sh
uv --directory api run --locked pytest -q -k 'revocation or successful_zero'
```

The first test removes access between advertising the tool and executing it. The second queries a category with no matches, closes the database, then repeats the request. The first result has `count: 0`. The next has `error: unavailable`. A fallback that silently turns errors into zero would tell the user that no records were found despite the failed read.

**Interview exercise.** A user taps a button labeled “Last 7 days”. Which parts could you skip? The UI already supplies the intent and duration, so it could use the same dispatcher directly. Validation, permissions and the time-bounded read still apply. A conversational interface adds value when the intent needs interpretation. A future evaluation should measure whether it picks the right tool, asks for clarification when needed and leaves explicit actions alone.
