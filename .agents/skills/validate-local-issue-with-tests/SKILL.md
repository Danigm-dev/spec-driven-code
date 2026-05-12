---
name: validate-local-issue-with-tests
description: Validate a local issue implementation against the issue need, the implementation plan, and the Validation Contract by writing and running honest tests after code exists. Use this skill whenever the user wants an independent test-writing pass, contract-driven validation, proof that an implementation satisfies the original need, or a check that good-looking code has not drifted from the requirement. Never call remote GitHub APIs.
---

# Validate Local Issue With Tests

## Input

Local issue reference: `$ARGUMENT$` (issue title, issue folder name, or path under `doc/issues/`).

## Local-Only Policy (Mandatory)

- All validation work must stay local to this repository.
- Never run `gh` commands.
- Never run `git fetch`, `git pull`, `git push`.
- Never create remote PRs or remote comments.

## Source Of Truth Order

Use these inputs in this order of authority:

1. `doc/issues/<issue_title>/ISSUE.md`
2. `doc/features/<issue_title>/PLAN.md`
3. The `Validation Contract` section inside `PLAN.md`
4. The current implementation and existing tests

Treat the code as evidence, not as the specification.

## Preconditions

1. Resolve issue title from local issue artifact under `doc/issues/<issue_title>/ISSUE.md`.
2. Read `doc/features/<issue_title>/PLAN.md`.
3. Confirm that `PLAN.md` contains a `Validation Contract` section.

If the `Validation Contract` is missing or too vague to support honest validation:

- stop
- explain what is missing
- ask the user to fix the planning artifact before continuing

## Workflow

1. Read `ISSUE.md`, `PLAN.md`, and the `Validation Contract` carefully.
2. Read the existing test suite to understand what is already covered.
3. For each contract clause, ask: **"What real behavior could break without any existing test catching it?"** Only clauses that answer this question affirmatively need a new test. Clauses already covered by existing tests, or clauses that only prove that the language/framework behaves as designed, do not need new tests.
4. Inspect the implementation only for the clauses that passed the filter in step 3.
5. Design tests against the stated need and observable behavior, not against the implementation's preferred shape.
6. Write the minimum honest tests needed to prove or disprove the surviving clauses.
7. Run targeted tests first, then broader relevant checks when the behavior requires them.
8. Create a local validation report artifact at `doc/features/<issue_title>/VALIDATION.md`.
9. Report which contract clauses passed, failed, or remain unverified.

## Validation Rules

- Do not rewrite, soften, or reinterpret the requirement to fit the implementation.
- If the implementation is internally coherent but does not satisfy the stated need, report failure.
- Never modify application code, production code, or implementation behavior as part of this validation workflow.
- Prefer stable, observable validation surfaces such as API behavior, persisted state transitions, emitted events, CLI output, and user-visible workflow results.
- Use unit tests only when they are the honest minimum layer for the contract or when they protect a narrowly scoped rule that is not better expressed through integration behavior.
- When integration or end-to-end coverage is required to prove the need, do not replace it with unit-only coverage just because unit tests are easier to write.
- If a contract clause cannot be tested honestly with the current implementation, say so explicitly and mark it as unverified rather than forcing a weak test.
- Do not delete, weaken, or rewrite failing tests just to make the implementation pass.
- Keep changes tightly scoped to validation work for the requested issue: test files, validation helpers, and `doc/features/<issue_title>/VALIDATION.md`.

## Test-Writing Guidance

The goal is regression protection, not contract documentation. A test is worth writing only if it would catch a real future breakage that existing tests would miss.

Specifically, do not write a test for a clause when:
- Existing tests already exercise the same behavior path, even if they don't reference the clause by name.
- The test would only verify that Python, Pydantic, or another library behaves as advertised (e.g., `extra="forbid"` raises an error, imports succeed, `assert x is not None`).
- The test would only parse a config file to confirm a string is present — if the constraint matters at runtime, a runtime test is more honest.
- The behavior is already implicitly exercised by every other test in the suite loading the module.

Do write a test when:
- A specific behavioral contract (guardrail fires, event emitted, ref excluded from output, flag gates a path) has no existing coverage and could silently break.
- The clause implies a negative: something that must *not* happen, *not* be reachable, or *not* appear in output.
- The clause protects a seam between two components that are otherwise only tested in isolation.

Additional guidance:
- Prefer behavior-first tests over implementation-detail tests.
- Reuse existing test helpers and patterns where they fit the contract honestly.
- If the implementation has drifted, write tests that expose the drift rather than hiding it.
- When a clause needs manual validation only, explain why automation is insufficient.

## Validation Report

Write `doc/features/<issue_title>/VALIDATION.md` with this structure:

```text
# Validation Summary

## Contract Status
- clause id: passed | failed | unverified

## Clause Evidence
- clause id
- stated need or acceptance check
- tests or validation surfaces used
- result
- brief evidence
- remaining gap, if any

## What Was Tested
- test file or validation surface

## Checks Executed
- exact commands run

## Findings
- requirement drift
- failed clauses
- clauses still unverified

## Residual Risk
- remaining gaps and why they remain
```

## Output

When finished, report:

- the tests added or changed
- the checks executed and outcomes
- the contract clauses that passed
- the contract clauses that failed
- any clauses still unverified and why
- the local validation artifact path:

```text
doc/features/<issue_title>/VALIDATION.md
```
