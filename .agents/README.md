# CLI-Agnostic Workflow

This directory is the source of truth for the repo workflow.

- Edit canonical workflow assets under `.agents/`.
- Treat CLI-specific folders as generated or compatibility outputs.
- Do not use `.claude/`, `.codex/`, `.opencode/`, `.kilo/`, or `.kilocode/` as the primary editing surface.

## Layout

- `.agents/skills/`
  Stores reusable workflow skills. Each skill must live in its own directory and must contain `SKILL.md`.
- `.agents/agents/`
  Stores canonical agent definitions in YAML.
- `.agents/templates/`
  Stores reusable templates for skills and agents.

## Source Of Truth

- Persistent repo instructions: `AGENTS.md`
- Reusable workflows: `.agents/skills/**/SKILL.md`
- Canonical agents: `.agents/agents/*.yaml`
- Generated runtime adapters: `.claude/`, `.codex/`, `.opencode/`, `.kilo/`, `.kilocode/`

## Typical Flow

1. Edit canonical files under `.agents/`.
2. Run validation:

```bash
bash ./scripts/validate-cli-agnostic.sh
```

3. Materialize runtime-specific files when needed:

```bash
bash ./scripts/sync-skills.sh --materialize all
bash ./scripts/sync-agents.sh --materialize all
```

4. Commit canonical changes and any tracked compatibility files that the repo intentionally keeps.

## Creating A Skill

Canonical location:

```text
.agents/skills/<skill-name>/
```

Minimum artifact:

```text
.agents/skills/<skill-name>/SKILL.md
```

Recommended starting point:

```bash
mkdir -p .agents/skills/<skill-name>
cp .agents/templates/skill-template.md .agents/skills/<skill-name>/SKILL.md
```

Then:

1. Fill the frontmatter and workflow sections in `SKILL.md`.
2. Add `scripts/`, `references/`, or `assets/` inside the skill directory only if the skill needs them.
3. Validate the repo contract:

```bash
bash ./scripts/validate-cli-agnostic.sh
```

4. Materialize runtime copies for CLIs that need native directories:

```bash
bash ./scripts/sync-skills.sh --materialize all
```

Notes:

- Codex and OpenCode use `.agents/skills/` natively, so `sync-skills.sh` is effectively a no-op for them.
- Claude materializes to `.claude/skills/`.
- Kilo materializes to `.kilocode/skills/`.
- `structured-user-questions` is treated as required by the validator, so do not remove it without changing the contract.

If you want help drafting or iterating a skill, use the `skill-creator` skill. Its canonical home is `.agents/skills/skill-creator/`.

## Creating An Agent

Canonical location:

```text
.agents/agents/<agent-name>.yaml
```

Recommended starting point:

```bash
cp .agents/agents/agent-template.yaml .agents/agents/<agent-name>.yaml
```

The canonical YAML is the source of truth. Runtime-specific agent files are generated from it.

Important contract points enforced by validation:

- `model_policy.default` must be `inherit`
- `portability.level` must be `portable` or `partial`
- `degradation_notes` must exist
- every runtime must have a `compatibility` block
- Claude model pinning belongs under `compatibility.claude.fields.model`

You can also scaffold from a JSON spec:

```bash
bash ./scripts/scaffold-agent.sh /path/to/spec.json
```

After creating or editing an agent:

```bash
bash ./scripts/validate-cli-agnostic.sh
bash ./scripts/sync-agents.sh --materialize all
```

Generated outputs:

- Claude: `.claude/agents/*.md`
- Codex: `.codex/agents/*.toml`
- OpenCode: `.opencode/agents/*.md`
- Kilo: `.kilo/agents/*.md`

If you want the guided workflow instead of manual editing, use the `create-agent` skill.

## Materializing Runtime Folders

### Skills

```bash
bash ./scripts/sync-skills.sh --materialize claude
bash ./scripts/sync-skills.sh --materialize kilo
bash ./scripts/sync-skills.sh --materialize all
```

Behavior:

- reads from `.agents/skills/`
- copies to `.claude/skills/` for Claude
- copies to `.kilocode/skills/` for Kilo
- does nothing for Codex and OpenCode because they read `.agents/skills/` directly

### Agents

```bash
bash ./scripts/sync-agents.sh --materialize claude
bash ./scripts/sync-agents.sh --materialize codex
bash ./scripts/sync-agents.sh --materialize opencode
bash ./scripts/sync-agents.sh --materialize kilo
bash ./scripts/sync-agents.sh --materialize all
```

Behavior:

- reads from `.agents/agents/`
- generates native runtime files under each CLI-specific directory

## Validation

Run:

```bash
bash ./scripts/validate-cli-agnostic.sh
```

Today it checks:

- every canonical agent file has the required contract keys
- no agent uses a forbidden root-level `model`
- portability and compatibility fields are present
- every skill directory under `.agents/skills/` contains `SKILL.md`
- `.agents/skills/structured-user-questions/SKILL.md` exists

Important:

- validation only checks the canonical layer under `.agents/`
- runtime materialization is separate

## Cleaning Generated Outputs

To remove generated runtime directories that are not source of truth:

```bash
bash ./scripts/clean-generated.sh
```

This removes:

- `.codex/`
- `.opencode/`
- `.kilo/`
- `.kilocode/`

It intentionally keeps `.claude/` untouched because Claude compatibility files are still tracked in the repo.

## Recommended Commands

Create or edit a skill:

```bash
bash ./scripts/validate-cli-agnostic.sh
bash ./scripts/sync-skills.sh --materialize all
```

Create or edit an agent:

```bash
bash ./scripts/validate-cli-agnostic.sh
bash ./scripts/sync-agents.sh --materialize all
```

Refresh everything:

```bash
bash ./scripts/validate-cli-agnostic.sh
bash ./scripts/sync-skills.sh --materialize all
bash ./scripts/sync-agents.sh --materialize all
```

Remove generated local runtime outputs:

```bash
bash ./scripts/clean-generated.sh
```

## Related Files

- `AGENTS.md`
- `.agents/templates/skill-template.md`
- `.agents/agents/agent-template.yaml`
- `.agents/skills/create-agent/SKILL.md`
- `.agents/skills/skill-creator/SKILL.md`
- `scripts/validate-cli-agnostic.sh`
- `scripts/sync-skills.sh`
- `scripts/sync-agents.sh`
- `scripts/scaffold-agent.sh`
- `scripts/clean-generated.sh`
