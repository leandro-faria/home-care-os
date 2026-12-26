# Working on Home Care OS

Start by reading [the pilot handoff](docs/pilot.md), checking the current branch, working tree and recent commits, and reading the relevant tests. A fresh session may have no access to earlier conversations. Preserve unrelated local work.

- Discuss product and architecture choices in Brazilian Portuguese. Write repository documentation, code and tests in English. Use natural Portuguese examples for user input.
- For a consequential decision, present one question at a time with concrete alternatives and trade-offs. Give the learner the first opportunity to draw a new architecture view. Review it together before adopting it.
- Implement and test one observable behavior at a time. At each checkpoint, explain the result in chat with an example, a labeled diagram, a real code excerpt, links to code and tests, and a reproducible verification command. Offer a deeper written or narrated video lesson and wait for the learner's choice.
- Update the handoff when a decision, working behavior or next task changes. Distinguish implemented behavior from proposed architecture. Keep design explanations beside the implementation.
- Use only fictional test data. Keep patient materials, private notes, prompts containing real data and credentials out of Git, issues, logs and external AI requests.
- The application owns permissions, protocol versions, transitions and writes. A model can request a bounded lookup. Keep help accessible even if the model fails. Never infer clinical approval from admin access.
