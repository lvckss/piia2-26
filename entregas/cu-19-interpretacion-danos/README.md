<div align="center">

<h1>CU-19 · Interpretación de daños en vehículos</h1>

<p>De una foto de daños a un informe de peritaje que se pueda revisar.</p>

<p>
  <img alt="Estado: prototipo" src="https://img.shields.io/badge/estado-prototipo-orange?style=flat-square">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white">
  <img alt="React y TypeScript" src="https://img.shields.io/badge/React_%2B_TypeScript-20232A?style=flat-square&amp;logo=react&amp;logoColor=61DAFB">
  <img alt="Bun y Hono" src="https://img.shields.io/badge/Bun_%2B_Hono-171717?style=flat-square&amp;logo=bun&amp;logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&amp;logo=postgresql&amp;logoColor=white">
</p>

<p>
  <a href="#qué-es-el-proyecto">El proyecto</a> ·
  <a href="#resultados">Resultados</a> ·
  <a href="#limitaciones-principales">Limitaciones</a> ·
  <a href="#primeros-pasos">Primeros pasos</a> ·
  <a href="ARCHITECTURE.md">Arquitectura</a> ·
  <a href="specs/">Specs</a> ·
  <a href="decisions/">ADRs</a> ·
  <a href="#equipo">Equipo</a>
</p>

<p>Proyecto Integrador de IA II · <a href="https://www.usc.gal/es">Universidad de Santiago de Compostela</a> · <a href="https://www.plexus.es/">Plexus Tech</a></p>

</div>

## Qué es el proyecto

Este prototipo ayuda a un perito o tramitador a revisar
los daños de un vehículo. Partimos de una foto, contrastamos las detecciones con
un modelo de visión y calculamos el coste de reparación y la cobertura con las
reglas de Plexus Tech. El informe reúne los hallazgos, las dudas y las fuentes
consultadas para que una persona pueda revisarlos.

La idea es separar lo que vemos de lo que podemos presupuestar: un daño dudoso
sigue siendo dudoso, y cada importe sale de la herramienta de costes.

> [!NOTE]
> Los tres agentes, el RAG y la [pestaña web de peritaje](app/docs/peritaje-ui.md) están integrados en `main`. La web funciona como demo con las detecciones ya exportadas de 500 imágenes: no ejecuta el detector, y [parte de su especificación sigue sin acreditar](docs/limitaciones.md#web-de-peritaje-34). Los [resultados](#resultados) se midieron sobre la versión [`66942ac`](https://github.com/lvckss/piia2-26/commit/66942acfc784d67dd2f3974ff6da93fff4fc0e98). La tabla de estado de la [arquitectura](ARCHITECTURE.md) es del 18 de noviembre, anterior a esa integración.

<details>
<summary>Por qué estamos trabajando en esto</summary>

### Motivación

La inspección manual de daños requiere tiempo. Además, una detección automática puede ser un falso positivo: en las 500 imágenes analizadas de CarDD, las predicciones iniciales con score ≥ 0,3 presentan una precisión inferior al 15 % por clase (medición y límites en [confianza de los hallazgos](specs/agente-confianza-hallazgos.md)). Convertirlas directamente en afirmaciones económicas produciría presupuestos con daños no confirmados.

Queremos estudiar si una segunda opinión de visión y una separación explícita entre hallazgos confirmados, pendientes y rechazados permiten elaborar un informe más claro y trazable. Las cifras se calculan mediante la herramienta de Plexus Tech, no las inventa un modelo de lenguaje. El RAG aporta los textos que respaldan las conclusiones y el informe declara cuándo faltan fuentes.

El destinatario es una persona que revisa el siniestro. El prototipo no sustituye su criterio ni toma decisiones vinculantes.

</details>

## Alcance

**Foto → detecciones → hallazgos → presupuestos y fuentes → informe Markdown.**

El recorrido combina la detección de PIIA1, los tres
agentes y la herramienta de la empresa. El informe separa dos escenarios: solo
daños confirmados y confirmados más pendientes presupuestables.

<details>
<summary>Ver el recorrido completo, las decisiones de alcance y los límites</summary>

El recorrido objetivo es:

1. **Subir una foto** en una pestaña de la web. El flujo consume la detección de PIIA1 y entrega sus resultados al Agente 1. Las detecciones guardadas de 500 imágenes de CarDD se conservan como base reproducible de evaluación y desarrollo. Ese export se identifica por el SHA-256 de su `_manifest.json` (ver [evaluación y trazabilidad](specs/evaluacion-trazabilidad.md)).
2. **Interpretar los daños:** pieza, severidad, veredicto de visión, caja y nivel de confianza. Los hallazgos se muestran sin edición; los dudosos no se presentan como confirmados.
3. **Proponer una categoría de vehículo y un coche de referencia.** La persona confirma o corrige la elección. Si el vehículo es `desconocido`, el presupuesto usa el vehículo de menor coste del catálogo, como hacen las aseguradoras y los peritos; si en el taller el importe resulta mayor, se avisa a la aseguradora (decisión con el profesorado del 10 de noviembre). En un parte real la categoría es un dato obligatorio, así que este caso solo aparece en el prototipo con foto; cómo puede la persona elegir otro coche se fija en la spec de orquestación. Un fallo técnico de la consulta detiene el flujo. No se identifica la marca y el modelo reales por la foto.
4. **Completar el contexto del siniestro:** vehículo elegido, taller, región, rol y demás datos necesarios; póliza cuando corresponda. El cálculo exige un `vehiculo_id` válido antes de empezar.
5. **Calcular dos escenarios de reparación, cobertura e indemnización:** solo daños confirmados y confirmados más pendientes presupuestables. Las reglas y los importes proceden del cálculo determinista con el paquete sintético de Plexus Tech.
6. **Recuperar pólizas y legislación con fuentes**, filtrando por póliza cuando proceda, con PostgreSQL/pgvector local. Se compararon embeddings small y large con 25 preguntas y se mantiene small por coste.
7. **Generar, comprobar, mostrar y descargar el informe Markdown.** Se distinguen los dos escenarios, las dudas y los límites de las fuentes; un importe inconsistente impide publicarlo.

La [spec de orquestación](specs/34-orquestacion-web.md) reúne el recorrido web, las confirmaciones y los errores, con el [ADR 0007](docs/adr/0007-orquestacion-adk-web-efimera.md) aceptado. La demo integrada ([#117](https://github.com/lvckss/piia2-26/pull/117)) parte de detecciones exportadas; el recorrido con una imagen nueva y el detector real no está acreditado.

Se incluye también la [evaluación de punta a punta](docs/evidencias/46-evaluacion-punta-a-punta.md): configuración, datos usados, resultados y limitaciones. El objetivo del proyecto completo es levantar la aplicación con un único Compose local, pero `compose.yaml` solo contiene PostgreSQL compartida con pgvector, utilizada por el explorador y el RAG. **El Compose del conjunto completo no está hecho** (AC-013 de la [#34](https://github.com/lvckss/piia2-26/issues/34)). No se indexa con servicios de pago al arrancar.

Queda fuera del alcance:

- una tasación vinculante, la aprobación automática de reparaciones o la resolución de un expediente de seguro;
- identificar propietarios, personas, matrículas o el modelo exacto del coche desde la imagen;
- entrenar o mejorar el detector de PIIA1; la orquestación reutiliza su servicio, sin investigar otro detector;
- editar los daños desde la interfaz, mantener un historial de casos o generar PDF;
- integrar sistemas reales de aseguradoras o talleres;
- ampliar en esta versión el RAG a un motor completo de exclusiones y plazos: queda como evolución requerida, separada del respaldo documental inicial;
- garantizar fiabilidad en daños que el detector no proponga o en condiciones no cubiertas por la evaluación.

Los vehículos, precios, tiempos de reparación y pólizas de Plexus Tech son **sintéticos**; la legislación es real. Las cifras de reparación y cobertura son orientativas y no vinculantes. Recuperar una cita no equivale a verificar una conclusión. Si faltan fuentes suficientes, el informe lo advierte expresamente y requiere revisión.

</details>

> [!IMPORTANT]
> Trabajamos con vehículos, precios y pólizas sintéticos de Plexus Tech; la legislación es real. Las estimaciones son orientativas y requieren revisión humana. Una cita recuperada tampoco garantiza que una conclusión sea correcta.

## Resultados

Ejecución del **27 de noviembre** sobre 30 imágenes de CarDD, con el modelo de visión (`gpt-6-luna`) y el RAG reales y siniestros **sintéticos** sin relación con la foto ([evidencia completa](docs/evidencias/46-evaluacion-punta-a-punta.md)).

| Comprobación automática, 30 imágenes | Resultado |
|---|---|
| Informes generados sin errores técnicos | 30 de 30 |
| Informes con cifras que no salen del cálculo de costes | 0 |
| Hallazgos confirmados / pendientes / fuera del coste | 94 / 3 / 137, de 234 |
| Temas del RAG con pasajes | 38 de 38 |
| Justificaciones generadas | 38 de 38 |
| Informes iguales al repetir con las mismas entradas y la caché | 30 de 30 |

| Revisión manual de 10 informes, una sola persona | Resultado |
|---|---|
| Daños confirmados correctos | 8 sí, 2 en parte |
| Sin daño principal omitido o sin presupuestar | 7 de 10 |
| Pieza y lado correctos | 9 de 10 |
| Severidad correcta | 7 de 10 (subestimada en 3) |
| Aritmética y cobertura de los importes | 10 de 10 |
| Avisos de revisión humana suficientes | 7 de 10 |
| Vehículo y su procedencia | 10 de 10 |
| Texto del informe sin fallos | 0 de 10 |

Además: justificaciones [fieles y pertinentes en 11 de 11](https://github.com/lvckss/piia2-26/issues/97#issuecomment-7239125068); recuperación [suficiente en 23 de 25 preguntas](https://github.com/lvckss/piia2-26/issues/32#issuecomment-7196320140) (revisión asistida, no independiente); y las comprobaciones sin clave [repetidas por otra persona](https://github.com/lvckss/piia2-26/issues/46#issuecomment-7276853744) sobre las salidas versionadas. Son indicios sobre una muestra pequeña, **no tasas de acierto**.

## Limitaciones principales

La lista completa, con el origen y la evidencia de cada una, está en [limitaciones](docs/limitaciones.md).

- **Un daño que el detector no marca no llega al informe.**
- **El modelo de visión cambia entre ejecuciones:** del 21 al 24 % de los hallazgos varía en algún campo con las mismas fotos.
- **Se pueden presupuestar daños de otro vehículo** presente en la foto: en 001248, 211,79 € de 1.184,90 €.
- **El vehículo queda como `desconocido` en 14 de 30 imágenes**; se usa entonces el de menor coste y el informe lo avisa.
- **La herramienta de costes presupuesta una sola reparación por pieza**, elegida por severidad y no por alcance.
- **La web es una demo** con detecciones exportadas; faltan el despliegue conjunto y parte de su verificación.
- **Datos sintéticos y un solo revisor:** los importes son orientativos y no es una tasación.

## Primeros pasos

Para reproducir los 30 informes de las salidas versionadas, sin clave ni red, hace falta el paquete de datos de la empresa extraído en la raíz del repositorio (`piia2_paquete_datos/`, no versionado). Detalle en la [guía de informes](app/agentes/informes_reales/README.md).

```bash
cd entregas/cu-19-interpretacion-danos/app/agentes/informes_reales
python evaluar_informes.py --repetir
```

La demo web se arranca siguiendo la [guía de la pestaña Peritaje](app/docs/peritaje-ui.md); necesita además las imágenes de CarDD, PostgreSQL y una clave propia.

Para el resto de componentes, desde la raíz del repositorio de la asignatura:

```bash
cd entregas/cu-19-interpretacion-danos
just  # muestra los comandos disponibles
```

Para ejecutar los componentes, consulta [la guía de la aplicación](app/README.md#comandos-con-just).
La preparación del dataset está en [la guía de CARDD](scripts/README.md).

> [!TIP]
> Para revisar el proyecto, empieza por [ARCHITECTURE.md](ARCHITECTURE.md), [las decisiones](decisions/), la [evaluación](docs/evidencias/46-evaluacion-punta-a-punta.md) y las [limitaciones](docs/limitaciones.md). Las specs de abajo describen las funcionalidades; [docs/README.md](docs/README.md) reúne el material de apoyo.

## Equipo

| Integrante | Responsabilidad | Contacto |
|---|---|---|
| Lucía Luis Castaño | Visión, datos y evaluación; coordinación de la entrega | lucia.luis.castano@rai.usc.es |
| Víctor Hidalgo Carreira | Costes, cobertura e informe | victor.hidalgo@rai.usc.es |
| Lucas García Ruiz | RAG, orquestación e integración | lucas.garcia0@rai.usc.es |

## Estructura y guía de lectura

<details>
<summary>Ver el mapa de carpetas</summary>

```text
cu-19-interpretacion-danos/
├── README.md        # visión del proyecto, alcance y equipo
├── ARCHITECTURE.md  # arquitectura de la solución: diagrama, componentes y flujo
├── specs/           # funcionalidades y sus criterios de aceptación
├── decisions/       # ADRs de las decisiones de implementación (0001–0009)
├── justfile         # comandos de desarrollo y preparación local
├── compose.yaml     # PostgreSQL compartida con pgvector; conjunto completo pendiente
├── scripts/         # preparación de PostgreSQL, CARDD y verificación de la entrega
├── docs/            # registro de ADRs, evidencias, limitaciones, workflow y apoyo
│   ├── adr/
│   ├── architecture/
│   ├── evidencias/
│   ├── guias/
│   ├── historico/
│   └── templates/
└── app/             # código: agentes, backend, web y la base heredada de PIIA1
```

</details>

### Specs funcionales que se evalúan

<details>
<summary>Ver las funcionalidades y sus criterios de aceptación</summary>

Cada fichero explica qué construir, por qué, sus restricciones y los criterios verificables. Los estados de verificación se incluyen como información de desarrollo: un criterio pendiente no es una afirmación de que la funcionalidad ya esté implementada. Los IDs se mantienen para conservar la trazabilidad.

| Funcionalidad | Spec | Resultado definido |
|---|---|---|
| Interpretación visual de daños | [interpretacion-danos-imagen.md](specs/interpretacion-danos-imagen.md) | De predicciones e imagen a hallazgos con pieza, severidad y veredicto. |
| Confianza y filtro de hallazgos | [agente-confianza-hallazgos.md](specs/agente-confianza-hallazgos.md) | Distinguir confirmados y pendientes, registrando lo filtrado. |
| Categoría del vehículo | [28-categoria-vehiculo.md](specs/28-categoria-vehiculo.md) | Proponer un segmento y su representante, o declarar `desconocido`. |
| Costes y cobertura | [30-costes-cobertura.md](specs/30-costes-cobertura.md) | Dos escenarios de coste y su cobertura e indemnización orientativas. |
| Recuperación documental y Agente 2 | [32-rag-normativa.md](specs/32-rag-normativa.md) | Fuentes de póliza/legislación, diagnóstico de recuperación y composición con costes. |
| Informe de peritaje | [31-informe-peritaje.md](specs/31-informe-peritaje.md) | Markdown con cifras comprobadas y advertencias diferenciadas. |
| Equivalencias de reglas de coste | [88-equivalencias-reglas-coste.md](specs/88-equivalencias-reglas-coste.md) | Presupuestar con una regla equivalente declarada las combinaciones sin regla propia. |
| Justificación de la normativa | [97-justificacion-llm-normativa.md](specs/97-justificacion-llm-normativa.md) | Explicar con un LLM los pasajes recuperados, con citas comprobadas. |
| Orquestación web | [34-orquestacion-web.md](specs/34-orquestacion-web.md) | Recorrido foto → confirmación → informe; demo integrada, con criterios aún sin acreditar. |
| Evaluación y trazabilidad | [evaluacion-trazabilidad.md](specs/evaluacion-trazabilidad.md) | Medidas reproducibles por componente y límites de la evaluación. |

Para seguir la cadena principal, leer visión → categoría → costes → RAG → informe → orquestación. Confianza y evaluación describen cómo se controlan las dudas y cómo se comprobarán los resultados.

</details>

### Arquitectura y decisiones (Entrega 2)

La [arquitectura](ARCHITECTURE.md) explica los componentes y el flujo de datos.
Las decisiones de implementación están en [decisions/](decisions/).

<details>
<summary>Ver los nueve ADR y su estado</summary>

- [ARCHITECTURE.md](ARCHITECTURE.md): diagrama, componentes y flujo de punta a punta de la solución.
- [decisions/](decisions/): decisiones de implementación en el formato de la asignatura (copia de [docs/adr/](docs/adr/README.md), que conserva su historial de aceptación). Cada una recoge decisión, motivación, alternativas y referencias:
  - [ADR 0001: Categoría del vehículo estimada por visión en el contrato del Agente 1](decisions/0001-categoria-vehiculo-contrato-agente1.md) — Aceptado
  - [ADR 0002: Contrato JSON entre agentes, con todos los hallazgos y su nivel de confianza](decisions/0002-contrato-json-entre-agentes.md) — Aceptado
  - [ADR 0003: API de OpenAI con la clave de la empresa como proveedor de modelos](decisions/0003-proveedor-openai-clave-empresa.md) — Aceptado
  - [ADR 0004: Costes con la herramienta y los datos de la empresa, no con precios propios](decisions/0004-herramienta-costes-datos-empresa.md) — Aceptado
  - [ADR 0005: Filtro previo por clase de las detecciones que se envían al modelo de visión](decisions/0005-filtro-previo-detecciones-por-clase.md) — Aceptado
  - [ADR 0006: RAG con PostgreSQL, comparación de embeddings y estado de recuperación](decisions/0006-rag-postgresql-estado-recuperacion.md) — Aceptado
  - [ADR 0007: Orquestación en Python directo, interfaz web y ejecuciones efímeras](decisions/0007-orquestacion-adk-web-efimera.md) — Aceptado
  - [ADR 0008: Equivalencias versionadas para las combinaciones sin regla de coste](decisions/0008-equivalencias-reglas-coste.md) — Aceptado
  - [ADR 0009: Justificación con un LLM de la normativa recuperada, en el Agente 2](decisions/0009-justificacion-llm-normativa.md) — Aceptado

</details>

### Material de apoyo

- [Índice de documentación](docs/README.md): decisiones, guías anteriores y mapa de documentos reubicados.
- [Registro de ADRs](docs/adr/README.md): decisiones 0001–0009 aceptadas; cada ADR conserva su evidencia de aceptación.
- [Evaluación de punta a punta](docs/evidencias/46-evaluacion-punta-a-punta.md) y [limitaciones conocidas](docs/limitaciones.md).
- [Workflow](docs/workflow.md) y [template de Spec](docs/templates/spec-template.md): procedimientos internos, no funcionalidades adicionales.
- [Diseño previo multiagente](docs/piia2-arquitectura-multiagente.md), `docs/guias/` y `docs/historico/`: referencias de apoyo con sus decisiones y versiones históricas. Los contratos vigentes de esta entrega son los de `specs/`; una guía anterior no los sustituye.
- [Aplicación](app/README.md): backend, frontend, ML y contenedores; los [agentes](app/agentes/README.md) y la [pestaña Peritaje](app/docs/peritaje-ui.md) tienen su propia guía.

## Desarrollo y preparación local

Desde la raíz del repositorio de la asignatura, entra en la carpeta del caso:

```bash
cd entregas/cu-19-interpretacion-danos
just           # muestra los comandos disponibles
just cardd     # prepara el entorno Python y descarga/comprueba CARDD
```

Si recibes esta carpeta por separado, ejecuta los mismos comandos desde su raíz.
El descargador, sus requisitos y el `justfile` están incluidos; no dependen de
archivos auxiliares de la raíz de la asignatura. Consulta los
[prerrequisitos y comandos de frontend/backend](app/README.md#comandos-con-just)
y la [guía de descarga](scripts/README.md). La preparación de archivos CARDD
no crea ni carga PostgreSQL.

La base del proyecto se ejecuta en Docker: `just db-init` la prepara la primera
vez y `just db-up` la arranca después conservando sus datos. El backend y el
RAG utilizan esa misma instancia. Consulta la
[guía de PostgreSQL compartida](docs/postgresql-local.md).

Para preparar e indexar las pólizas y legislación: `just rag-setup`,
`just rag-plan` y `just rag-index <presupuesto-USD>`. El [README del RAG](app/agentes/agente_recuperacion/README.md#indexado-reproducible)
explica los modelos, los datos locales y las pruebas. Consulta la
[evidencia del primer indexado](docs/evidencias/32-indexado.md).
La búsqueda con filtro por póliza está disponible mediante `just rag-query-plan`
y `just rag-query <presupuesto-USD> <pregunta> [poliza-id] [modelo]`;
[uso y errores](app/agentes/agente_recuperacion/README.md#búsqueda-con-fuentes-y-filtro-por-póliza).
Las comprobaciones están en la [evidencia de búsqueda](docs/evidencias/32-busqueda.md).
Las recetas Just usan Linux/macOS/WSL; el README del RAG incluye equivalentes
de PowerShell para Windows. `agente2()` compone costes, recuperación y
justificaciones; la [revisión de las 25 preguntas](https://github.com/lvckss/piia2-26/issues/32#issuecomment-7196320140)
fue asistida, no independiente.
