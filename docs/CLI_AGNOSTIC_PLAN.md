# Plan único: migración a workflow agnóstico de CLI

## Progress

### Fase 1

Adaptado:

- la estructura base del repo para que exista una capa neutral centrada en `.agents/`
- el concepto de “fuente de verdad” para que no dependa de una CLI concreta
- plantillas neutrales para skills y agentes

Por qué:

- hacía falta una base compartida antes de migrar workflow, skills y analyzers
- sin esa capa neutral la migración habría seguido acoplada a `.claude/`

### Fase 2

Adaptado:

- el contenido operativo de `CLAUDE.md` a `AGENTS.md` sin cambiar comportamiento funcional
- la compatibilidad de Claude mediante shims mínimos

Por qué:

- `AGENTS.md` es la convención portable
- Claude seguía necesitando su punto de entrada nativo
- el objetivo era mover el contenido, no cambiar las reglas del workflow

### Fase 3

Adaptado:

- los commands de Claude a Agent Skills
- la entrada basada en slash-command a una unidad reusable cross-CLI
- la semántica de `$ARGUMENT$` al formato de skill sin perder el flujo original

Por qué:

- las skills son la unidad portable real entre CLIs
- había que conservar el workflow tal cual, pero en un contenedor reutilizable

### Fase 4

Adaptado:

- el concepto de subagente a un schema canónico del repo
- la definición de tools/permisos a capacidades canónicas + compatibilidad por runtime

Por qué:

- no existe un estándar común de subagentes entre Claude, Codex, OpenCode y Kilo
- hacía falta un formato interno que preservara comportamiento sin depender del formato nativo de una sola CLI

### Fase 5

Adaptado:

- la creación de agentes a un workflow reusable dentro del propio sistema
- la generación de ficheros nativos por CLI como parte explícita del flujo de creación

Por qué:

- crear agentes manualmente por cada CLI rompe la idea de fuente de verdad única
- el workflow necesitaba que un agente nuevo saliera ya conectado para todas las CLIs objetivo

### Fase 6

Adaptado:

- todos los analyzers existentes al formato canónico
- sus prompts, descripciones, outputs y restricciones sin resumirlos ni reinterpretarlos
- la materialización real del formato nativo necesario para cada CLI

Por qué:

- los analyzers eran la parte más sensible del workflow
- había que preservar exactamente su potencia y rol dentro de la orquestación
- además hacía falta comprobar que la capa canónica realmente podía producir salidas utilizables para cada runtime

### Fase 7

Adaptado:

- la orquestación de `start-planning-issue` para que use `.agents/agents/` como catálogo real
- la selección de analyzers a un catálogo explícito dentro de la propia skill
- la dependencia conceptual de `.claude/agents/` hacia la capa canónica + sync

Por qué:

- no bastaba con migrar analyzers; la skill principal tenía que dejar de pensar en Claude como fuente de verdad
- había que mantener la autonomía de selección e invocación, pero apoyada en la nueva arquitectura

### Limpieza de arquitectura

Adaptado:

- la presentación del repo para que `.agents/` sea el centro visible del sistema
- la generación por CLI para que no exista una capa persistente de copias dentro de la arquitectura principal

Por qué:

- el objetivo era que el repo no pareciera un conjunto de carpetas vendor-specific
- `.agents/` tenía que ser suficiente como capa común del sistema
- si una CLI necesita su formato nativo, debe generarse solo cuando se vaya a usar

## Decisiones tomadas

- no cambiar comportamiento funcional del workflow; solo adaptar formato, ubicación y convenciones
- usar `AGENTS.md` como equivalente funcional portable de `CLAUDE.md`
- usar `.agents/skills/**/SKILL.md` como fuente de verdad de los workflows
- usar `.agents/agents/*.yaml` como fuente de verdad de los agentes
- preservar `.claude/` mientras siga siendo necesario para no romper el workflow actual
- tratar `.agents/` como centro del sistema
- no tratar ninguna carpeta específica de CLI como fuente de verdad
- si una CLI necesita formato nativo, generarlo bajo demanda desde `.agents/`

## Objetivo

Transformar el repo actual, centrado en `.claude/`, en una arquitectura con una fuente de verdad neutral que funcione con Claude Code, Codex, OpenCode y Kilo, manteniendo la misma potencia práctica del workflow:

- instrucciones persistentes del repo
- workflows tipo command
- agentes especializados
- orquestación autónoma desde el workflow principal

Restricción clave:

Todo agente creado mediante la futura skill de creación de agentes debe generar también sus conectores/adaptadores para las CLIs soportadas.

## Resumen ejecutivo

La base agnóstica recomendada es:

1. `AGENTS.md` como fuente de verdad para instrucciones persistentes del repo.
2. `.agents/skills/**/SKILL.md` como fuente de verdad para workflows reutilizables.
3. `.agents/agents/*.yaml` como formato canónico interno para agentes/subagentes.
4. ficheros nativos por CLI generados on demand desde esa fuente de verdad.

Conclusión práctica:

- `CLAUDE.md` no debe ser la fuente de verdad.
- los `commands/` de Claude no deben ser la fuente de verdad.
- los `agents/` específicos de una CLI no deben ser la fuente de verdad.
- la fuente de verdad debe vivir en una carpeta neutral.

## Qué es estándar portable

### 1. Instrucciones persistentes: `AGENTS.md`

`AGENTS.md` es el estándar portable más sólido hoy para instrucciones de proyecto.

Implicación:

- la parte portable de `.claude/CLAUDE.md` debe migrarse a `AGENTS.md`
- para Claude se mantiene un shim pequeño en `CLAUDE.md`

### 2. Workflows reutilizables: `SKILL.md`

La unidad portable para sustituir tus commands es la skill.

Implicación:

- tus workflows tipo `/start-planning-issue` deben pasar a `SKILL.md`
- el slash command, si existe, debe ser solo un wrapper UX de la CLI

### 3. Subagentes

No existe un estándar abierto común entre Claude, Codex, OpenCode y Kilo para definir subagentes.

Implicación:

- no conviene usar `.claude/agents/` como fuente de verdad
- no conviene usar `.codex/agents/` como fuente de verdad
- hace falta un formato canónico interno del repo

## Convenciones verificadas por CLI

## Claude Code

### Instrucciones

- usa `CLAUDE.md`
- soporta imports `@path`
- soporta ficheros anidados

### Skills

- las skills viven como directorios con `SKILL.md`
- una skill puede exponerse como `/skill-name`
- Claude documenta que custom commands y skills convergen funcionalmente

### Agentes

- ubicación: `.claude/agents/*.md`
- formato: Markdown + YAML frontmatter

Campos relevantes verificados:

- `name`
- `description`
- `tools`
- `disallowedTools`
- `model`
- `permissionMode`
- `skills`
- `mcpServers`

Conclusión:

- Claude sí permite controlar tools/permisos por agente directamente desde el archivo del agente

## Codex

### Instrucciones

- usa `AGENTS.md`
- soporta layering por directorios

### Skills

- ubicación: `.agents/skills/<name>/SKILL.md`
- soporta activación implícita y explícita
- explicit invocation con `$skill`
- soporta recursos como `scripts/`, `references/`, `assets/`

### Agentes

- ubicación: `.codex/agents/*.toml`
- formato: TOML

Campos relevantes verificados:

- `name`
- `description`
- `developer_instructions`
- `model`
- `model_reasoning_effort`
- `sandbox_mode`
- `mcp_servers`
- `skills.config`

Conclusión:

- Codex no debe modelarse como una allowlist textual de tools
- su convención real va más por sandbox, approvals, MCP y skills

## OpenCode

### Instrucciones

- reconoce `AGENTS.md`
- `/init` genera un `AGENTS.md`

### Skills

Ubicaciones verificadas:

- `.opencode/skills/<name>/SKILL.md`
- `.claude/skills/<name>/SKILL.md`
- `.agents/skills/<name>/SKILL.md`

Frontmatter reconocido:

- `name`
- `description`
- `license`
- `compatibility`
- `metadata`

### Agentes

- ubicación: `.opencode/agents/`
- formato: Markdown o `opencode.json`

Campos relevantes verificados:

- `description`
- `mode`
- `model`
- `prompt`
- `temperature`
- `tools`
- `permission`

Conclusión:

- OpenCode sí soporta un mapeo bastante directo de permisos por agente
- `permission` es la capa recomendada
- `tools` existe, pero la propia doc lo marca como deprecated

## Kilo

### Instrucciones

- documenta `AGENTS.md` como convención del proyecto
- soporta `AGENTS.md` en subdirectorios

### Skills

- implementa Agent Skills
- usa `SKILL.md`
- su naming sigue el spec de Agent Skills

### Agentes

Convención documentada:

- `.kilo/agents/*.md`
- Markdown + YAML frontmatter

Campos relevantes verificados:

- `description`
- `mode`
- `model`
- `prompt`
- `temperature`
- `permission`
- `hidden`
- `steps`

Matiz importante:

- Kilo CLI 1.0 documenta que es un fork de OpenCode y soporta las mismas opciones de configuración

Conclusión:

- para el runtime actual, Kilo debe tratarse muy cerca de OpenCode

## Conclusión técnica sobre tools y permisos

Sí se puede respetar qué puede usar cada agente.

Pero no debe hacerse con un único `tools:` universal.

La solución correcta es:

1. definir capacidades canónicas
2. traducirlas por CLI en los adaptadores

## Arquitectura objetivo

```text
AGENTS.md
CLAUDE.md
.agents/
├── skills/
│   ├── create-new-gh-issue/
│   │   └── SKILL.md
│   ├── start-planning-issue/
│   │   └── SKILL.md
│   ├── start-working-on-issue/
│   │   └── SKILL.md
│   ├── chatchup/
│   │   └── SKILL.md
│   └── create-agent/
│       └── SKILL.md
├── agents/
│   ├── agent-template.yaml
│   ├── api-contract-analyzer.yaml
│   ├── data-flow-analyzer.yaml
│   ├── database-mongodb-analyzer.yaml
│   ├── hexagonal-backend-analyzer.yaml
│   ├── llm-integration-analyzer.yaml
│   ├── react-frontend-analyzer.yaml
│   ├── security-analyzer.yaml
│   └── testing-coverage-analyzer.yaml
├── templates/
│   ├── skill-template.md
│   ├── agent-template.yaml
│   ├── claude-agent.md.tmpl
│   ├── codex-agent.toml.tmpl
│   ├── opencode-agent.md.tmpl
│   └── kilo-agent.md.tmpl
└── adapters/
    ├── claude/
    ├── codex/
    ├── opencode/
    └── kilo/
scripts/
├── sync-skills.*
└── sync-agents.*
.claude/
```

Las carpetas top-level específicas de otras CLIs no forman parte de la arquitectura principal del repo.

Cuando hagan falta, deben generarse desde `.agents/` y no tratarse como fuente de verdad.

## Principios de diseño

### 1. Fuente de verdad única

La fuente de verdad debe vivir solo en:

- `AGENTS.md`
- `.agents/skills/**/SKILL.md`
- `.agents/agents/*.yaml`

### 2. Separación de responsabilidades

- `AGENTS.md`: reglas persistentes del repo
- `skill`: workflow reusable invocable
- `agent`: especialista estable llamado por un orquestador
- `adapter`: representación específica de una CLI

### 3. Portabilidad primero

La lógica de negocio no debe vivir en carpetas específicas de una CLI.

### 4. Compatibilidad por generación

Cada agente canónico debe poder producir:

- un adapter para Claude
- un adapter para Codex
- un adapter para OpenCode
- un adapter para Kilo

### 5. Capacidades canónicas, no `tools` universales

El schema canónico no debe asumir un único campo textual `tools`.

Debe modelar capacidades y restricciones de forma neutral.

Regla obligatoria:

- Claude: mapear a `tools`, `disallowedTools`, `permissionMode`
- Codex: mapear principalmente a `sandbox_mode`, approvals, `mcp_servers`, `skills.config`
- OpenCode: mapear principalmente a `permission`
- Kilo: mapear principalmente a `permission` y configuración equivalente

## Mapeo desde el repo actual

### Actual

```text
.claude/
├── CLAUDE.md
├── commands/
└── agents/
```

### Destino

```text
AGENTS.md
.agents/
├── skills/
├── agents/
└── templates/
```

## Qué funcionalidad actual se preserva

### Sí

- instrucciones globales
- workflows complejos
- archivos de apoyo
- analyzers especializados
- orquestación autónoma

### No idéntico al 100%

- misma sintaxis exacta de invocación en todas las CLIs
- mismo formato nativo de subagentes
- misma semántica exacta de tools/permisos entre runtimes

## Plan de ejecución

## Reglas de este archivo

### Regla 1: el paso a paso es inmutable

El checklist detallado de este archivo se considera contrato de ejecución.

No se permite:

- reordenar pasos ya definidos
- reescribir un paso para reflejar lo que ya se hizo
- resumir o fusionar pasos después de haber empezado
- borrar pasos aunque se descubra que sobran

Sí se permite:

- cambiar el estado de un paso
- añadir evidencias
- añadir decisiones tomadas
- añadir bloqueos o degradaciones detectadas
- añadir trabajo nuevo únicamente al final, en una sección de backlog derivado

### Regla 2: después de ejecutar cada paso hay que documentar decisiones

Cada paso ejecutado debe dejar, como mínimo:

- estado actualizado
- evidencia o archivos afectados
- decisiones tomadas
- degradaciones, riesgos o dudas abiertas si las hubo

### Regla 3: la fuente de verdad nunca cambia

La implementación objetivo sigue siendo:

- `AGENTS.md`
- `.agents/skills/**/SKILL.md`
- `.agents/agents/*.yaml`

Los directorios específicos de runtime:

- `.claude/`
- `.codex/`
- `.opencode/`
- `.kilo/`
- `.kilocode/`

no son superficie de edición principal. Si existen, son outputs generados o shims de compatibilidad.

### Regla 4: si aparece trabajo nuevo, no se toca el checklist base

Si durante la ejecución aparece trabajo no previsto:

- no se modifica el paso original
- no se inserta el trabajo en mitad del plan
- se añade al final, en `Backlog derivado`
- se referencia el paso que lo descubrió

### Regla 5: el progreso se documenta en dos niveles

Después de cada ejecución hay que actualizar:

- el estado de la fase afectada
- la evidencia y decisiones de esa fase
- el `Registro de progreso` al final del archivo

El `Registro de progreso` es acumulativo y cronológico.

No se edita para reescribir historia.

Solo se permite:

- añadir entradas nuevas
- corregir erratas obvias sin cambiar el sentido
- marcar una entrada previa como superada por una decisión posterior

## Estado actual resumido

### Hecho

- existe `AGENTS.md` como instrucciones portables
- existen `CLAUDE.md` y `.claude/CLAUDE.md` como shims
- existe `.agents/` como capa neutral
- existen skills canónicas bajo `.agents/skills/`
- existen analyzers canónicos bajo `.agents/agents/`
- existen scripts de materialización
- existe `.gitignore` con parte de los outputs vendor-specific

### Parcial

- las skills ya sustituyen estructuralmente a los commands, pero todavía no son 100% neutrales
- el schema canónico de agentes existe, pero todavía mezcla detalles de Claude con otros runtimes
- los analyzers ya están migrados al formato canónico, pero su equivalencia real multi-CLI no está cerrada
- la orquestación de planning ya usa el catálogo canónico, pero aún no está validada end-to-end

### Pendiente

- corregir materialización de skills para Kilo
- corregir mapping de agentes para Codex, OpenCode y Kilo
- eliminar acoplamientos vendor-specific de algunas skills
- declarar degradaciones controladas por runtime
- validar el sistema de punta a punta

## Matriz operativa objetivo

### Claude

- instrucciones: `CLAUDE.md` shim a `AGENTS.md`
- skills: `.agents/skills/` como fuente; materialización a `.claude/skills/` solo si hace falta por compatibilidad
- subagentes: generated `.claude/agents/*.md`
- nota: Claude es el runtime con mayor control fino sobre tools, permission mode, hooks y skill preload

### Codex

- instrucciones: `AGENTS.md`
- skills: `.agents/skills/` nativo
- subagentes: generated `.codex/agents/*.toml`
- nota: el poder del subagente se expresa principalmente con `sandbox_mode`, `approval_policy`, `mcp_servers` y config relacionada

### OpenCode

- instrucciones: `AGENTS.md`
- skills: `.agents/skills/` nativo
- subagentes: generated `.opencode/agents/*.md`
- nota: el control principal va por `mode` y `permission`

### Kilo

- instrucciones: `AGENTS.md`
- skills: generated `.kilocode/skills/` desde `.agents/skills/`
- subagentes: generated `.kilo/agents/*.md`
- nota: no se asume que Kilo lea `.agents/skills/` directamente; se materializa

## Checklist detallado de ejecución

## Cómo se documenta el progreso

### Actualización mínima obligatoria al completar un paso

Cada vez que se complete un paso del checklist se debe actualizar:

1. `Estado` de la fase.
2. `Evidencia actual`.
3. `Decisiones tomadas`.
4. `Pendiente concreto`, si el paso destapa trabajo restante dentro de la misma fase.
5. `Registro de progreso`, añadiendo una nueva entrada al final.

### Formato obligatorio del registro

Cada entrada del `Registro de progreso` debe usar esta estructura:

- `fecha`: fecha de la actualización
- `paso`: identificador del paso ejecutado, por ejemplo `3.2`
- `estado`: `hecho`, `parcial`, `bloqueado` o `descartado`
- `resumen`: qué se hizo realmente
- `archivos`: archivos inspeccionados o modificados
- `decisiones`: decisiones tomadas al ejecutar el paso
- `impacto`: qué desbloquea, qué cambia o qué sigue pendiente

### Reglas del registro

- una entrada por paso ejecutado, aunque el avance sea parcial
- si un paso se retoma más tarde, se añade otra entrada nueva; no se reemplaza la anterior
- si un paso queda bloqueado, el bloqueo se documenta también como entrada
- si una decisión cambia otra anterior, no se borra la anterior; se añade una nueva entrada indicando que la sustituye
- el registro debe describir lo que se hizo de verdad, no lo que se esperaba hacer

## Fase 0: cerrar alcance y matriz final

### Estado

Hecho

### Objetivo

Dejar fijado qué se garantiza en v1 y qué no se intenta igualar entre CLIs.

### Pasos

0.1. Confirmar los runtimes objetivo de v1.

- Claude Code
- Codex
- OpenCode
- Kilo

0.2. Confirmar la garantía funcional mínima de v1.

- instrucciones globales portables
- workflows reutilizables por skill
- analyzers especializados invocables por el orquestador
- materialización de adapters cuando haga falta
- soporte de MCP y permisos razonables por runtime

0.3. Confirmar explícitamente qué no se garantiza idéntico.

- misma sintaxis exacta de invocación en todas las CLIs
- mismas features Claude-only si no tienen espejo real
- misma semántica exacta de tools/permisos entre runtimes

0.4. Consolidar una matriz operativa final por runtime.

- qué se usa nativo
- qué se genera
- qué se hereda
- qué puede degradar

### Evidencia actual

- el plan ya fija Claude, Codex, OpenCode y Kilo como CLIs objetivo
- la arquitectura objetivo ya declara `.agents/` como centro del sistema

### Decisiones tomadas

- `.agents/` sigue siendo la única fuente de verdad
- no se van a crear commands/workflows extra salvo que hagan falta por UX, no por funcionalidad

## Fase 1: consolidar la capa neutral

### Estado

Hecho

### Objetivo

Tener una base de repo donde la lógica principal ya no dependa de `.claude/`.

### Pasos

1.1. Mantener `AGENTS.md` como archivo principal de instrucciones persistentes.

1.2. Mantener `CLAUDE.md` y `.claude/CLAUDE.md` como shims mínimos.

1.3. Mantener `.agents/skills/` como catálogo único de workflows.

1.4. Mantener `.agents/agents/*.yaml` como catálogo único de subagentes.

1.5. Mantener `.agents/templates/` y `scripts/` como soporte de generación.

### Evidencia actual

- `AGENTS.md` existe
- `CLAUDE.md` existe y apunta a `AGENTS.md`
- `.claude/CLAUDE.md` existe y apunta a `../AGENTS.md`
- `.agents/skills/` existe
- `.agents/agents/` existe
- `scripts/` existe

### Decisiones tomadas

- `.claude/` deja de ser source of truth

## Fase 2: consolidar instrucciones globales

### Estado

Hecho

### Objetivo

Tener las reglas persistentes del repo fuera de Claude-specific config.

### Pasos

2.1. Mantener el contenido operativo portable en `AGENTS.md`.

2.2. Evitar duplicar reglas en archivos vendor-specific.

2.3. Mantener los shims de Claude sin lógica propia.

### Evidencia actual

- `AGENTS.md` contiene las instrucciones del repo
- `CLAUDE.md` y `.claude/CLAUDE.md` son solo referencias

### Decisiones tomadas

- `AGENTS.md` es el equivalente funcional portable de `CLAUDE.md`

## Fase 3: cerrar migración de workflows a skills

### Estado

Hecho

### Objetivo

Hacer que las skills sean la única representación canónica de los workflows.

### Pasos

3.1. Mantener estas skills como catálogo base:

- `create-new-gh-issue`
- `start-planning-issue`
- `start-working-on-issue`
- `chatchup`
- `create-agent`

3.2. Revisar cada skill y eliminar referencias vendor-specific.

3.3. Sustituir lenguaje tipo tool-name por instrucciones neutrales.

3.4. Mantener la semántica de `$ARGUMENT$` o equivalente user input sin depender de slash-commands.

3.5. No crear commands adicionales salvo que se detecte una necesidad de UX explícita.

### Evidencia actual

- las 5 skills ya existen bajo `.agents/skills/`
- la estructura ya no depende de `.claude/commands/` como fuente
- `create-new-gh-issue` ya no nombra herramientas vendor-specific
- `start-planning-issue` ya invoca la materialización con `bash ./scripts/...`
- `create-agent` ya exige generar adapters multi-CLI y reportar degradaciones
- existe la skill reusable `structured-user-questions` para replicar de forma portable la semántica de `AskUserQuestion`

### Decisiones tomadas

- las skills sí cubren funcionalmente este caso
- no se implementarán commands nativos extra en v1
- la invocación tipo command no es necesaria para esta v1
- la semántica de `AskUserQuestion` se replica como skill/protocolo portable y no como nombre de tool vendor-specific

## Fase 4: endurecer el schema canónico de agentes

### Estado

Hecho

### Objetivo

Separar claramente capacidad portable, extras por runtime y degradaciones aceptadas.

### Pasos

4.1. Mantener `.agents/agents/agent-template.yaml` como base del schema.

4.2. Separar modelo Claude-specific de política de modelo portable.

4.3. Evitar que un `model` de Claude se use por fallback en otros runtimes.

4.4. Mantener capacidades canónicas neutrales.

4.5. Añadir forma explícita de documentar degradaciones por runtime.

4.6. Mantener diferencias de runtime solo bajo `compatibility`.

### Evidencia actual

- existe `agent-template.yaml`
- existe `agent-schema-notes.md`
- todos los analyzers ya están migrados al schema actual
- `agent-template.yaml` ya declara `model_policy.default: inherit`
- los 9 analyzers canónicos ya usan `model_policy.default: inherit` en lugar de `model: haiku` en raíz
- `agent-schema-notes.md` ya documenta la regla de modelo portable

### Decisiones tomadas

- el schema sigue siendo YAML canónico
- Claude no puede marcar el comportamiento portable de otros runtimes por arrastre
- el modelo por defecto fuera de Claude será siempre `inherit` salvo override válido por runtime

### Pendiente concreto

- todavía queda pendiente añadir degradaciones explícitas por runtime cuando aplique

## Fase 5: corregir la skill `create-agent`

### Estado

Hecho

### Objetivo

Hacer que `create-agent` cree el agente canónico y garantice conectividad multi-CLI real.

### Pasos

5.1. Mantener `.agents/agents/<agent-name>.yaml` como primer output obligatorio.

5.2. Mantener el prompt base sin reescribirlo ni resumirlo.

5.3. Generar adapters nativos para todos los runtimes soportados.

5.4. Validar nombres, paths, permisos y MCP declarados.

5.5. Reportar archivos creados y cualquier degradación detectada.

### Evidencia actual

- la skill `create-agent` ya existe
- ya apunta al template canónico
- ya conoce `sync-agents.sh`
- ahora fuerza `bash ./scripts/sync-agents.sh --materialize all`
- ahora reporta degradaciones o limitaciones de runtime
- se validó en `/tmp/cli-agnostic-create-agent` creando `portable-doc-analyzer` desde el template
- la validación produjo el YAML canónico y los cuatro adapters runtime-specific esperados
- la skill ya define un checklist mínimo obligatorio y remite a `structured-user-questions` cuando falta información material
- existe `scripts/scaffold-agent.sh` para crear un agente canónico desde un spec JSON
- el scaffold se validó en `/tmp/cli-scaffold-check` creando `workflow-gap-analyzer`

### Decisiones tomadas

- la skill no se considerará completa si solo crea el YAML canónico
- la generación multi-CLI queda como comportamiento por defecto, no opcional
- la validación operativa mínima de `create-agent` se hará con sandbox temporal y no requiere crear un agente de prueba dentro del repo real
- `create-agent` queda reforzada con un backend concreto de scaffolding para que el flujo desde CLI no dependa solo de edición manual implícita

## Fase 6: cerrar la migración real de analyzers

### Estado

Hecho

### Objetivo

Garantizar que los analyzers canónicos mantienen potencia práctica equivalente entre runtimes.

### Pasos

6.1. Revisar uno por uno estos analyzers:

- `api-contract-analyzer`
- `data-flow-analyzer`
- `database-mongodb-analyzer`
- `hexagonal-backend-analyzer`
- `llm-integration-analyzer`
- `react-frontend-analyzer`
- `security-analyzer`
- `shadcn-ui-analyzer`
- `testing-coverage-analyzer`

6.2. Verificar que cada uno conserva:

- descripción
- output path
- prompt base
- restricciones de no modificar app code si aplica
- MCP necesario

6.3. Verificar que cada uno mapea correctamente:

- Claude -> `tools`, `disallowedTools`, `permissionMode`, `skills`, `hooks` si aplica
- Codex -> `sandbox_mode`, `approval_policy`, `mcp_servers`, config relacionada
- OpenCode -> `mode`, `permission`
- Kilo -> `mode`, `permission`

6.4. Marcar analyzers `portable` o `partial` cuando corresponda.

### Evidencia actual

- los 9 analyzers ya existen en YAML canónico
- `start-planning-issue` ya usa el catálogo canónico
- los 9 analyzers ya abandonaron `model: haiku` en raíz y conservan el pin de modelo solo en `compatibility.claude.fields.model`
- la regeneración multi-runtime se revalidó en `/tmp/cli-agnostic-check-2`
- el schema ya soporta `portability.level` y `degradation_notes`
- `shadcn-ui-analyzer` ya quedó marcado como `partial` con degradaciones explícitas por runtime

### Decisiones tomadas

- la parte más sensible del sistema son los analyzers
- se prioriza equivalencia práctica, no identidad literal de features internas
- el único analyzer marcado como `partial` por ahora es `shadcn-ui-analyzer`

### Pendiente concreto

- ningún otro analyzer requiere degradación explícita por ahora

## Fase 7: corregir materialización de agentes

### Estado

Hecho

### Objetivo

Hacer que `sync-agents.sh` produzca adapters válidos y no ambiguos para cada runtime.

### Pasos

7.1. Mantener generación a:

- `.claude/agents/*.md`
- `.codex/agents/*.toml`
- `.opencode/agents/*.md`
- `.kilo/agents/*.md`

7.2. Eliminar fallback de `agent["model"]` para runtimes no-Claude.

7.3. Hacer que Codex solo reciba `model` si ese modelo es válido para Codex.

7.4. Hacer que OpenCode y Kilo solo reciban `model` si el valor es válido para ese runtime.

7.5. Hacer que OpenCode y Kilo reciban `permission` cuando el agente lo necesite.

7.6. Hacer que el script falle si se va a materializar un adapter inválido.

7.7. Añadir validaciones explícitas de campos requeridos por runtime.

### Evidencia actual

- `sync-agents.sh` existe y materializa archivos
- la materialización se validó en `/tmp/cli-agnostic-check`
- los adapters de Codex ya no reciben `model = "haiku"` por fallback
- los adapters de OpenCode y Kilo ya reciben `permission` derivado cuando no está declarado
- el script ya valida overrides de modelo inválidos para runtimes no-Claude

### Decisiones tomadas

- el script será estricto; mejor fallar que generar adapters ambiguos
- se omite `model` fuera de Claude salvo override runtime-specific explícito y válido

## Fase 8: corregir materialización de skills

### Estado

Hecho

### Objetivo

Hacer que cada runtime vea las skills donde realmente las espera, sin duplicar lógica innecesaria.

### Pasos

8.1. Mantener `codex` como no-op.

8.2. Evaluar `opencode` como no-op por soporte nativo de `.agents/skills/`.

8.3. Materializar `kilo` a `.kilocode/skills/`, no a `.kilo/skills/`.

8.4. Mantener `claude` solo si hace falta por compatibilidad.

8.5. Documentar claramente cuándo hace falta ejecutar `sync-skills.sh`.

### Evidencia actual

- `sync-skills.sh` existe
- `codex` ya es no-op
- `opencode` ya es no-op
- `kilo` ya materializa a `.kilocode/skills/`
- la materialización se validó en `/tmp/cli-agnostic-skills`

### Decisiones tomadas

- para v1 no se crearán commands ni workflows extra
- la skill sigue siendo la unidad funcional suficiente
- Kilo usará materialización de skills y no se asumirá soporte nativo de `.agents/skills/`

## Fase 9: endurecer higiene de generated outputs

### Estado

Hecho

### Objetivo

Evitar que los outputs vendor-specific parezcan source of truth o entren al flujo normal de edición.

### Pasos

9.1. Mantener `.gitignore` cubriendo outputs generated.

9.2. Añadir `.kilocode/` a `.gitignore`.

9.3. Decidir si `.claude/agents/` y `.claude/skills/` quedan tracked por compatibilidad o pasan a generated puro.

9.4. Añadir script de limpieza de outputs si hace falta.

### Evidencia actual

- `.gitignore` ya ignora `.codex/`, `.opencode/`, `.kilo/` y `.kilocode/`
- existe `scripts/clean-generated.sh`
- el script de limpieza se validó en `/tmp/cli-clean-check`
- la limpieza elimina `.codex/`, `.opencode/`, `.kilo/` y `.kilocode/` y preserva `.claude/`

### Decisiones tomadas

- las carpetas vendor-specific no son superficie primaria de edición
- `.claude/` sigue trackeado por compatibilidad durante esta migración
- la limpieza automática no toca `.claude/` mientras siga siendo compatibilidad legacy del repo

## Fase 10: validar end-to-end

### Estado

Parcial

### Objetivo

Comprobar que el sistema se puede usar realmente desde cada CLI objetivo sin perder funcionalidad crítica.

### Pasos

10.1. Validar `create-new-gh-issue`.

10.2. Validar `start-planning-issue`.

10.3. Validar selección y ejecución paralela de analyzers.

10.4. Validar consolidación de `PLAN.md`.

10.5. Validar `create-agent` con un agente de prueba.

10.6. Validar materialización de adapters para Claude, Codex, OpenCode y Kilo.

10.7. Validar explícitamente que Kilo ve las skills materializadas.

10.8. Validar explícitamente que ningún adapter no-Claude recibe un `model` inválido heredado de Claude.

### Evidencia actual

- se validó materialización de analyzers para Claude, Codex, OpenCode y Kilo en `/tmp/cli-agnostic-check`
- se validó materialización de skills para Kilo en `/tmp/cli-agnostic-skills`
- se validó que no aparece `model` en adapters no-Claude si no existe override explícito
- se validó `create-agent` con un agente de prueba en `/tmp/cli-agnostic-create-agent`
- se validó `clean-generated.sh` en `/tmp/cli-clean-check`
- `scripts/validate-cli-agnostic.sh` pasa en el repo real
- se ejecutó una validación simulada de planning sobre un issue ficticio en `/tmp/cli-validation-sim`
- la validación simulada confirmó que el flujo de planning es estructuralmente válido pero detectó desalineación entre este repo y el catálogo actual de analyzers

### Decisiones tomadas

- la validación E2E mínima incluye validación estructural local además de sandboxes temporales
- la validación funcional completa de workflows con `gh issue` queda dependiente de contexto GitHub real
- la migración no se considerará terminada sin validación real por runtime
- el gap del catálogo de analyzers para repositorios de workflow queda documentado como backlog, no se da por resuelto artificialmente

### Pendiente concreto

- validar `create-new-gh-issue` y `start-planning-issue` contra un issue GitHub real cuando exista uno o se autorice crear uno temporal
- decidir si este repo necesita analyzers específicos para workflow, adapters y validación CLI

## Backlog derivado

Esta sección se usará solo para trabajo nuevo descubierto durante la ejecución.

Formato obligatorio por entrada:

- `origen`: paso que descubrió el trabajo
- `descripción`: trabajo adicional descubierto
- `impacto`: qué bloquea o qué mejora
- `decisión`: hacer ahora, posponer o descartar
- `estado`: pendiente, en curso o resuelto

- `origen`: 3.2
  `descripción`: capturar la semántica documentada de `AskUserQuestion` como capacidad portable reutilizable
  `impacto`: evita perder comportamiento al eliminar el nombre del tool y permite reutilizar la misma interacción en varias skills
  `decisión`: hacer ahora
  `estado`: resuelto

- `origen`: 10.2
  `descripción`: el catálogo actual de analyzers está orientado a repositorio producto y no representa bien issues de este repo de workflow
  `impacto`: `start-planning-issue` funciona estructuralmente, pero su selección automática de analyzers es solo parcialmente representativa en este repositorio
  `decisión`: posponer la creación de analyzers específicos de workflow y dejar el gap documentado
  `estado`: pendiente

## Registro de progreso

- `fecha`: 2026-03-19
  `paso`: 3.2
  `estado`: hecho
  `resumen`: se revisaron las skills canónicas y se eliminaron referencias vendor-specific detectadas
  `archivos`: `.agents/skills/create-new-gh-issue/SKILL.md`, `.agents/skills/create-agent/SKILL.md`, `.agents/skills/start-planning-issue/SKILL.md`
  `decisiones`: las skills siguen siendo la única unidad funcional; no se crearán commands extra en v1
  `impacto`: la fase 3 queda cerrada a nivel de neutralidad básica de instrucciones

- `fecha`: 2026-03-19
  `paso`: 4.2
  `estado`: parcial
  `resumen`: se introdujo `model_policy.default: inherit` en el template canónico para separar política portable de modelo Claude-specific
  `archivos`: `.agents/agents/agent-template.yaml`
  `decisiones`: el template ya no debe sugerir que un alias de Claude sea portable por defecto
  `impacto`: reduce ambigüedad del schema, pero aún queda migrar el resto de analyzers al nuevo patrón

- `fecha`: 2026-03-19
  `paso`: 5.3
  `estado`: hecho
  `resumen`: la skill `create-agent` pasó a exigir generación multi-CLI por defecto
  `archivos`: `.agents/skills/create-agent/SKILL.md`
  `decisiones`: crear adapters dejó de ser opcional; también se reportarán degradaciones
  `impacto`: alinea la skill con la regla de que todo agente nuevo debe salir conectado

- `fecha`: 2026-03-19
  `paso`: 7.2
  `estado`: hecho
  `resumen`: se eliminó el fallback de modelo raíz para runtimes no-Claude dentro de `sync-agents.sh`
  `archivos`: `scripts/sync-agents.sh`
  `decisiones`: fuera de Claude solo se emite `model` si existe override explícito y válido
  `impacto`: evita arrastrar `haiku` a Codex, OpenCode y Kilo

- `fecha`: 2026-03-19
  `paso`: 7.5
  `estado`: hecho
  `resumen`: se añadió derivación de `permission` para OpenCode y Kilo cuando el YAML no lo declara
  `archivos`: `scripts/sync-agents.sh`
  `decisiones`: la derivación se basa en capacidades canónicas y en `subagent_spawning`
  `impacto`: los analyzers generados salen con permisos operativos mínimos y coherentes

- `fecha`: 2026-03-19
  `paso`: 7.6
  `estado`: hecho
  `resumen`: se añadieron validaciones para bloquear modelos inválidos y modos no compatibles por runtime
  `archivos`: `scripts/sync-agents.sh`
  `decisiones`: es preferible fallar antes que generar adapters ambiguos
  `impacto`: la materialización de agentes queda más segura

- `fecha`: 2026-03-19
  `paso`: 8.2
  `estado`: hecho
  `resumen`: `opencode` pasó a ser no-op en `sync-skills.sh`
  `archivos`: `scripts/sync-skills.sh`
  `decisiones`: se asume soporte nativo de `.agents/skills/` en OpenCode para v1
  `impacto`: se elimina copia innecesaria de skills

- `fecha`: 2026-03-19
  `paso`: 8.3
  `estado`: hecho
  `resumen`: `kilo` pasó a materializar skills en `.kilocode/skills/`
  `archivos`: `scripts/sync-skills.sh`
  `decisiones`: Kilo no se trata como lector nativo de `.agents/skills/`
  `impacto`: las skills ahora aterrizan en el path esperado por Kilo

- `fecha`: 2026-03-19
  `paso`: 9.2
  `estado`: hecho
  `resumen`: se añadió `.kilocode/` al gitignore del repo
  `archivos`: `.gitignore`
  `decisiones`: los outputs de Kilo se tratarán como generated outputs
  `impacto`: reduce riesgo de tratar `.kilocode/` como source of truth

- `fecha`: 2026-03-19
  `paso`: 10.6
  `estado`: hecho
  `resumen`: se validó la materialización multi-runtime de analyzers en un sandbox temporal
  `archivos`: `scripts/sync-agents.sh`, `/tmp/cli-agnostic-check/.claude/agents/*`, `/tmp/cli-agnostic-check/.codex/agents/*`, `/tmp/cli-agnostic-check/.opencode/agents/*`, `/tmp/cli-agnostic-check/.kilo/agents/*`
  `decisiones`: la validación temporal en `/tmp` es suficiente como primera verificación estructural
  `impacto`: confirma que los adapters se generan para los cuatro runtimes objetivo

- `fecha`: 2026-03-19
  `paso`: 10.7
  `estado`: hecho
  `resumen`: se validó que Kilo recibe las skills materializadas en `.kilocode/skills/`
  `archivos`: `scripts/sync-skills.sh`, `/tmp/cli-agnostic-skills/.kilocode/skills/*`
  `decisiones`: se mantiene la estrategia de materialización específica para Kilo
  `impacto`: cierra la duda principal sobre visibilidad de skills en Kilo

- `fecha`: 2026-03-19
  `paso`: 10.8
  `estado`: hecho
  `resumen`: se comprobó que no se genera ningún `model` en adapters no-Claude sin override explícito
  `archivos`: `/tmp/cli-agnostic-check/.codex/agents/*`, `/tmp/cli-agnostic-check/.opencode/agents/*`, `/tmp/cli-agnostic-check/.kilo/agents/*`
  `decisiones`: la omisión del modelo es el comportamiento seguro por defecto fuera de Claude
  `impacto`: evita adapters inválidos o ambiguos por herencia accidental de alias Claude

- `fecha`: 2026-03-19
  `paso`: 4.2
  `estado`: hecho
  `resumen`: se migraron los 9 analyzers canónicos para sustituir `model: haiku` en raíz por `model_policy.default: inherit`
  `archivos`: `.agents/agents/api-contract-analyzer.yaml`, `.agents/agents/data-flow-analyzer.yaml`, `.agents/agents/database-mongodb-analyzer.yaml`, `.agents/agents/hexagonal-backend-analyzer.yaml`, `.agents/agents/llm-integration-analyzer.yaml`, `.agents/agents/react-frontend-analyzer.yaml`, `.agents/agents/security-analyzer.yaml`, `.agents/agents/shadcn-ui-analyzer.yaml`, `.agents/agents/testing-coverage-analyzer.yaml`, `.agents/templates/agent-schema-notes.md`
  `decisiones`: el pin de modelo queda limitado al bloque de compatibilidad de Claude; el comportamiento portable usa herencia
  `impacto`: el schema canónico ya no sugiere un alias de Claude como default global

- `fecha`: 2026-03-19
  `paso`: 6.2
  `estado`: parcial
  `resumen`: se verificó que los analyzers conservan prompt, descripción, output path y pin de modelo de Claude tras la migración al nuevo schema
  `archivos`: `.agents/agents/*.yaml`, `/tmp/cli-agnostic-check-2/.claude/agents/*`, `/tmp/cli-agnostic-check-2/.codex/agents/*`
  `decisiones`: la equivalencia práctica de modelo queda resuelta; las degradaciones explícitas se documentarán aparte si son necesarias
  `impacto`: reduce el riesgo principal de portabilidad en analyzers, pero la fase 6 sigue abierta por análisis fino de degradaciones

- `fecha`: 2026-03-19
  `paso`: 6.4
  `estado`: parcial
  `resumen`: se añadió soporte canónico para `portability.level` y `degradation_notes` y se marcó `shadcn-ui-analyzer` como `partial`
  `archivos`: `.agents/agents/agent-template.yaml`, `.agents/agents/*.yaml`, `.agents/templates/agent-schema-notes.md`
  `decisiones`: solo `shadcn-ui-analyzer` queda degradado explícitamente por ahora; el resto se mantiene como `portable`
  `impacto`: el repo ya puede expresar diferencias reales entre runtimes sin romper la fuente de verdad canónica

- `fecha`: 2026-03-19
  `paso`: 5.5
  `estado`: hecho
  `resumen`: se validó `create-agent` creando un analyzer de prueba desde el template en un sandbox temporal
  `archivos`: `.agents/skills/create-agent/SKILL.md`, `.agents/agents/agent-template.yaml`, `/tmp/cli-agnostic-create-agent/.agents/agents/portable-doc-analyzer.yaml`, `/tmp/cli-agnostic-create-agent/.claude/agents/portable-doc-analyzer.md`, `/tmp/cli-agnostic-create-agent/.codex/agents/portable-doc-analyzer.toml`, `/tmp/cli-agnostic-create-agent/.opencode/agents/portable-doc-analyzer.md`, `/tmp/cli-agnostic-create-agent/.kilo/agents/portable-doc-analyzer.md`
  `decisiones`: la verificación de `create-agent` se hace en sandbox temporal para no contaminar el repo con agentes de prueba
  `impacto`: la fase 5 queda cerrada con evidencia real de generación multi-runtime

- `fecha`: 2026-03-19
  `paso`: 5.4
  `estado`: hecho
  `resumen`: se reforzó `create-agent` con checklist obligatorio, uso explícito de `structured-user-questions`, validación local del contrato y un scaffold script basado en spec JSON
  `archivos`: `.agents/skills/create-agent/SKILL.md`, `scripts/scaffold-agent.sh`, `/tmp/cli-scaffold-check/.agents/agents/workflow-gap-analyzer.yaml`
  `decisiones`: el flujo de creación desde CLI debe tener un backend concreto de scaffolding además de la skill declarativa
  `impacto`: reduce la ambigüedad al crear agentes nuevos y hace más realista la creación guiada desde cualquier CLI

- `fecha`: 2026-03-19
  `paso`: 10.5
  `estado`: hecho
  `resumen`: se comprobó que un agente nuevo creado desde el template produce el YAML canónico y los cuatro adapters esperados
  `archivos`: `/tmp/cli-agnostic-create-agent/.agents/agents/portable-doc-analyzer.yaml`, `/tmp/cli-agnostic-create-agent/.claude/agents/portable-doc-analyzer.md`, `/tmp/cli-agnostic-create-agent/.codex/agents/portable-doc-analyzer.toml`, `/tmp/cli-agnostic-create-agent/.opencode/agents/portable-doc-analyzer.md`, `/tmp/cli-agnostic-create-agent/.kilo/agents/portable-doc-analyzer.md`
  `decisiones`: la validación de la skill `create-agent` cuenta como parte de la validación E2E mínima
  `impacto`: reduce uno de los riesgos principales del plan, que era crear agentes sin conectarlos a todos los runtimes

- `fecha`: 2026-03-19
  `paso`: 6.4
  `estado`: hecho
  `resumen`: se revisó el catálogo completo de analyzers y se confirmó que solo `shadcn-ui-analyzer` necesita degradación explícita
  `archivos`: `.agents/agents/*.yaml`
  `decisiones`: el resto de analyzers se mantiene como `portable`; no se añaden degradaciones vacías adicionales fuera de las ya declaradas
  `impacto`: la fase 6 queda cerrada con un catálogo de analyzers ya clasificado por portabilidad

- `fecha`: 2026-03-19
  `paso`: 9.4
  `estado`: hecho
  `resumen`: se añadió y validó un script de limpieza de outputs generados que preserva la compatibilidad legacy de `.claude/`
  `archivos`: `scripts/clean-generated.sh`, `/tmp/cli-clean-check`
  `decisiones`: `.claude/` no se considera generated puro todavía; la limpieza automática solo borra `.codex/`, `.opencode/`, `.kilo/` y `.kilocode/`
  `impacto`: deja resuelta la higiene básica de outputs sin romper compatibilidad con Claude

- `fecha`: 2026-03-19
  `paso`: 10.6
  `estado`: hecho
  `resumen`: se añadió una validación local del contrato CLI-agnóstico y se ejecutó con éxito en el repo real
  `archivos`: `scripts/validate-cli-agnostic.sh`
  `decisiones`: las regresiones de schema y skills deben detectarse localmente sin depender solo de validaciones manuales
  `impacto`: añade una red de seguridad para mantener la portabilidad del repo en futuras iteraciones

- `fecha`: 2026-03-19
  `paso`: 10.2
  `estado`: parcial
  `resumen`: se ejecutó una validación simulada de `start-planning-issue` con un issue ficticio y se generó un `PLAN.md` de prueba
  `archivos`: `/tmp/cli-validation-sim/simulated_issue.md`, `/tmp/cli-validation-sim/doc/features/Make clarification workflow portable across CLIs/PLAN.md`
  `decisiones`: el flujo de planning es válido estructuralmente, pero el catálogo actual de analyzers no está bien alineado con este repo de workflow
  `impacto`: la validación funcional avanza, pero no se considera cerrada hasta probar un issue GitHub real o definir analyzers específicos para este tipo de repositorio

- `fecha`: 2026-03-19
  `paso`: 10.4
  `estado`: parcial
  `resumen`: se confirmó que el flujo puede producir un `PLAN.md` coherente en simulación cuando el issue se modela localmente
  `archivos`: `/tmp/cli-validation-sim/doc/features/Make clarification workflow portable across CLIs/PLAN.md`
  `decisiones`: la consolidación documental del plan puede validarse sin GitHub real; la orquestación de analyzers sigue dependiendo del catálogo disponible
  `impacto`: deja validada la salida documental del workflow, pero no su integración completa con un issue real

- `fecha`: 2026-03-19
  `paso`: 3.2
  `estado`: hecho
  `resumen`: se añadió la skill `structured-user-questions` para replicar el comportamiento documentado de `AskUserQuestion` de forma portable y se enlazó desde las skills que hacen aclaraciones
  `archivos`: `.agents/skills/structured-user-questions/SKILL.md`, `.agents/skills/create-new-gh-issue/SKILL.md`, `.agents/skills/start-planning-issue/SKILL.md`, `.agents/templates/skill-template.md`
  `decisiones`: se prefirió una skill/protocolo portable sobre una tool universal inexistente entre runtimes; si un runtime tiene primitiva nativa, deberá preservar este contrato
  `impacto`: las aclaraciones críticas ya tienen una semántica reusable y consistente entre CLIs

- `fecha`: 2026-03-19
  `paso`: 10.7
  `estado`: hecho
  `resumen`: se validó que la nueva skill `structured-user-questions` también se materializa para Kilo
  `archivos`: `scripts/sync-skills.sh`, `/tmp/cli-agnostic-skills-2/.kilocode/skills/structured-user-questions/SKILL.md`
  `decisiones`: cualquier skill nueva seguirá entrando en el mismo flujo de materialización de Kilo
  `impacto`: confirma que la capa de skills portables sigue siendo extensible sin añadir lógica vendor-specific

Formato de ejemplo:

- `fecha`: 2026-03-19
  `paso`: 3.2
  `estado`: parcial
  `resumen`: se revisaron las skills canónicas y se detectó acoplamiento vendor-specific en `create-new-gh-issue`
  `archivos`: `.agents/skills/create-new-gh-issue/SKILL.md`, `docs/CLI_AGNOSTIC_PLAN.md`
  `decisiones`: las skills seguirán siendo la única unidad funcional; no se crearán commands extra en v1
  `impacto`: queda pendiente neutralizar el lenguaje de tools antes de considerar cerrada la fase 3

## Decisiones no negociables

### 1. Los adapters no son la fuente de verdad

Nunca editar manualmente como fuente principal:

- `.claude/agents/*`
- `.codex/agents/*`
- `.opencode/agents/*`
- `.kilo/agents/*`

### 2. Todo agente nuevo debe salir conectado

La skill `create-agent` no se considerará completa si solo crea el YAML canónico.

Debe crear también los conectores para las CLIs soportadas.

### 3. Skills por encima de commands

Los workflows de usuario deben modelarse como skills.

### 4. Orquestación autónoma preservada

La skill orquestadora de planning debe seguir pudiendo llamar agentes especializados de forma autónoma.

### 5. Capacidades correctas por runtime

No vale copiar la misma lista de tools a todos los adapters.

Cada adaptador debe mapear correctamente capacidades, tools y permisos según la convención real de su CLI.

## Riesgos

### Riesgo 1

Diferencias entre runtimes en permisos, tools o metadata.

Mitigación:

- prompt base neutral
- capacidades canónicas en vez de tools literales
- diferencias aisladas en `compatibility`

### Riesgo 2

Duplicación accidental entre canónico y adapters.

Mitigación:

- generación determinista
- adapters no editables como fuente principal

### Riesgo 3

Que una CLI permita menos autonomía o distinta semántica de invocation.

Mitigación:

- documentar degradaciones aceptables
- preservar primero potencia funcional

## Criterio de éxito final

La migración será exitosa cuando:

- el repo tenga una fuente de verdad neutral
- el workflow principal siga preguntando, planificando y delegando
- los analyzers sigan siendo invocados autónomamente cuando aplique
- las skills sustituyan a los commands
- la skill `create-agent` cree tanto el agente canónico como sus conectores multi-CLI

## Fuentes

- AGENTS.md: https://agents.md/
- Agent Skills overview: https://agentskills.io/home
- Agent Skills spec: https://agentskills.io/specification
- Claude Code memory: https://code.claude.com/docs/en/memory
- Claude Code skills: https://code.claude.com/docs/en/slash-commands
- Claude Code subagents: https://code.claude.com/docs/en/sub-agents
- Codex AGENTS.md: https://developers.openai.com/codex/guides/agents-md
- Codex skills: https://developers.openai.com/codex/skills
- Codex subagents: https://developers.openai.com/codex/subagents
- Codex config reference: https://developers.openai.com/codex/config-reference
- OpenCode intro: https://opencode.ai/docs/
- OpenCode skills: https://opencode.ai/docs/skills
- OpenCode agents: https://opencode.ai/docs/agents/
- OpenCode permissions: https://opencode.ai/docs/permissions/
- Kilo AGENTS.md: https://kilo.ai/docs/customize/agents-md
- Kilo skills: https://kilo.ai/docs/customize/skills
- Kilo subagents: https://kilo.ai/docs/customize/custom-subagents
- Kilo CLI: https://kilo.ai/docs/cli
