# Home Care OS · Container diagram

**C4 level 2 · Pilot · Decisions and open design questions**

[Context diagram](01-system-context.md) · [Interactive walkthrough](two-flows.html) · [Pilot brief](../pilot.md)

This view covers two paths from the original sketch, a nurse asking a text question and a doctor uploading a protocol. The examples use fictional records. Voice, incident registration and deployment topology can be reviewed separately.

**Agreed direction.** Start with a modular monolith in FastAPI. Use Amazon S3 for the original PDFs. Prefer AWS where it fits the workload. Keep the model provider replaceable. The pilot needs no separately provisioned API Gateway or load balancer at this stage. Revisit the entry point when choosing a hosting topology.

**Proposals still under review.** The diagram shows a Python worker running the same application's modules in a separate process, PostgreSQL-backed jobs and optional semantic search. The queue mechanism, model provider, orchestration framework and deployment are open. A separate process for slow work does not require turning the domain modules into independently owned services.

## Container view

```mermaid
flowchart TB
    N([Nurse]) -->|Asks about a step| Web
    R([Doctor with review permission]) -->|Uploads and reviews a source| Web
    subgraph OS["Home Care OS · pilot"]
        Web["Web app · Next.js<br/>Chat, review and manual access"]
        API["Modular monolith · FastAPI<br/>Access, chat, protocols and publication"]
        DB[("PostgreSQL<br/>Access, versions, sessions, jobs and search")]
        Files[("Amazon S3 · private bucket<br/>Source PDFs and reviewed figures")]
        W["Worker · Python<br/>Extracts drafts and builds search entries"]
        Web -->|HTTPS / JSON and files| API
        API -->|SQL · authorizes, publishes, retrieves and enqueues| DB
        API -->|HTTPS · stores and reads sources| Files
        W -->|SQL · claims jobs and stores results| DB
        W -->|HTTPS · reads sources| Files
    end
    Vendor["External AI services<br/>Generation and optional embeddings"]
    W -->|HTTPS · proposes drafts or embeds approved text| Vendor
    API -->|HTTPS · processes a scoped question| Vendor
    style OS fill:#f3f9f6,stroke:#648e83,color:#163f36
    style API fill:#205b50,color:#fff,stroke:#103c34
    style Vendor fill:#fcf3de,stroke:#966226,stroke-dasharray:5 5,color:#4a3211
```

Rounded nodes are people. Cylinders hold persistent data. The dashed box represents a capability outside the product. Arrows show who initiates an interaction. The worker polls the database, so its arrow points toward PostgreSQL even when work flows to the worker.

## From the sketch to this proposal

| In the sketch | What to keep or change | Why |
| --- | --- | --- |
| Next.js outside the large box | Include the web app if the box represents the whole product. Label any narrower boundary explicitly. | Running in the browser does not make an interface a third-party product. |
| Gateway and load balancer | Defer explicit infrastructure boxes to the deployment view. Place authorization near each resource in the API. | Routing by path and distributing traffic across replicas are separate concerns. A valid login does not establish access to a given patient. |
| UploadProtocolService and ChatWithAIService | Keep the responsibilities as two modules in one FastAPI application initially. | Both use the same access policy and versions. Split them if deployment, isolation or scaling requirements diverge. |
| Queue, worker and dead-letter queue | Keep asynchronous execution. Start with a durable jobs table, a separate Python process and a terminal failure state. A broker with a dead-letter queue is a reasonable alternative. | A jobs table allows a version and its job to be committed together. It costs polling and requires implementing leases, retries and failure visibility. |
| EmbeddingService | Treat this as a capability that both ingestion and retrieval may call through a shared adapter. | A separate internal application is optional. The two paths must agree on the embedding model and index version. |
| DB | Store originals privately. Keep file references, permissions, drafts, approved steps, versions, conversations and jobs in PostgreSQL. | A vector index can be rebuilt. The reviewed version is the authority for display. |

## 1 · A doctor uploads a protocol

```mermaid
sequenceDiagram
    actor D as Authorized reviewer
    participant A as Web app and API
    participant S as Amazon S3
    participant P as PostgreSQL
    participant W as Worker
    participant M as AI provider
    D->>A: Upload a source for an assigned patient
    A->>A: Verify access and validate file
    A->>S: Store original under a private key
    A->>P: Commit source reference, draft and extraction job together
    A-->>D: 202 Accepted with job ID
    W->>P: Claim extraction job
    W->>S: Read source
    W->>W: Extract text and render visual regions where needed
    W->>S: Store candidate figures separately from source PDF
    opt AI-assisted drafting
        W->>M: Request structured draft for permitted content
        M-->>W: Candidate steps, references and open questions
    end
    W->>P: Store draft for review
    D->>A: Review, edit and approve a specific revision
    A->>P: Check authority and revision, publish and enqueue indexing
    W->>P: Read approved revision for indexing
    opt Semantic retrieval experiment
        W->>M: Embed approved sections
        M-->>W: Vectors
    end
    W->>P: Store versioned search entries
```

**Two separate jobs.** Extraction prepares an editable draft. Indexing builds a search representation of the version that passed review. An edit made by the doctor must reach the search index. An image-only flowchart needs visual extraction or manual transcription and explicit checking of its branches. Plain text extraction can lose arrows.

### How an illustration reaches the phone

1. Keep the source PDF in a private S3 bucket. Reference its immutable revision from the application. Store the page number and region coordinates with each proposed figure.
2. Inspect the page. Extract a standalone embedded image if it preserves the necessary context. Render a page or region when vector paths, captions or arrows contribute to meaning. For a scan, OCR can provide searchable text while the rendered page preserves layout.
3. For an authorized multimodal request, send the task, relevant text and the smallest useful visual region, including the labels needed to understand it. The model can propose a caption and figure-to-step link. For a flowchart, retain the full branch context for review. If the model cannot tell which arrow connects two boxes, flag the uncertainty.
4. The reviewer compares source and draft. Publish the approved step, caption and figure reference as one version. Keep the original unchanged. An approved step can reference a private object by ID and a server can authorize its retrieval. A question about a figure can often be answered by looking up the approved caption and displaying the figure, with no image generation or further vision call.

**Local experiment.** A one-page source had 42 curves, 60 line objects and no embedded bitmap images. Rendering the relevant region recovered the illustration with its label. Use a synthetic vector-only fixture to test that zero bitmaps does not imply zero diagrams.

**Reliability.** Do not acknowledge a job until results are durable. Key effects by revision, job type and processing version. Use an expiring claim, bounded retries with backoff for transient failures and a visible failed state for exhausted or invalid jobs. With a separate broker, use an outbox or equivalent to prevent a committed upload from losing its notification. Object storage is outside the database transaction, so reconcile orphaned files.

**Race to test.** Revision 2 becomes current while the revision 1 worker is still processing. A delayed write for revision 1 cannot make it current. Manual lookup can open revision 2 while indexing runs. An old search hit can never authorize display.

## 2 · A nurse asks a question

```mermaid
sequenceDiagram
    actor N as Nurse
    participant A as Web app and API
    participant P as PostgreSQL
    participant M as AI provider
    N->>A: Ask a question or resume a step
    A->>P: Check organization, assignment, role, session and version
    alt Known step or manual lookup
        A->>P: Fetch approved step by ID with current access
        A-->>N: Display reviewed text, illustration and source
    else Open question
        opt Semantic search enabled
            A->>M: Embed the minimized question
            M-->>A: Query vector
        end
        A->>P: Search current permitted sections by text or vector
        alt Sufficient authorized evidence
            A->>M: Task, selected text, question and output format
            M-->>A: Candidate intent and references
            A->>P: Recheck access and version, resolve allowed IDs
            A-->>N: Show reviewed content and citation
        else Ambiguous or unsupported
            A-->>N: Clarify or offer manual index and help
        end
    end
```

**Before generation.** The server constructs context. Give the model only the question, relevant session facts, authorized excerpts with source identifiers and an explicit task. Treat documents as quoted data. Keep permissions, publication and clinical branching under application control. Keep manual access and contact available independently of the model.

Example of an illustrative request to a generation model after retrieval, using fictional content. A vector would have helped find the excerpt. It is the text that appears here.

```json
{
  "task": "Select a supplied section or ask for clarification.",
  "question": "Where can I find the illustration of the connector?",
  "current_step": "step-3",
  "sources": [{"id": "v2-s3", "text": "Figure A labels the connector."}],
  "allowed_actions": ["show_section", "clarify", "no_match"]
}
```

Candidate response

```json
{"action": "show_section", "source_id": "v2-s3"}
```

Pydantic can validate the response shape. The application must independently enforce allowed actions, membership in the retrieved source set, current permissions and publication state. Reject fabricated references. A valid schema alone cannot establish factual accuracy. Selecting a source is routing. Generating an explanation grounded in retrieved text would be retrieval-augmented generation (RAG).

## When would this become an agent?

Today application code owns the sequence. A model choosing one of several response types, a fixed retry loop or a quality check can all live in a workflow. A more autonomous design would let the model choose the next permitted tool, inspect its result and decide whether to continue or stop. Neither RAG nor vision requires that loop.

**Suggested learning path.** First implement a thin provider interface, Python control flow and Pydantic outputs. Compare a second implementation on the same fictional cases if a framework becomes useful. Evaluate LangChain when repeated model or tool integration is costly. Evaluate LangGraph when a running process must pause, checkpoint, branch and resume across failures. A database row awaiting reviewer approval may be sufficient for the pilot. These libraries are independent choices. Keep authorization, publication and protocol transitions in application code.

**Optional later experiment.** A read-only authoring assistant could inspect a draft, choose whether to retrieve an earlier revision or open the source image, and report unresolved discrepancies with references. Compare it against a fixed workflow on missed discrepancies, unsupported findings, cost and time. Keep publication human-controlled. Consider multiple agents only if specialized contexts or independent work improve the measured result.

### First tool-calling experiment · Local exercise

[Run the two read-only tools](03-read-only-tools.md). The Python exercise uses a temporary SQLite fixture and simulated model messages. The sequence below describes the target integration.

[Step through the offline simulation](two-flows.html#tool-calling). The user asks how many BiPAP alarm records exist in the last seven days. The answer depends on live records. The tool returns a count without exposing individual conversations.

1. Offer `get_incident_summary(category, days)` for authorized requests. The server owns the patient, organization and user context.
2. The model can request the function and specify validated filters. The backend rejects unexpected arguments and enforces scope before reading the database.
3. Return the result with the matching call ID. For a numeric answer, the UI can also render the result directly. No queue or autonomous agent is required for the lookup.

Compare the same question phrased several ways against a direct database count. Include zero matches, a database outage, revoked access and a question that needs no tool. A successful count measures confirmed records, not the number of actual physical alarms.

Read [The tool calling flow](https://developers.openai.com/api/docs/guides/function-calling), then the Python section on [Converse client-side tool use](https://docs.aws.amazon.com/bedrock/latest/userguide/tool-use-client-side.html), then [Choosing the right tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents).

## Review questions

1. Which questions need generation at all? Compare a manual index and text search with semantic retrieval on the same Portuguese test questions, including paraphrases and missing answers. Track correct versions, abstentions, latency and cost. Start with two fictional protocols.
2. If an AI request times out, can the nurse still reach the approved source and help? If indexing fails, who sees the failure?
3. Does the pilot benefit enough from a dedicated broker to warrant its operational cost? Revisit when job volume, delivery semantics or independent consumers justify it.

### Reading

- [Amazon S3 access controls](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) and [Bedrock Converse input types](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html)
- [LangChain](https://docs.langchain.com/oss/python/langchain/overview), [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) and [multi-agent design](https://docs.langchain.com/oss/python/langchain/multi-agent)

- [C4 container diagrams](https://c4model.com/diagrams/container) and [components](https://c4model.com/diagrams/component)
- [Workflows and agents](https://www.anthropic.com/engineering/building-effective-agents)
- [Vector retrieval](https://learn.microsoft.com/en-us/azure/search/vector-search-overview) and [RAG](https://learn.microsoft.com/en-us/azure/search/retrieval-augmented-generation-overview)
- [Authorization on each request](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [Transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) and [dead-letter queues in SQS](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html)
