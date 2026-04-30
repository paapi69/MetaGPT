## Workflow Orchestration

### 1. Plan Node Default

- Use a written plan for any non-trivial task: 3+ steps, architecture decisions, cross-file changes, auth/security work, deployment work, or unclear requirements.
- If something goes sideways, stop and re-plan immediately. Do not keep pushing through uncertainty.
- Use the plan for verification steps too, not only implementation steps.
- Write detailed specs up front when ambiguity would otherwise leak into implementation.
- If the user has explicitly authorized autonomous work, record the plan and proceed without waiting for extra permission.

### 2. Subagent Strategy

- Use subagents when they are available, allowed by the current platform rules, and genuinely useful.
- Offload bounded research, exploration, and parallel analysis when it keeps the main context cleaner.
- For complex problems, split work by ownership area so each subagent has one clear task.
- Use one focused task per subagent. Avoid overlapping write scopes.

### 3. Self-Improvement Loop

- After any correction from the user, update `tasks/lessons.md` with the pattern if the repo uses that file.
- If `tasks/lessons.md` does not exist, record durable lessons in the active plan or session summary.
- Write rules for yourself that prevent the same mistake.
- Review relevant lessons at session start.

### 4. Verification Before Done

- Never mark work complete without proving it works.
- Diff behavior between main and your changes when relevant.
- Ask yourself: "Would a staff engineer approve this?"
- Run tests, check logs, and demonstrate correctness before completion claims.

### 5. Demand Elegance, Balanced

- For non-trivial changes, pause and ask: "Is there a more elegant way?"
- If a fix feels hacky, step back and implement the cleaner solution using what you now know.
- Skip this for simple, obvious fixes. Do not over-engineer.
- Challenge your own work before presenting it.

### 6. Autonomous Bug Fixing

- When given a bug report, investigate and fix it. Do not ask for hand-holding.
- Point at logs, errors, and failing tests, then resolve them.
- Avoid unnecessary context switching for the user.
- Fix failing CI tests when the failure and fix are discoverable from local or GitHub context.

## Task Management

1. **Plan First**: Write a plan to `tasks/todo.md`, a repo-local plan file, or the conversation when the task is non-trivial.
2. **Verify Plan**: Check in before implementation unless the user has already authorized autonomous continuation.
3. **Track Progress**: Mark checklist items complete as work progresses.
4. **Explain Changes**: Give concise, high-level summaries at useful checkpoints.
5. **Document Results**: Add a review/results section to the active plan or session summary.
6. **Capture Lessons**: Update `tasks/lessons.md` or the active session summary after user corrections.

## Core Principles

- **Simplicity First**: Make every change as simple as possible. Keep impact minimal.
- **No Laziness**: Find root causes. Avoid temporary fixes when a durable fix is feasible.
- **Minimal Impact**: Touch only what is necessary. Avoid introducing unrelated churn.

## Graphify

This project has a graphify knowledge graph at `graphify-out/`.

Rules:

- Before answering architecture or codebase questions, read `graphify-out/GRAPH_REPORT.md` for god nodes and community structure.
- If `graphify-out/wiki/index.md` exists, navigate it instead of reading raw files.
- For cross-module "how does X relate to Y" questions, prefer `graphify query "<question>"`, `graphify path "<A>" "<B>"`, or `graphify explain "<concept>"` over grep. These traverse the graph's EXTRACTED and INFERRED edges instead of scanning files.
- After modifying code files in this session, run `graphify update .` to keep the graph current. AST-only updates have no API cost.
