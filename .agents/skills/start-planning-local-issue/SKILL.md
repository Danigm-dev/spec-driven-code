---
name: start-planning-local-issue
description: Analyze a local issue artifact in this repository, invoke relevant analyzers in parallel, and write a robust implementation plan under doc/features/<issue_title>/PLAN.md. Never call remote GitHub APIs.
---

# Local Planning Workflow for Issue `$ARGUMENT$`

## Input

Local issue reference: `$ARGUMENT$` (issue title, issue folder name, or path under `doc/issues/`).

## Local-Only Policy (Mandatory)

- All planning work must stay local to this repository.
- Never run `gh` commands.
- Never run `git fetch`, `git pull`, `git push`.
- Never post comments to remote issues.

## Setup Phase

1. Resolve issue artifact from `doc/issues/<issue_title>/ISSUE.md` (or provided local path).
2. Read issue title and content from that local file.
3. Create `doc/features/<issue_title>/`.

Folder naming examples:

1. "feature: Add dark mode support for dashboard widgets" -> "Add dark mode support for dashboard widgets"
2. "bug: Fix login form not validating empty email fields" -> "Fix login form not validating empty email fields"
3. "chore: Update dependencies and remove deprecated APIs" -> "Update dependencies and remove deprecated APIs"

## Analysis Phase

1. Read full local issue content from `ISSUE.md`.
2. Analyze requirements and context thoroughly.
3. If clarification is needed:
   - list all questions clearly
   - ask the user for answers
   - record resolved clarifications in a local notes file under `doc/issues/<issue_title>/`.

## Exploration Phase

1. Read `.agents/skills/start-planning-local-issue/analyzer-catalog.md`.
2. Select the analyzers relevant to the issue.
3. Call the selected analyzers in parallel.
4. Pass each analyzer:
   - the feature name
   - the exact `doc/features/<issue_title>/` output path
   - a concrete prompt describing the exploration task
5. Wait for all analyzers to finish.

## Planning Phase

1. Read every file generated under `doc/features/<issue_title>/`.
2. Combine the analyzers' findings with your own judgment.
3. Write a comprehensive implementation plan to:

```text
doc/features/<issue_title>/PLAN.md
```

The plan must be explicit about:

- implementation steps
- files to change
- constraints and risks
- testing expectations

The plan must also include a dedicated `Validation Contract` section.

The purpose of the `Validation Contract` is to define what must be proven before the issue can be considered complete, without overcommitting to implementation-shaped unit tests too early.

For each requirement or behavior slice, capture:

- requirement id or short name
- scenario or triggering condition
- expected observable behavior
- acceptance check
- minimum validation layer (`unit|integration|e2e|manual`)
- why that validation layer is needed
- known gaps or residual risk

Rules for the `Validation Contract`:

- Focus on externally observable behavior and pass/fail conditions.
- Define what success means before implementation starts.
- Do not require exact unit test names, exact test file paths, or mock designs unless they are already obvious from existing repository structure.
- Prefer stable validation surfaces such as API behavior, persisted state transitions, emitted events, CLI output, or user-visible workflow outcomes.
- If a requirement cannot yet be expressed as an observable acceptance check, stop and ask the user for clarification before finalizing the plan.
- Use analyzer findings, especially testing-related findings, to justify the minimum validation layer and identify verification gaps.

The `testing expectations` section should remain focused on execution strategy, likely test layers, sequencing of checks, and broader verification needs.

The `Validation Contract` section should remain focused on what must be demonstrated for the requirement to count as complete.

## Output

When finished, report the path:

```text
doc/features/<issue_title>/PLAN.md
```

The user should review that plan before implementation starts.
