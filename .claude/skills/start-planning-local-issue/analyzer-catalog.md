# Analyzer Catalog

Use this catalog when deciding which analyzers to invoke during planning for Assembly Service issues.

Canonical source of truth:

- `.agents/agents/api-contract-analyzer.yaml`
- `.agents/agents/domain-persistence-analyzer.yaml`
- `.agents/agents/auth-multitenancy-analyzer.yaml`
- `.agents/agents/async-integration-analyzer.yaml`
- `.agents/agents/runtime-config-analyzer.yaml`
- `.agents/agents/testing-coverage-analyzer.yaml`

## Selection Rules

### `api-contract-analyzer`

Use when the issue affects:

- endpoints or route shape
- request validation
- response/resource shape
- headers, status codes, or error behavior
- filters, includes, sorting, sparse fields, or pagination
- callback payload contracts

Output:

- `doc/features/<issue_title>/api_contract.md`

### `domain-persistence-analyzer`

Use when the issue affects:

- database schema
- models, pivots, or relationships
- observers, traits, or rules
- UUID identity or route-binding invariants
- soft delete or restore behavior
- project-scoped persistence rules

Output:

- `doc/features/<issue_title>/domain_persistence.md`

### `auth-multitenancy-analyzer`

Use when the issue affects:

- auth middleware behavior
- policy checks or permission service integration
- trusted headers such as `X-APP-USER-ID` or `X-VDC-ENTITY-SOURCE`
- `projectId` route handling or route binding
- `ProjectScope` behavior or scope exceptions
- callback endpoints that bypass or alter normal scoping

Output:

- `doc/features/<issue_title>/auth_multitenancy.md`

### `async-integration-analyzer`

Use when the issue affects:

- jobs or queue payloads
- callbacks or status transitions
- conversion or clash detection orchestration
- BPC interactions
- file transfer or shared-storage behavior
- retry, idempotency, cleanup, or orphan-state risk

Output:

- `doc/features/<issue_title>/async_integrations.md`

### `runtime-config-analyzer`

Use when the issue affects:

- providers or service binding selection
- env vars or config keys
- queue, filesystem, storage, or mode-selection config
- Docker Compose, Sail, or local runtime assumptions
- local auth/integration prerequisites or callback URL assumptions
- local operational documentation

Output:

- `doc/features/<issue_title>/runtime_config.md`

### `testing-coverage-analyzer`

Use when the issue affects:

- unit test strategy
- feature or integration coverage
- callback or async workflow coverage
- database constraint coverage
- regression risk or missing tests for critical flows
- broader end-to-end or operational verification

Output:

- `doc/features/<issue_title>/testing_coverage.md`

## Default Invocation Matrix

### Default endpoint feature

Invoke:

- `api-contract-analyzer`
- `domain-persistence-analyzer`
- `testing-coverage-analyzer`

### Common CRUD / API feature

Invoke:

- `api-contract-analyzer`
- `domain-persistence-analyzer`
- `testing-coverage-analyzer`

### Permission, auth, or tenant-scope feature

Invoke:

- `api-contract-analyzer`
- `auth-multitenancy-analyzer`
- `testing-coverage-analyzer`

Add `domain-persistence-analyzer` if the scope or permission change also affects persisted data behavior.

### Assembly / model / revision / file relationship feature

Invoke:

- `api-contract-analyzer`
- `domain-persistence-analyzer`
- `testing-coverage-analyzer`

Add `auth-multitenancy-analyzer` if header or policy behavior changes.

### Conversion, clash, callback, or queue feature

Invoke:

- `api-contract-analyzer`
- `domain-persistence-analyzer`
- `async-integration-analyzer`
- `testing-coverage-analyzer`

Add `auth-multitenancy-analyzer` if callback trust or permission checks change.

### Config, provider, storage, deployment, or environment feature

Invoke:

- `runtime-config-analyzer`
- `testing-coverage-analyzer`

Add:

- `async-integration-analyzer` if queues, storage, or callbacks are involved
- `api-contract-analyzer` if the config change alters external behavior

## Orchestration Rule

Invoke only the analyzers relevant to the issue.

When in doubt:

- prefer calling more analyzers during planning rather than skipping a critical perspective
- still avoid clearly irrelevant analyzers
