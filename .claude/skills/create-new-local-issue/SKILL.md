---
name: create-new-local-issue
description: Create a local issue artifact in this repository for a feature, bug, or chore after analyzing the idea, clarifying requirements, drafting the issue, and waiting for approval. Never call remote GitHub APIs.
---

# Create New Local Issue

## Input

Feature/Bug/Chore idea: `$ARGUMENT$` or equivalent user-provided input.

## Local-Only Policy (Mandatory)

- All issue work must stay local to this repository.
- Never run `gh` commands.
- Never run `git fetch`, `git pull`, `git push`.
- Never create or update remote issues/PRs/comments.
- Store issue artifacts under `doc/issues/`.

## Step 1: Analysis

- Analyze the feature/bug/chore idea provided
- Look at relevant code files to understand current implementation
- Identify what needs clarification

## Step 2: Clarification

If critical information is missing, use the `structured-user-questions` skill or follow the same protocol before proceeding.

Ask me concise clarification questions about anything unclear:

- User scenarios
- Edge cases
- Integration requirements
- Performance needs
- Dependencies

Wait for my answers before drafting the final issue.

## Step 3: Draft Issue

Create an issue draft with this structure:

### Problem Statement

What problem does this solve? What are current limitations?

### User Value

What specific benefits will users get? Give concrete examples.

### Definition of Done

- Implementation complete with edge cases handled
- Unit tests added (>80% coverage)
- Integration tests for main flows
- Documentation updated
- Code review approved
- CI/CD passes
- Manual testing complete

### Manual Testing Checklist

- Basic flow: [specific steps]
- Edge case testing: [specific scenarios]
- Error handling: [error scenarios to test]
- Integration: [test with existing features]

## Step 4: Review

Show me the complete issue draft and ask: "Is this ready to create locally? Any changes needed?"

Wait for my approval.

## Step 5: Create Local Issue Artifact

After approval:

1. Create folder: `doc/issues/<issue_title>/`
2. Write issue file: `doc/issues/<issue_title>/ISSUE.md`
3. Include:
   - issue type (`feature|bug|chore`)
   - title
   - problem statement
   - user value
   - definition of done
   - manual testing checklist
   - open questions/assumptions

Here are some examples of issue titles so you can know the expected format:

1. "feature: Add dark mode support for dashboard widgets"
2. "bug: Fix login form not validating empty email fields"
3. "chore: Update dependencies and remove deprecated APIs"

Tell me the local path created when done.

## Remember

- Check actual code before suggesting solutions
- Use specific file names and paths
- Make testing steps concrete and actionable
- Focus on user benefits, not technical details
- Triage and use the correct term in the issue: it's a feature, a bug or a chore?
