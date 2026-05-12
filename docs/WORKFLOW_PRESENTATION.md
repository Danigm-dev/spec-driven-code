# CLI-Agnostic AI Workflow — Presentación E2E

## Qué es esto

Un sistema de workflow de implementación asistida por IA que funciona de forma portátil en múltiples herramientas CLI: **Claude Code, Codex, OpenCode y Kilo**. El objetivo es tener una sola fuente de verdad para instrucciones, workflows y agentes especializados, que se materializa en el formato nativo de cada CLI cuando hace falta.

---

## Arquitectura del Sistema

```
AGENTS.md                    ← instrucciones persistentes del repo (portable)
.agents/
  skills/                    ← workflows reutilizables (fuente de verdad)
  agents/                    ← agentes especializados en YAML canónico
  templates/                 ← plantillas para crear skills y agentes
scripts/
  validate-cli-agnostic.sh   ← valida el contrato canónico
  sync-skills.sh             ← copia skills a CLIs que las necesitan
  sync-agents.sh             ← genera agentes nativos por runtime
  scaffold-agent.sh          ← crea YAML canónico desde un spec JSON
  clean-generated.sh         ← borra outputs generados
.claude/                     ← shim de compatibilidad para Claude Code
```

### Fuente de verdad única, adapters por runtime

| Capa | Fuente de verdad | Claude | Codex | OpenCode | Kilo |
|------|-----------------|--------|-------|----------|------|
| Instrucciones | `AGENTS.md` | `.claude/CLAUDE.md` (shim) | nativo | nativo | nativo |
| Skills | `.agents/skills/` | `.claude/skills/` (copia) | nativo | nativo | `.kilocode/skills/` (copia) |
| Agentes | `.agents/agents/*.yaml` | `.claude/agents/*.md` | `.codex/agents/*.toml` | `.opencode/agents/*.md` | `.kilo/agents/*.md` |

---

## Flujo E2E de Implementación

```
┌─────────────────────────────────────────────────────────────┐
│  0. Setup inicial del repo                                   │
│     Clonar / instalar / configurar AGENTS.md                │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│  1. Analizar el repo y detectar agentes necesarios          │
│     skill: create-agent                                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│  2. Crear work item (issue local)                           │
│     skill: create-new-local-issue                           │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│  3. Planificar → invocar analyzers en paralelo              │
│     skill: start-planning-local-issue                       │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│  4. Implementar contra el Validation Contract               │
│     skill: start-working-on-local-issue                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│  5. Validar con tests independientes                        │
│     skill: validate-local-issue-with-tests                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│  6. Ponerse al día / revisar cambios                        │
│     skill: chatchup                                         │
└─────────────────────────────────────────────────────────────┘
```

---

## Fase 0 — Setup inicial en un nuevo repo

Al incorporar el workflow a un repositorio nuevo:

1. Copiar el `AGENTS.md` al root del repo. Este archivo contiene las reglas de trabajo del agente: estilo de código, git, testing, agentes disponibles, docs del proyecto.
2. Ejecutar la validación del contrato canónico:

```bash
bash ./scripts/validate-cli-agnostic.sh
```

3. Si hace falta, materializar los adapters runtime:

```bash
bash ./scripts/sync-skills.sh --materialize all
bash ./scripts/sync-agents.sh --materialize all
```

### Qué contiene AGENTS.md

El `AGENTS.md` es la capa de instrucciones persistentes del repo. Define:

- **Reglas de código**: simplicidad, mínimo cambio, preservar comentarios, sin mocks, naming evergreen.
- **Reglas de git**: commits frecuentes, crear ramas WIP, nunca trabajar en main.
- **Reglas de testing**: unit + integration + e2e obligatorios, output pristine, sin ignorar logs.
- **Catálogo de agentes disponibles**: qué analyzers existen, qué analizan, dónde escriben su output.
- **Documentación del proyecto**: qué leer en `/doc/general/`.
- **Compliance check**: antes de entregar, verificar que se siguen todas las reglas. El handoff debe reportar: ficheros cambiados, impacto, checks ejecutados y riesgos residuales.

---

## Fase 1 — Detectar y crear agentes necesarios

Antes de empezar a trabajar en un repo nuevo, se analiza qué áreas cubre el proyecto (API, dominio, auth, async, tests, etc.) y se crean los agentes especializados necesarios usando la skill `create-agent`.

### Skill: `create-agent`

**Objetivo**: crear un agente canónico en `.agents/agents/` y generar sus adapters para todos los runtimes.

**Workflow**:
1. Analizar el scope del agente: ¿analyzer, implementer, reviewer?
2. Rellenar el checklist mínimo: nombre, descripción, rol, output path, prompt, portabilidad, capabilities, restricciones.
3. Si falta información crítica, usar el protocolo `structured-user-questions`.
4. Crear `.agents/agents/<agent-name>.yaml` desde el template.
5. Validar el contrato (`validate-cli-agnostic.sh`).
6. Generar todos los adapters runtime (`sync-agents.sh --materialize all`).

**Output garantizado**:
- `.agents/agents/<agent-name>.yaml` ← fuente de verdad
- `.claude/agents/<agent-name>.md`
- `.codex/agents/<agent-name>.toml`
- `.opencode/agents/<agent-name>.md`
- `.kilo/agents/<agent-name>.md`

### Schema canónico del agente (YAML)

```yaml
kind: agent
name: my-analyzer
description: Descripción exacta del analyzer.
role: analyzer
model_policy:
  default: inherit          # nunca Claude-specific en raíz
portability:
  level: portable           # o 'partial' si hay degradaciones conocidas
degradation_notes: {}

capabilities:
  filesystem_read: true
  filesystem_write: true
  code_search: true
  shell: true
  modify_application_code: false  # los analyzers solo leen y documentan

outputs:
  format: markdown
  path: /doc/features/<issue_name>/<topic>.md

prompt: |
  Prompt completo del agente, sin resumir.

compatibility:
  claude:
    fields:
      model: haiku           # pin de modelo solo bajo claude
  codex:
    fields:
      sandbox_mode: workspace-write
  opencode:
    fields:
      permission:
        edit: allow
        bash: allow
        task: deny
  kilo:
    fields:
      permission:
        edit: allow
        bash: allow
        task: deny
```

### Agentes disponibles en este repo

Estos son los analyzers canónicos ya disponibles. Se invocan de forma autónoma durante la planificación:

| Agente | Qué analiza |
|--------|------------|
| `api-contract-analyzer` | Rutas, controllers, requests, resources, status codes |
| `domain-persistence-analyzer` | Modelos, migrations, scopes, observers, reglas DB |
| `auth-multitenancy-analyzer` | Tenant isolation, Auth0, policies, permissions |
| `async-integration-analyzer` | Jobs, callbacks, queues, storage, file transfers |
| `runtime-config-analyzer` | Providers, env vars, Docker, Sail, config local |
| `testing-coverage-analyzer` | Cobertura existente de tests, gaps por capa |
| `hexagonal-backend-analyzer` | Arquitectura hexagonal, puertos y adaptadores |
| `react-frontend-analyzer` | Componentes, hooks, estado, routing frontend |
| `security-analyzer` | Vulnerabilidades, auth bypasses, patrones inseguros |
| `data-flow-analyzer` | Flujo de datos entre capas |
| `database-mongodb-analyzer` | Schemas, indexes, queries Mongo |
| `llm-integration-analyzer` | Integraciones con LLMs, prompts, flujos de IA |
| `shadcn-ui-analyzer` | Componentes shadcn/ui (portabilidad parcial) |

**Reglas de los analyzers**:
- Solo analizan y documentan. **Nunca modifican código**.
- Escriben sus findings en `doc/features/<issue_title>/<topic>.md`.
- Se invocan en paralelo para maximizar velocidad.
- Cada invocación debe definir: scope de archivos, output artifact, áreas prohibidas, comandos de verificación.

---

## Fase 2 — Crear work item

### Skill: `create-new-local-issue`

**Objetivo**: crear un issue local con estructura estandarizada, sin llamar a ninguna API remota.

**Workflow**:
1. Analizar la idea, revisar código relevante.
2. Si falta información, preguntar usando el protocolo `structured-user-questions`.
3. Redactar el issue con esta estructura:
   - **Problem Statement**: qué problema resuelve, limitaciones actuales.
   - **User Value**: beneficios concretos para el usuario.
   - **Definition of Done**: implementación + tests + docs + CI.
   - **Manual Testing Checklist**: pasos concretos de testing.
4. Pedir aprobación antes de crear el artifact.
5. Crear `doc/issues/<issue_title>/ISSUE.md`.

**Convención de nombres**:
- `feature: Add dark mode support for dashboard widgets`
- `bug: Fix login form not validating empty email fields`
- `chore: Update dependencies and remove deprecated APIs`

**Política local**: sin `gh`, sin `git push`, sin APIs remotas. Todo queda en el repo local.

---

## Fase 3 — Planificación con analyzers

### Skill: `start-planning-local-issue`

**Objetivo**: leer el issue, invocar los analyzers relevantes en paralelo, y escribir un plan de implementación con Validation Contract.

**Workflow**:
1. Resolver el issue desde `doc/issues/<issue_title>/ISSUE.md`.
2. Crear la carpeta `doc/features/<issue_title>/`.
3. Leer el catálogo de analyzers disponibles.
4. Seleccionar los analyzers relevantes para el issue.
5. **Invocarlos en paralelo**, pasando a cada uno: feature name, output path, tarea concreta.
6. Esperar a que todos terminen.
7. Leer todos los findings generados.
8. Escribir `doc/features/<issue_title>/PLAN.md`.

**El PLAN.md debe incluir**:
- Pasos de implementación con archivos concretos a modificar.
- Restricciones y riesgos.
- Expectativas de testing.
- **Validation Contract** (sección dedicada).

### Validation Contract

Es la pieza más importante del plan. Define qué debe probarse antes de considerar el issue completo.

Por cada requisito o slice de comportamiento:

| Campo | Descripción |
|-------|------------|
| `id` | Identificador del requisito |
| `scenario` | Condición que lo dispara |
| `expected behavior` | Qué debe observarse externamente |
| `acceptance check` | Cómo se verifica |
| `validation layer` | `unit | integration | e2e | manual` |
| `why` | Por qué ese layer y no otro |
| `gaps` | Riesgos o partes no verificables aún |

**Reglas del Validation Contract**:
- Foco en comportamiento observable (API, estado persistido, eventos, CLI output).
- Define qué es éxito antes de que empiece la implementación.
- No impone nombres de tests ni paths concretos.
- Si un requisito no puede expresarse como acceptance check, hay que aclarar antes de finalizar el plan.

---

## Fase 4 — Implementación

### Skill: `start-working-on-local-issue`

**Objetivo**: ejecutar el plan paso a paso, contra el Validation Contract, con tests corriendo durante el desarrollo.

**Workflow**:
1. Resolver el issue y leer `PLAN.md`.
2. Verificar que el `PLAN.md` tiene un Validation Contract. Si no, parar y pedir que se arregle el plan.
3. Implementar step by step.
4. Correr builds y tests targetizados en cada cambio.
5. Crear `doc/features/<issue_title>/RESULT.md` con el resumen de implementación.

**RESULT.md incluye**:
- Requisitos implementados.
- Requisitos pendientes.
- Cobertura del Validation Contract.
- Tests implementados y su estado de ejecución.
- Prueba de que el build pasa.
- Estado de validación independiente.

**Importante**: los tests durante el desarrollo son feedback de construcción, no certificación final. `All Completed` solo se puede reportar cuando el Validation Contract ha sido verificado de forma independiente por la skill `validate-local-issue-with-tests`.

---

## Fase 5 — Validación independiente con tests

### Skill: `validate-local-issue-with-tests`

**Objetivo**: validar la implementación de forma independiente — el validador actúa como si fuera una persona distinta al implementador.

**Orden de autoridad**:
1. `ISSUE.md` ← la necesidad original
2. `PLAN.md` ← el plan acordado
3. `Validation Contract` ← qué debe probarse
4. La implementación ← evidencia, no spec

**Workflow**:
1. Leer ISSUE, PLAN y Validation Contract.
2. Revisar el test suite existente.
3. Por cada cláusula del Contract: ¿qué comportamiento real podría romperse sin que ningún test lo atrape?
4. Solo escribir tests para las cláusulas que pasen ese filtro.
5. Correr tests targetizados, luego suite más amplia si hace falta.
6. Crear `doc/features/<issue_title>/VALIDATION.md`.

**Criterios para escribir un test**:

Escribir cuando:
- Un contrato específico (guardrail, evento, flag, exclusión de ref) no tiene cobertura y podría romperse silenciosamente.
- La cláusula implica un negativo: algo que no debe ocurrir.
- Protege una seam entre componentes.

No escribir cuando:
- Tests existentes ya ejercen el mismo path de comportamiento.
- El test solo verifica que un framework o librería funciona como está documentado.
- El test solo parsea un config file para confirmar que un string está presente.

**Regla cardinal**: nunca modificar código de aplicación. Solo test files y el VALIDATION.md.

---

## Herramienta auxiliar: chatchup

### Skill: `chatchup`

Lee todos los archivos cambiados en la rama actual vs `main`. Útil para:
- Ponerse al día cuando se retoma trabajo.
- Revisar qué cambió antes de continuar o hacer review.

---

## Sistema de Skills

### Qué es una skill

Una skill es un workflow reutilizable invocable. Vive en `.agents/skills/<skill-name>/SKILL.md`. Tiene:

- **Frontmatter YAML**: `name` y `description` (la descripción es el mecanismo de triggering).
- **Cuerpo Markdown**: instrucciones del workflow.
- **Recursos opcionales**: `scripts/`, `references/`, `assets/`.

### Cómo crear o modificar una skill

```bash
mkdir -p .agents/skills/<skill-name>
cp .agents/templates/skill-template.md .agents/skills/<skill-name>/SKILL.md
# editar SKILL.md
bash ./scripts/validate-cli-agnostic.sh
bash ./scripts/sync-skills.sh --materialize all
```

O usar la skill `skill-creator` para el flujo guiado con evaluación iterativa.

### Skill: `skill-creator`

Para crear skills con rigor:
1. Capturar el intent del workflow.
2. Redactar el SKILL.md.
3. Crear test prompts realistas.
4. Ejecutar comparación baseline vs with-skill.
5. Revisar outputs cualitativos y métricas cuantitativas.
6. Iterar hasta estar satisfecho.
7. Optimizar el campo `description` para mejor triggering.

### Skills disponibles

| Skill | Cuándo usar |
|-------|------------|
| `create-new-local-issue` | Definir un feature, bug o chore |
| `start-planning-local-issue` | Planificar un issue con analyzers |
| `start-working-on-local-issue` | Implementar un plan |
| `validate-local-issue-with-tests` | Validar la implementación con tests |
| `chatchup` | Ponerse al día con cambios de la rama |
| `create-agent` | Crear un nuevo agente especializado |
| `skill-creator` | Crear o mejorar una skill con evals |
| `structured-user-questions` | Protocolo para preguntas bloqueantes |
| `mcp-builder` | Guía para construir MCP servers |

---

## Protocolo de preguntas: `structured-user-questions`

Cuando el workflow necesita información crítica antes de continuar, en lugar de hacer suposiciones, se usa este protocolo:

1. Identificar qué información falta y por qué es bloqueante.
2. Formular preguntas concretas con opciones múltiples cuando aplique.
3. Esperar respuesta del usuario.
4. Continuar solo cuando las respuestas estén claras.

Este protocolo reemplaza de forma portable el comportamiento de herramientas vendor-specific de interacción con el usuario (como `AskUserQuestion` de Claude).

---

## Documentación del proyecto: `/doc/general/`

Todo proyecto debe tener estos archivos de referencia:

| Archivo | Contenido |
|---------|-----------|
| `API.md` | Endpoints de la API |
| `ARCHITECTURE.md` | Arquitectura y decisiones de diseño |
| `DEPLOYMENT.md` | Guía de despliegue |
| `DEVELOPMENT.md` | Workflow de desarrollo y comandos |

Si no existen, el agente pedirá crearlos uno a uno antes de continuar.

---

## Reglas de git en el workflow

- Todo cambio no trivial debe estar en git.
- Si hay cambios sin commitear al empezar, parar y preguntar.
- Crear rama WIP si no hay una clara para la tarea actual.
- Commit frecuente durante el desarrollo.
- Nunca `git push --force`, nunca skip de hooks.

---

## Reglas de testing

- Unit + integration + e2e obligatorios. Sin excepciones salvo autorización explícita del usuario.
- Output de tests debe ser pristine (sin errores inesperados).
- Si los logs esperan errores, deben capturarse y testearse.
- Para edits localizados: checks targetizados primero, suite más amplia después.
- Al reportar completion: qué se verificó y qué no se verificó.

---

## Validation scripts

```bash
# Validar el contrato canónico del repo
bash ./scripts/validate-cli-agnostic.sh

# Materializar skills para CLIs que las necesitan
bash ./scripts/sync-skills.sh --materialize all

# Materializar agentes para todos los runtimes
bash ./scripts/sync-agents.sh --materialize all

# Crear agente canónico desde spec JSON
bash ./scripts/scaffold-agent.sh /path/to/spec.json

# Borrar outputs generados (sin tocar .claude/)
bash ./scripts/clean-generated.sh
```

---

## Compliance check antes de entregar

Antes de considerar cualquier trabajo completo, verificar:

- [ ] Se siguieron todas las reglas de `AGENTS.md`.
- [ ] El código es simple, limpio y mínimo.
- [ ] Los comentarios están preservados.
- [ ] No hay secrets en el repositorio.
- [ ] Los tests pasan y el output es pristine.
- [ ] Git está en orden (commits, rama, etc.).

El handoff final debe reportar:
1. **Ficheros cambiados** y su impacto.
2. **Checks ejecutados** y sus resultados.
3. **Riesgos residuales** y follow-ups pendientes.
4. **Áreas no verificadas** (si las hay, explicar por qué).

---

## Principios de diseño

1. **Fuente de verdad única**: `AGENTS.md` + `.agents/skills/` + `.agents/agents/`.
2. **Separación de responsabilidades**: instrucciones / workflow / agente / adapter.
3. **Portabilidad primero**: la lógica de negocio no vive en carpetas específicas de una CLI.
4. **Compatibilidad por generación**: cada agente canónico genera sus adapters; no se editan los adapters directamente.
5. **Capacidades canónicas, no tools literales**: cada adapter mapea capacidades según la convención real de su CLI.
