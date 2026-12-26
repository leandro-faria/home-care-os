# Home Care OS · System context

**C4 level 1 · Pilot · Review draft**

Home Care OS helps nursing staff follow approved guidance for an assigned patient and prepare a clear summary when they need help. This view shows who uses the product and which capabilities it requests from outside services.

```mermaid
flowchart LR
    F([Family Member])
    T([Nursing Technician])
    N([Registered Nurse])
    M([Clinical Reviewer])
    A([Home Care Admin])

    H["Home Care OS<br/>Provides patient-specific guidance<br/>through approved protocols<br/>and supports incident reporting"]
    AI["AI Services<br/>Language processing,<br/>embeddings and speech"]

    F -->|Provides patient context and documents| H
    T -->|Consults protocols and records observations| H
    N -->|Uses authorized protocols and manages incidents| H
    M -->|Reviews and approves clinical protocols| H
    A -->|Manages users and patient assignments| H
    H -->|Requests language and speech processing| AI

    style H fill:#246b60,color:#fff,stroke:#174b43
    style AI fill:#ececec,color:#333,stroke:#888,stroke-dasharray:5 5
```

The rounded shapes represent roles. Green marks the system under design. The dashed box represents an external dependency. Each arrow describes the action initiated by its source.

## Decisions behind the drawing

- A person can hold more than one role. Managing accounts and approving clinical content are separate permissions. Who can publish in the pilot remains open.
- Nurses and technicians see guidance according to their authorization for the patient and procedure.
- AI Services groups capabilities for this view. The drawing leaves the provider count and model choices open.
- If the AI service is unavailable, staff still need manual access to the current protocol and contact options.

## Next exercise · Container diagram

[Review the two-flow sketch](02-container-diagram.md) · [Explore the offline walkthrough](two-flows.html)

Keep this view intact. On a second canvas, draw the applications and data stores inside Home Care OS. Label each with its responsibility and any technology already chosen. Label each connection with its purpose.

Use the same diagram for four walkthroughs. Trace one row at a time.

| Scenario | Design question |
| --- | --- |
| Protocol upload and review | Where does a draft become an approved version, and who can trigger that change? |
| Voice question | What information leaves the product and what still works during an AI outage? |
| Guided protocol | How can a person pause, ask a question and resume if the protocol is still current? |
| Incident registration | What prevents a repeated confirmation from creating a duplicate? |

Create a separate sequence diagram only when the order of interactions needs a closer look.

[Pilot scope and handoff](../pilot.md) · [C4 context](https://c4model.com/diagrams/system-context) · [C4 containers](https://c4model.com/diagrams/container) · [C4 dynamics](https://c4model.com/diagrams/dynamic)
