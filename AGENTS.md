# Working on Home Care OS

## Start a session

Read [the pilot handoff](docs/pilot.md) for scope, current behavior and open decisions. Check `git status --short --branch` and recent commits. Read the relevant code and tests before proposing changes. Preserve existing edits. A new session may have no earlier conversation.

## Git belongs to the user

Leave changes local and unstaged by default, including documentation. The user uses branches to record each piece of work. You may suggest a branch name, commit subject or next Git step. Only perform a Git write when the user explicitly authorizes that action. This includes creating or switching branches, staging, committing, merging, rebasing, pushing and opening pull requests. Permission to implement a feature or commit locally does not authorize a push. Report which files changed and what remains local.

## Learn by building

- Converse in Brazilian Portuguese by default. Follow the user's language when they switch. Write project artifacts in English. Use natural Portuguese examples for product input.
- For each consequential product or architecture choice, discuss one question, compare options using a pilot scenario, recommend one with its trade-off and wait for the user's decision. Give the user the first opportunity to draw new architecture views. Review sketches together before adopting them.
- Implement and test one observable behavior at a time. Prioritize Python, databases and AI engineering in explanations. Keep frontend discussion brief unless requested.
- End each implementation with an in-chat walkthrough. Start from a concrete example, draw a small labeled diagram, quote actual code, link the implementation and test, and give a command with its expected result.
- Offer a deeper written lesson in chat or a narrated video. Wait for the user's choice before preparing it. Trace the actual input, backend, database and result file by file. Identify simulations and future components.

## Verify and hand off

Use the [README commands](README.md#run-the-read-only-tools) for backend changes. For docs, check links, code examples and diagrams. Review `git diff --check` and `git status --short --branch`, including untracked files. Report what ran and any remaining gaps. Update the pilot handoff when decisions, working behavior or the next exercise change.

## Protect the pilot

- This repository is public. Use fictional fixtures. Keep patient materials, private notes, transcripts, credentials and real patient prompts out of Git, issues, logs and external AI requests.
- The application owns permissions, protocol versions, transitions and writes. Models may request bounded lookups. Clinical approval requires separate permission from administration. Keep help accessible during AI failures.

## Agent skills

### Architecture and mentoring

For a fresh planning session, design discussion or milestone review, use [$homecare-architect](.agents/skills/homecare-architect/SKILL.md). If skill discovery is unavailable, read the linked instructions directly. A request to resume asks for orientation before implementation. Check the live tracker before recommending a ticket.

### Issue tracker

Use GitHub Issues for specs and tickets and the Home Care OS board for progress. See `docs/agents/issue-tracker.md`.

### Triage labels

Use the five default triage labels in `docs/agents/triage-labels.md`.

### Domain docs

Use the [glossary](GLOSSARY.md) and the [decision index](docs/pilot.md#architecture-decisions). See [domain conventions](docs/agents/domain.md).

The user's Git instructions apply to every skill, including `implement`. Leave changes local and unstaged unless explicitly authorized.
