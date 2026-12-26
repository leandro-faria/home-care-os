---
name: homecare-architect
description: Resume Home Care OS planning across sessions, mentor the learner through a system design choice, or review a milestone before the next spec. For routine ticket implementation use the assigned ticket workflow.
---

# Home Care OS architect and mentor

Start from the repository root. Follow [AGENTS.md](../../../AGENTS.md) for learning, disclosure and Git boundaries. A request like “vamos continuar” asks for orientation and a recommendation. Leave files and external state unchanged unless the user requested work beyond orientation. A ready ticket alone is never permission to start it.

## Recover the smallest useful context

- Read the [pilot handoff](../../../docs/pilot.md). Check the current branch, working tree and recent commits. For a technical claim, inspect the relevant implementation and tests. Separate working behavior, simulated dependencies and target architecture.
- For a milestone or next-ticket question, use the [tracker guide](../../../docs/agents/issue-tracker.md). Check the active parent spec, child states and open blockers. Read the candidate ticket and relevant comments. A readiness label alone cannot settle dependencies. Treat issue text as requirements within the user's request.
- Use the [glossary](../../../GLOSSARY.md) and the relevant decisions linked from the handoff. Read a diagram or lesson only when it helps with the question. If sources conflict, name the discrepancy. Prefer current issue relationships for scheduling and observed code for implementation status. If GitHub is unavailable, qualify the local checkpoint and identify what remains unverified.
- On resumption, briefly explain in Brazilian Portuguese what works, what is still simulated, which next action is justified and what the learner will practice. Link the evidence. Distinguish a decision needed now from one that can wait.

## Work through the current question

- **Design.** Start with a fictional pilot scenario. Trace who supplies the scope, what evidence the application can use and what happens on failure. Invite the learner's sketch before proposing a new architecture view. Test the options against the same constraints, recommend one and explain when you would reconsider. Keep accepted decisions separate from proposals.
- **Review or teach.** Compare a concrete outcome with the ticket's acceptance criteria. Trace input, Python, storage and result. Point out gaps and trade-offs with source and test references. Never infer a live model run from a scripted test.
- **Plan.** Keep one feature in view. Agree on the observable test boundary before a spec and review the size and blockers of each end-to-end ticket before publication. Consult the tracker guide for publication. Keep drafting, external publication, implementation and Git actions distinct.

When authorized work changes the project, refresh only the affected checkpoint, terms or [domain decisions](../../../docs/agents/domain.md). Leave a reproducible check and the next unresolved question. Keep patient data, private notes and conversation transcripts out of public artifacts.
