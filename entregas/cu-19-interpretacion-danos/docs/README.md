# Documentación de apoyo de CU-19

La puerta de entrada es el [README del proyecto](../README.md). Las
[specs funcionales](../specs/) contienen la definición presentada en la Entrega 1; la
[arquitectura](../ARCHITECTURE.md) y los [ADRs](../decisions/) son la Entrega 2. Este
directorio reúne sus decisiones y antecedentes.

- [Registro de ADRs](adr/README.md): 0001–0009 aceptados; cada ADR conserva su
  evidencia de aceptación. [`decisions/`](../decisions/) es la copia de esos
  nueve en el formato de la asignatura.
- [Evaluación de punta a punta](evidencias/46-evaluacion-punta-a-punta.md): la
  ejecución sobre 30 imágenes y la revisión manual de 10 informes.
- [Limitaciones conocidas](limitaciones.md): qué no hace bien el sistema, con su origen y las cifras medidas.
- [Workflow](workflow.md), [template de Spec](templates/spec-template.md) y
  [template de ADR](adr/template.md): procedimientos del equipo.
- [Diseño previo multiagente](piia2-arquitectura-multiagente.md): contexto del
  reparto y de los contratos anteriores.
- Guías anteriores: [costes](guias/agente2-costes-cobertura-guia.md),
  [RAG](guias/agente2-rag-normativa-guia.md),
  [informe](guias/agente3-informe-guia.md) y
  [ADK](guias/integracion-adk-guia.md). Conservan ejemplos de versiones previas;
  la guía antigua del RAG usa ChromaDB, mientras la spec vigente usa PostgreSQL.
- Antecedentes: [validación de scores](historico/14-validar-scores-confianza.md),
  [registro de decisiones previas](historico/37-adrs-decisiones-previas.md) y
  [robustez de PIIA1](historico/mejora-robustez-tipos-vehiculo.md).

## Mapa de rutas de esta edición

| Ubicación anterior | Ubicación en la entrega |
|---|---|
| `docs/` en la raíz del fork | `docs/` dentro de la carpeta del caso |
| `specs/*-guia.md` | `docs/guias/` |
| `specs/piia2-arquitectura-multiagente.md` | `docs/piia2-arquitectura-multiagente.md` |
| Planes 14/37 y mejora histórica de PIIA1 en `specs/` | `docs/historico/` |

Se conservan numeración, IDs de AC, autores y revisiones de las versiones fuente.
Los enlaces fijados a commits históricos mantienen sus rutas de entonces. La
reorganización no acepta diseños nuevos ni elimina gates de implementación; los
metadatos de aceptación se refieren a las versiones citadas, no atribuyen una
aprobación nueva a esta edición documental de la entrega.

La [spec de orquestación web](../specs/34-orquestacion-web.md) y el
[ADR 0007](adr/0007-orquestacion-adk-web-efimera.md) están aceptados, y la demo
web está integrada. Parte de sus criterios sigue sin acreditar: ver
[limitaciones](limitaciones.md#web-de-peritaje-34).

Las rutas `docs/polizas_sinteticas/` y `docs/legal/` del paquete de Plexus no
pertenecen a esta carpeta y se mantienen sin cambios. Los documentos de workflow
que enlazan herramientas del fork usan versiones fijadas para que sigan siendo
consultables fuera de ese repositorio.
