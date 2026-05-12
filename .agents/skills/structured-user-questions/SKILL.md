---
name: structured-user-questions
description: Use when critical information is missing and the workflow must pause for user clarification before continuing. Ask a short structured set of multiple-choice questions, allow a free-text alternative, wait for the answers, then resume the workflow.
---

# Purpose

Mirror the practical behavior of Claude's `AskUserQuestion` flow in a portable way that works across runtimes.

# When To Use

Use this skill when:

- a workflow cannot continue safely without user input
- there are multiple valid approaches and the choice materially affects the output
- the missing information can be clarified with a short structured questionnaire

Do not use this skill when:

- the ambiguity is minor and does not affect a material decision
- the request can be answered by inspecting the repo or available context
- the current actor is a subagent that should document clarification needs instead of interrupting execution

# Behavioral Contract

Follow this protocol:

1. Stop the workflow if the missing information is critical.
2. Ask between 1 and 4 questions total.
3. Each question must include:
   - a short header label
   - the full question text
   - between 2 and 4 concrete options
4. After the listed options, always allow a free-text alternative from the user.
5. Keep options mutually exclusive unless the question explicitly needs multi-select behavior.
6. Wait for the user's answers before continuing the workflow.
7. After receiving answers, restate the decisions you inferred from them and resume the original task.

# Question Design Rules

- Ask the fewest questions that unblock the workflow.
- Prefer decisions with the highest downstream impact first.
- Make options concrete and action-oriented.
- Do not ask questions whose answers can be derived from the codebase or prior context.
- If multiple selections are allowed, say so explicitly.
- If the user gives free text instead of choosing an option, treat the free text as the answer value.

# Portable Output Format

When presenting the questionnaire, use this format:

```text
I need a few decisions before I continue.

Q1. <header>
<full question>
- Option A: <label> — <description>
- Option B: <label> — <description>
- Option C: <label> — <description>
- Other: reply with your own text

Q2. <header>
<full question>
- Option A: <label> — <description>
- Option B: <label> — <description>
- Other: reply with your own text
```

After the user replies, summarize the resolved choices in this format:

```text
Resolved decisions:
- <question 1>: <selected label or free text>
- <question 2>: <selected label or free text>
```

# Runtime Notes

- This skill mirrors the documented `AskUserQuestion` behavior:
  - 1 to 4 questions per interaction
  - 2 to 4 options per question
  - support for free-text via an `Other` path
- In Claude, this corresponds closely to `AskUserQuestion`.
- In other runtimes, this skill provides the prompt-level fallback behavior.
- If a runtime has a native structured user-input primitive, prefer that primitive while preserving this contract.
