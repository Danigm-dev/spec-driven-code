---
name: create-agent
description: Create a new canonical agent under .agents/agents from the template, preserve its full prompt and constraints, and generate CLI-specific runtime files with sync-agents.sh.
---

# Create Agent

## Purpose

Create a new agent in the canonical `.agents/agents/` format and generate the corresponding CLI-specific runtime files without making those runtime files the source of truth.

## Input

Collect or infer:

- agent name
- agent description
- agent role
- exact prompt body
- output path
- capabilities required
- restrictions
- runtime-specific compatibility details if any
- degradation notes if a runtime cannot match Claude behavior exactly

## Required Creation Checklist

Before writing the agent file, make sure you have these minimum decisions:

- agent name
- short description
- role
- output path
- exact prompt body
- portability level: `portable` or `partial`
- whether Claude should pin a specific model
- required capabilities
- restrictions on code modification

If any of these are missing and the gap is material, use the `structured-user-questions` skill or follow the same protocol before continuing.

## Recommended Clarification Questions

If you need clarification, prioritize these decisions:

1. Agent scope
   - analyzer
   - implementer
   - reviewer
   - other
2. Portability target
   - portable across all runtimes
   - partial with known degradations
3. Output behavior
   - documentation only
   - code changes allowed
   - mixed
4. Runtime-specific extras
   - Claude-only pinned model
   - extra MCP requirements
   - no runtime-specific extras

## Workflow

1. Start from `.agents/agents/agent-template.yaml`.
2. If critical information is missing, stop and ask for it using `structured-user-questions` or the same protocol.
3. Create `.agents/agents/<agent-name>.yaml`.
4. Preserve the full functional prompt. Do not summarize or reinterpret it.
5. Define canonical capabilities and restrictions.
6. Add runtime-specific differences only under `compatibility`.
7. Validate that:
   - `model_policy.default` is `inherit`
   - `portability.level` is set
   - `degradation_notes` exists
   - the Claude model pin only lives under `compatibility.claude.fields.model`
8. Run the local contract validation:

```bash
bash ./scripts/validate-cli-agnostic.sh
```

9. Generate runtime-native agent files for the supported CLIs:

```bash
bash ./scripts/sync-agents.sh --materialize all
```

10. Report:
   - canonical agent file created
   - runtime-native agent files created
   - degradations or runtime-specific limitations if any
   - whether any clarification questions were needed

## Rules

- The canonical YAML is the source of truth.
- Do not hand-edit adapter files as the canonical source.
- Preserve full behavioral intent of the prompt.
- Do not widen permissions unless explicitly required.
- Do not rely on a Claude model alias as an implicit default for other runtimes.
- Do not invent hidden defaults if the requested behavior changes portability or permissions.

## Output

Expected artifacts:

- `.agents/agents/<agent-name>.yaml`
- `.claude/agents/<agent-name>.md`
- `.codex/agents/<agent-name>.toml`
- `.opencode/agents/<agent-name>.md`
- `.kilo/agents/<agent-name>.md`
