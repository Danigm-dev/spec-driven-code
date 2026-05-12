---
name: start-working-on-local-issue
description: Execute the implementation plan for a local issue in this repository, run tests continuously, and report completion status with local artifacts only. Never call remote GitHub APIs.
---

# Local Issue Workflow for `$ARGUMENT$`

## Input

Local issue reference: `$ARGUMENT$` (issue title, issue folder name, or path under `doc/issues/`).

## Local-Only Policy (Mandatory)

- All implementation workflow must stay local to this repository.
- Never run `gh` commands.
- Never run `git fetch`, `git pull`, `git push`.
- Never create remote PRs or remote comments.

## Setup Phase

1. Resolve issue title from local issue artifact under `doc/issues/<issue_title>/ISSUE.md`.
2. Read `doc/features/<issue_title>/PLAN.md`.
3. Read the `Validation Contract` section inside `PLAN.md`.

If `PLAN.md` does not contain a usable `Validation Contract`, stop and ask for planning to be fixed before implementation continues.

Here are some examples of issue titles and how their respective folders are named:

1. "feature: Add dark mode support for dashboard widgets" -> "Add dark mode support for dashboard widgets"
2. "bug: Fix login form not validating empty email fields" -> "Fix login form not validating empty email fields"
3. "chore: Update dependencies and remove deprecated APIs" -> "Update dependencies and remove deprecated APIs"

## Implementation Phase

1. Execute the plan step by step and implement against the `Validation Contract`, not just against the preferred technical shape.
2. Build and run tests during development to get fast feedback. These tests help the implementation converge, but they do not replace the later independent validation step.
3. Ensure consistency with existing code in the branch.
4. Run local builds and targeted test suites before git commit.
5. Create a local completion summary artifact at `doc/features/<issue_title>/RESULT.md`.
6. Report status of completeness:

```text
<results>

  # Summary of the requirements implemented:
        - req 1
        - req 2
        - ...

  # Requirements pending
        - req 1
        - req 2
        - ...
  # Validation Contract coverage claimed by implementation
        - clause id -> implemented and locally exercised
        - clause id -> pending
  # Test implemented and their run status
     ok    github.com/drinksilver/scoop/internal/testing/blalb_test.go       31.604sm

  # Proof that all build passes
     ok    github.com/drinksilver/scoop/internal/testing/e2e       31.604sm
     ok    github.com/drinksilver/scoop/internal       90.604sm

  # Independent validation status: [Not Run/Passed/Failed]
  # Validation artifact: doc/features/<issue_title>/VALIDATION.md
  # Overall status: [Needs More Work/Ready For Independent Validation/All Completed]
  # Local result artifact: doc/features/<issue_title>/RESULT.md
</result>
```

## Important Notes

- Development-time tests are encouraged and expected, but they are construction feedback, not final certification.
- `All Completed` is allowed only after the implementation is done, local checks are green, and `validate-local-issue-with-tests` has run successfully against the final `Validation Contract`.
- If implementation appears correct but a contract clause is still unmet or unverified, do not report `All Completed`.
- Keep detailed records of all actions in local markdown artifacts under `doc/features/<issue_title>/`
- Wait for explicit confirmation before proceeding with major changes
