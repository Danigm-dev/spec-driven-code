# Canonical Agent Schema Notes

The canonical agent schema exists to preserve functional behavior while allowing generation of CLI-specific agent files.

## Design Rule

The prompt body is the primary source of behavior.

Do not rewrite or summarize the prompt when migrating a real agent. Preserve it as literally as possible.

## Canonical Fields

- `kind`
- `name`
- `description`
- `role`
- `model_policy`
- `portability`
- `degradation_notes`
- `capabilities`
- `restrictions`
- `permissions`
- `defaults`
- `inputs`
- `outputs`
- `prompt`
- `compatibility`

## Capability Mapping

Use canonical capabilities to describe what the agent effectively needs.

Examples:

- `filesystem_read`
- `filesystem_write`
- `code_search`
- `shell`
- `web_fetch`
- `web_search`

## Runtime Translation

Map the canonical agent to each CLI without changing behavior:

- Claude -> frontmatter fields such as `tools`, `disallowedTools`, `model`, `color`
- Codex -> TOML fields such as `sandbox_mode`, `mcp_servers`, and developer instructions
- OpenCode -> frontmatter with `mode`, `permission`, and prompt
- Kilo -> frontmatter with `mode`, `permission`, and prompt

Portable model rule:

- the canonical file should not declare a Claude model alias as a global default
- use `model_policy.default: inherit` for portable behavior
- declare `compatibility.claude.fields.model` when Claude should pin a specific model
- declare runtime-specific models for other CLIs only when the value is valid for that runtime

Portability rule:

- use `portability.level: portable` when the agent keeps equivalent practical power across runtimes
- use `portability.level: partial` when a runtime loses non-critical capabilities but the agent remains usable
- describe every meaningful runtime gap under `degradation_notes`

## Migration Rule

When migrating a real analyzer from `.claude/agents/`:

1. Keep the original description.
2. Keep the original output file path.
3. Keep the original prompt body.
4. Infer canonical capabilities from the original tool list.
5. Store runtime-specific details under `compatibility`.
6. Replace any global Claude model alias with `model_policy.default: inherit`.
7. Mark `portability.level` and document runtime degradations when needed.
