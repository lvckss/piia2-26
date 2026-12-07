<p align="center">
  <img src="docs/architecture/cover.svg" alt="CU-19: de una imagen de daños a un informe trazable. Visión interpreta, código calcula, fuentes respaldan y una persona revisa." width="100%">
</p>

# Arquitectura · Interpretación de daños en vehículos

**Una fotografía se convierte en hallazgos; los hallazgos, en dos estimaciones; las estimaciones y sus fuentes, en un informe para revisión humana.**

| Caso de uso | Base documentada | Lectura del estado |
|---|---|---|
| CU-19 · PIIA2 · Plexus Tech | [`main` · `180bec7`](https://github.com/lvckss/piia2-26/tree/180bec7c064b0c85dea06cf640fab57384bf31b0) · 7 de diciembre de 2026 | Componentes y demo web integrados; verificación funcional global aún incompleta. |

> [!IMPORTANT]
> La pestaña de peritaje y su backend están integrados por #117. La demo usa detecciones exportadas de 500 imágenes y visión real; no ejecuta SAM3 en este modo. `agente2()`, el diagnóstico RAG y las justificaciones están integrados por #108. La evaluación asistida del RAG alcanza 23/25 con ambos modelos. Compose del conjunto, imagen nueva y las restantes verificaciones web siguen pendientes: consultar [limitaciones](docs/limitaciones.md).

El inventario y los Mermaid reflejan ese snapshot. El mapa SVG conserva expresamente
su corte histórico del 10 de noviembre; su leyenda no describe el estado actual.
Las decisiones aceptadas se consultan en el registro canónico de ADRs.

<p align="center">
  <a href="#01--el-sistema-en-un-vistazo">Mapa del sistema</a> ·
  <a href="#02--qué-existe-hoy">Estado real</a> ·
  <a href="#03--de-la-foto-al-informe">Recorrido</a> ·
  <a href="#04--contratos-y-datos">Contratos</a> ·
  <a href="#07--ejecución-y-despliegue">Despliegue</a> ·
  <a href="#11--decisiones-y-trazabilidad">Decisiones</a>
</p>

## 01 · El sistema en un vistazo

El usuario es un perito o tramitador que necesita interpretar daños visibles,
obtener una estimación orientativa y entender qué la respalda. El sistema asiste
esa revisión: conserva incertidumbre, separa escenarios y muestra procedencia.

| VISIÓN | CÁLCULO | FUENTES | INFORME |
|---|---|---|---|
| PIIA1 propone detecciones; Agente 1 contrasta la imagen. | La herramienta de Plexus y el código de cobertura calculan los importes. | El RAG recupera pasajes de póliza y legislación con su referencia. | Agente 3 genera Markdown; la orquestación comprueba sus importes antes de publicarlo. |

![Mapa histórico del 10 de noviembre: estados anteriores a la integración del RAG y del informe; consultar el inventario actualizado del apartado 02.](docs/architecture/system-map.svg)

**Cómo leer el mapa.** Conserva la arquitectura objetivo y el estado del snapshot del 10 de noviembre; para el estado actual se usa el apartado 02. Verde indica código integrado; ámbar, una pieza planificada
pendiente de implementación o aceptación; violeta identifica datos o servicios
externos. Las conexiones discontinuas muestran la integración objetivo. Tener
dos componentes implementados no implica que estén conectados automáticamente.
El SVG es vectorial y se puede abrir para ampliarlo.

**Descripción textual del recorrido actual.** La pestaña llama al backend Hono,
que transporta las solicitudes al orquestador Python. En fase A, la demo lee las
predicciones exportadas y Agente 1 contrasta la foto con visión. Tras confirmar
vehículo y contexto, `agente2()` compone costes, fuentes y diagnóstico; Agente 3
genera el Markdown y se comprueban sus cifras antes de mostrarlo y descargarlo.
La vía de detector por API está implementada por separado y sigue sin verificación
completa con imagen nueva. La base vectorial persiste en PostgreSQL; el Compose
que despliega todos los servicios todavía no está entregado.

### Cinco reglas que atraviesan la arquitectura

1. **Las cifras proceden del código.** El modelo visual interpreta daños;
   no fija precios, franquicias ni indemnizaciones.
2. **La duda viaja con el hallazgo.** `confirmed` y `needs_review` se conservan
   hasta el informe; un rechazo visual también queda explicado.
3. **La procedencia acompaña a la fuente.** Un extracto recuperado mantiene
   documento y sección. Recuperarlo no equivale a verificar una conclusión jurídica.
4. **El contexto económico lo aporta el usuario.** Vehículo, taller, póliza,
   antigüedad y kilómetros determinan el cálculo. La propuesta de categoría
   requiere confirmación; no identifica por sí sola marca y modelo exactos.
5. **La revisión humana sigue siendo necesaria.** Los precios, pólizas y reglas
   de evaluación económica son sintéticos; la legislación es un snapshot real.
   El prototipo no produce una tasación vinculante.

## 02 · Qué existe hoy

Código y contratos contrastados con `main` `180bec7`. Estar integrado no acredita
por sí solo toda la DoD: las comprobaciones pendientes se señalan por componente.

| Pieza | Estado en el snapshot | Evidencia y límite |
|---|---|---|
| Detección PIIA1 | **Código integrado** | [`StrategyPipeline/`](app/ml/StrategyPipeline/) y [`ml/api/`](app/ml/api/). La vía API admite imagen nueva; la demo web usa predicciones exportadas. |
| Explorador y peritaje | **Integrados** | [`explorer.tsx`](app/frontend/src/routes/explorer.tsx) y [`peritaje.tsx`](app/frontend/src/routes/peritaje.tsx); pestaña, proxy Hono y servicio Python por #117. |
| Agente 1 y categoría | **Integrados** | [`analizar_imagen`](app/agentes/agente_multimodal/agente1.py), [Spec #28](specs/28-categoria-vehiculo.md) y [ADR 0001 Aceptado][adr1]. `desconocido` mantiene referencia nula; el orquestador resuelve vehículo/procedencia. |
| Costes y cobertura | **Integrados por #59** | `estimar_siniestro` genera dos escenarios con reglas de código y `normativa: []`; `agente2()` añade el respaldo documental. |
| RAG y composición | **Integrados por #72/#108** | [Spec 32 v1.7][rag-spec], [ADR 0006 Aceptado][adr6], PostgreSQL/pgvector, citas, diagnóstico y selección de temas. Resultado asistido 23/25; siguen verificaciones de cierre de #32. |
| Equivalencias y justificaciones | **Integradas** | ADRs 0008/0009; #94/#95/#105 y #101/#103/#108. #113 amplía citas y #119 añade un filtro de tema/póliza opcional. |
| Agente 3 | **Integrado** | [`informe.py`](app/agentes/agente_redactor/informe.py): Markdown determinista, procedencia de vehículo, justificaciones y comprobación monetaria. |
| Orquestación | **Integrada por #117; plan #60 aceptado** | [`pipeline.py`](app/agentes/orquestador/pipeline.py), [`workflow.py`](app/agentes/orquestador/workflow.py), [Spec 34 v1.7][orq-spec] y [ADR 0007 Aceptado][adr7]. Python directo, dos fases y estado efímero. |
| ADK + OpenAI | **Experimento integrado por #52** | [`orquestador/README.md`](app/agentes/orquestador/README.md). No es dependencia ni coordinador del producto. |
| Docker Compose | **PostgreSQL y ML por separado** | [`compose.yaml`](compose.yaml) prepara PostgreSQL/pgvector; [Compose ML](app/docker/ml-api/docker-compose.yml) cubre el detector. Falta el conjunto de AC-013 de #34. |

### Conexiones disponibles y verificación pendiente

```mermaid
flowchart LR
    UI["Pestaña Peritaje"] --> API["Hono · /api/peritajes"]
    API --> O["Workflow Python · dos fases"]
    E["500 documentos de predicciones"] --> O
    O --> A1["Agente 1 · visión real"]
    A1 --> CT["Confirmación de vehículo y contexto"]
    CT --> A2["agente2 · costes, RAG, diagnóstico y justificación"]
    A2 --> PG[("PostgreSQL + pgvector")]
    A2 --> A3["Markdown + comprobar_cifras"]
    A3 --> UI
    O -. "Vía API independiente; verificación completa pendiente" .-> ML["Detector PIIA1"]
```

La adaptación entre el JSON de ML y Agente 1 se implementa en el orquestador.
`server/routes/sam3Route.ts` sigue sin montarse directamente en Hono: el recorrido
actual usa [`peritajesRoute.ts`](app/server/routes/peritajesRoute.ts) y el servicio
Python. La presencia de esa ruta histórica no acredita el recorrido con ML real.

## 03 · De la foto al informe

### Recorridos disponibles

Los scripts permiten ejecutar componentes con detecciones y salidas guardadas;
la pestaña añade selección, análisis, contexto, informe y descarga. La demo
selecciona solo imágenes con documento exportado y original local. No acepta una
subida arbitraria en ese modo ni cambia silenciosamente a inferencia ML.

La API del detector conserva otra vía configurable. Su implementación no equivale
a haber verificado foto nueva → detector real → agentes → informe. Los
[ejemplos de contrato](app/agentes/ejemplos_contrato/README.md) y las
[30 salidas guardadas](app/agentes/ejemplos_contrato/agente1_real/README.md)
permiten comprobar contratos y cifras sin repetir visión; no sustituyen ese recorrido.

### Dos fases en la pestaña integrada

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant W as Web + Hono
    participant O as Orquestador Python
    participant D as Documento exportado / API detector
    participant A as Agente 1
    participant B as Agente 2
    participant R as RAG y justificación
    participant T as Tool Plexus
    participant I as Agente 3
    U->>W: Seleccionar imagen y pulsar Analizar
    W->>O: Iniciar fase A con clave de idempotencia
    O->>D: Obtener detecciones según modo configurado
    Note over O,D: Demo exportada sin SAM3, vía API pendiente de verificación completa
    D-->>O: Clases, cajas, áreas y scores
    O->>A: Detecciones adaptadas y misma imagen
    A-->>O: Hallazgos y categoría
    O-->>W: Análisis de solo lectura
    W-->>U: Daños y propuesta de vehículo
    Note over U,O: Espera de confirmación y contexto
    U->>W: Confirmar vehículo y completar siniestro
    W->>O: Iniciar fase B
    O->>B: Hallazgos originales y contexto validado
    B->>T: Calcular ambos escenarios
    T-->>B: Estimaciones deterministas
    B->>R: Temas aplicables y recuperación autorizada
    R-->>B: Citas, diagnóstico y justificaciones
    B-->>O: Resultado completo, cifras preservadas
    O->>I: Generar Markdown y comprobar cifras
    alt Sin importes ajenos
        O-->>W: Publicar resultado
        W-->>U: Mostrar y descargar los mismos bytes UTF-8
    else Verificación fallida
        O-->>W: Error, sin informe descargable
    end
```

La secuencia muestra dependencias lógicas. RAG sin autorización o con incidencias
se conserva como diagnóstico visible y puede producir un informe preliminar.
No se presentan como verificados los temas por recuperar vecinos del índice.

### Vehículo y contexto: lo que la foto no puede resolver

La propuesta de categoría distingue ocho grupos: `A`, `B`, `C`, `SUV-B`,
`SUV-C`, `FURG`, `C-PREMIUM` y `D-PREMIUM`. Un vehículo representante del catálogo
sirve para estimar; no demuestra que sea el modelo fotografiado.

Agente 1 ya devuelve la categoría y su representante; con `desconocido`, la
referencia es `null`, sin fallback a C. Los AC-009/010 de #28 se transfirieron
a #34/#31: la resolución y procedencia son de #34, y el aviso del informe, de #31.
La v1.7 de [#60][orq-spec] conserva **V14 fijo (Dacia Sandero)** si la categoría
válida es `desconocido` y la persona no elige coche, conforme a la
[corrección de Lucía tras la reunión del 2026-11-10][regla-vehiculo] y la
[confirmación de Víctor][confirmacion-vehiculo]. La selección manual sigue
disponible. El contrato integrado usa
`contexto.vehiculo_origen` con `referencia_confirmada`, `seleccion_usuario` o
`minimo_por_defecto`. Víctor [aceptó el contrato de v1.6][aceptacion-vehiculo],
conservado en v1.7 e implementado en la web y el informe. Los generadores guardados incorporan la procedencia mediante #115.

El campo es opcional para entradas anteriores: si falta, el informe trata
`vehiculo_id` como dato de entrada y no muestra aviso de procedencia. El flujo
nuevo CLI/web siempre lo construye y conserva. Si aparece, se valida el valor
y su coherencia: `minimo_por_defecto` exige V14 y `referencia_confirmada` exige
coincidir con la referencia no nula del Agente 1. Una incoherencia produce error
explícito y evita publicar el informe final. Elegir V14 manualmente se distingue
del valor por defecto mediante `seleccion_usuario`.

Pantalla y contrato del informe usan la frase de la corrección:

> Vehículo no identificado en la imagen: el presupuesto usa el vehículo de menor coste del catálogo. Es una estimación a la baja: si el taller encuentra un importe mayor, avisará a la aseguradora para revisarlo.

V14 es una referencia fija a la baja; no garantiza el mínimo exacto para todos
los siniestros ni se comparan los 27 coches en cada ejecución. Valor venal,
pérdida total e indemnización se calculan también con V14: el informe debe avisar
de que ese valor venal no corresponde al coche real y la pérdida total no es
fiable. No se modifica el `null` de #28 ni se aplica el valor por defecto ante
fallos técnicos. El contrato y el ADR 0007 están aceptados e integrados.

La póliza, rol, taller, región, acabado, tipo de pieza, antigüedad y kilómetros
se recogen del contexto. Una imagen de un golpe no permite deducir esas condiciones.
En el código actual `vehiculo_id` es siempre obligatorio.

## 04 · Contratos y datos

La frontera estable entre agentes son **diccionarios JSON serializables por
imagen**, según [ADR 0002](docs/adr/0002-contrato-json-entre-agentes.md).
Los ejemplos son la referencia común; el documento no añade campos al contrato.

| Frontera | Entrada → salida | Estado |
|---|---|---|
| HTTP de PIIA1 | Archivo → `vehicle_damage_assessment[]` con clase, bbox, área y score; visualización opcional | Implementada |
| Adaptación ML → Agente 1 | Respuesta HTTP → `image_id`, `image_path`, `predictions[]` con índice, clase, bbox xywh y score | Implementada en el orquestador; vía ML real pendiente de verificación completa |
| Agente 1 → consumidores | `image_id`, `resumen_filtro_previo`, `findings[]` | Implementada; ADR 0002 |
| Contexto → costes | Catálogos, condiciones y rol del siniestro | Implementada |
| Costes → consumidor | Contexto, valor venal, umbral, dos escenarios, motivos y `normativa` | Implementada; normativa vacía |
| RAG → consumidor | Lista de `{tema, extracto, fuente}` | Búsqueda por #72 y composición por #108 |
| `agente2()` → informe/orquestación | Resultado económico conservado + citas + `diagnostico_rag` | Integrada por #108; ADR 0006 |
| Ampliación de Agente 2 → informe | Campo opcional `justificaciones`: estado por tema, texto y citas o motivo | ADR 0009 y código #101/#103/#108 integrados |
| Agente 3 → orquestación | Markdown; comprobación devuelve importes no permitidos | Funciones y conexión al orquestador integradas por #75/#117 |
| Web → orquestación | Imagen, ejecución, contexto y confirmación; estado y Markdown de respuesta | Integrada por #117; ADR 0007 Aceptado |

### 4.1 · Dos formatos de detecciones

La [respuesta HTTP de ML](app/ml/api/schemas/response.py) publica:

```text
vehicle_damage_assessment[]
  damage_class
  bbox { x, y, width, height }
  area
  score
visualization? { mime_type, image_base64 }
```

[`hallazgos.py`](app/agentes/agente_multimodal/hallazgos.py) consume:

```text
image_id
image_path                 # utilizado después para recortar y consultar visión
predictions[]
  instance_index
  damage_class
  bbox_xywh
  score
```

La adaptación del orquestador conserva coordenadas y scores sobre la misma imagen
normalizada y asigna identificadores/índices estables. El filtro sigue siendo
responsabilidad de Agente 1. La vía ML completa aún requiere su comprobación real.

### 4.2 · Hallazgo interpretado

Cada candidata produce un `finding_id` del tipo `160-1`. El contrato contiene
exactamente estos trece campos por hallazgo:

| Grupo | Campos | Qué permiten seguir |
|---|---|---|
| Identidad y geometría | `finding_id`, `category`, `clase_tool`, `bbox_xywh` | Relación con la detección y traducción al vocabulario de la tool. |
| Confianza | `score`, `score_tier`, `confidence_tier` | Diferencia entre el score original y la decisión final. |
| Segunda opinión visual | `vision_verdict`, `vision_description`, `crop_image_path` | Confirmación, rechazo o incertidumbre, descripción y recorte asociado. |
| Presupuesto | `pieza_id`, `severidad`, `regla_coste_aplicable` | Si existe una combinación utilizable por la herramienta de costes. |

`resumen_filtro_previo` conserva `detecciones_totales`, `candidatas` y
`descartadas_por_clase`. Las detecciones excluidas antes de visión quedan contadas;
las candidatas que visión rechaza permanecen como hallazgos pendientes con su motivo.
Las rutas de recortes son referencias internas, no archivos garantizados en Git
ni rutas que deba aceptar un navegador.

**`confirmed` exige la combinación** del umbral de score de la clase,
`vision_verdict = "confirmado"`, una pieza y una regla de coste aplicable.
El resto es `needs_review`. La calibración de [#44](https://github.com/lvckss/piia2-26/issues/44),
integrada por #70, fija 0,3 para `dent`, `scratch` y `crack`. `lamp broken`,
`glass shatter` y `tire flat` conservan 0,6 sin demostrar el criterio de calidad.
Se usaron 500 imágenes y etiquetas de un modelo juez validado con 60 etiquetas
humanas; los límites están en [la spec de confianza](specs/agente-confianza-hallazgos.md).
PIIA1 no entrega detecciones por debajo de 0,3: en las tres primeras clases
el score ya no frena y decide la visión junto a pieza y regla. Estos umbrales
no son probabilidades de que el diagnóstico sea correcto.

### 4.3 · Contexto del siniestro

El [JSON de contexto](app/agentes/ejemplos_contrato/contexto_siniestro.json)
del ejemplo identifica un Volkswagen Golf de catálogo (`V05`), con póliza
`P-TR-FR300`, tres años y 42.000 km.

| Campos | Papel en el cálculo |
|---|---|
| `vehiculo_id` | Referencia válida del catálogo: piezas, precios y valor venal. |
| `region`, `tipo_taller` | Condiciones de tarifas de reparación. |
| `acabado`, `tipo_pieza` | Pintura y tipo de recambio. |
| `edad_anios`, `km` | Valor venal; números finitos, no negativos y no booleanos. |
| `rol` | `propio` o `tercero_perjudicado`; selecciona la lógica de cobertura. |
| `poliza_id` | Obligatorio y reconocido con rol propio; no condiciona la rama de tercero. |

La validación actual comprueba campos obligatorios, rol, vehículo, antigüedad,
kilómetros y póliza cuando corresponde. No se atribuye a `validar_contexto`
una validación exhaustiva de todos los catálogos de taller/acabado/región:
el formulario y sus validaciones están implementados en la pestaña.

### 4.4 · Dos escenarios económicos, una misma entrada

[`estimar_siniestro`](app/agentes/agente_recuperacion/costes_y_cobertura.py)
separa los hallazgos en tres grupos:

| Grupo | Condición | Efecto |
|---|---|---|
| Confirmados | `confidence_tier = confirmed` | Entran en ambos escenarios. |
| Pendientes presupuestables | No rechazados, con pieza, severidad y regla | Solo se añaden a `con_pendientes`. |
| Fuera del coste | Rechazo visual, pieza/severidad ausente o sin regla | Se conserva `finding_id` y motivo; no se presupuesta. |

La salida común tiene esta forma; cada escenario conserva la estimación de
la herramienta y su cobertura calculada:

```text
image_id, contexto, valor_venal_eur, umbral_perdida_total
escenarios
  confirmados
    hallazgos_incluidos[]
    estimacion { lineas, desglose, subtotal_sin_iva_eur, iva_eur,
                 total_con_iva_eur, arrastres_posibles, ... }
    cobertura { cubierto, motivo, franquicia_eur, perdida_total,
                indemnizacion_estimada_eur }
  con_pendientes
    [las mismas claves]
hallazgos_fuera_del_coste[] { finding_id, motivo }
normativa[] { tema, extracto, fuente }
```

Los puntos suspensivos de este esquema son una abreviación del documento;
la forma completa está en el [JSON de Agente 2](app/agentes/ejemplos_contrato/agente2_salida.json).
Con cero daños se mantienen las claves, importes cero y listas vacías.

### 4.5 · Un caso completo con cifras del contrato

El ejemplo de imagen **160** contiene cinco hallazgos: dos confirmados, dos
pendientes presupuestables y uno rechazado por visión. Su valor venal es
**17.491,54 €**, con umbral de pérdida total **0,75**.

| Concepto | Solo confirmados | Con pendientes |
|---|---:|---:|
| Hallazgos incluidos | `160-1`, `160-4` | `160-1`, `160-4`, `160-3`, `160-5` |
| Subtotal sin IVA | 1.019,46 € | 1.488,23 € |
| IVA | 214,09 € | 312,53 € |
| **Total con IVA** | **1.233,55 €** | **1.800,76 €** |
| Franquicia | 300,00 € | 300,00 € |
| **Indemnización estimada** | **933,55 €** | **1.500,76 €** |
| Pérdida total | No | No |

`160-2` queda fuera por `rechazado_por_vision`. La diferencia entre columnas
representa la incorporación de hallazgos pendientes; no es un intervalo
estadístico de confianza. Los posibles daños asociados (`arrastres_posibles`)
son advertencias y no se añaden automáticamente a los importes.

Estas cifras son las del archivo versionado, no el resultado de una ejecución
nueva realizada para este documento.

## 05 · Responsabilidad de cada componente

### PIIA1 · Detectar y segmentar

El pipeline heredado tiene la frontera `ImageSample → StrategyResult`.
Existen estrategias `baseline`, `sahi` y `geometric_ensemble`; la configuración
de la API selecciona una y carga el predictor al arrancar. El evaluador permite
comparar detecciones con las anotaciones de CarDD.

La API [`POST /v1/damage-assessment`](app/ml/api/routes/damage_assessment.py)
acepta un archivo y devuelve la vista de detecciones. Puede incluir una imagen
anotada en base64. La respuesta pública no transporta todo el objeto interno
de segmentación ni ofrece por sí sola un diagnóstico pericial.

La API valida tipo de contenido, archivo vacío y decodificación. No se afirma
que ya aplique los límites de tamaño/píxeles y la normalización de orientación
que propone #34 para el flujo web.

### Agente 1 · Interpretar la evidencia visual

[`analizar_imagen`](app/agentes/agente_multimodal/agente1.py) coordina:
carga de detecciones → selección → recortes → visión → JSON del contrato.
La consulta de categoría de #28 sobre la imagen completa añade `vehiculo`;
no modifica los trece campos de cada hallazgo.
El cliente OpenAI y el modelo se configuran explícitamente; el catálogo de
Plexus Tech restringe piezas y reglas válidas. El [ADR 0008][adr8] añade una tabla
y un módulo común de equivalencias (#94), ya usados por Agente 1 (#95): solo
reutilizan reglas existentes cuando falta una regla propia, sin cambiar la clase
ni la severidad del hallazgo.

El [filtro previo](app/agentes/agente_multimodal/seleccion.py) aplica
`score_min = 0.5` a `glass shatter` y `top_k = 2` por imagen/clase a
`lamp broken`, `tire flat`, `dent`, `scratch` y `crack`. La clase desconocida
usa el filtro por defecto. Este filtro reduce candidatas enviadas a visión;
no debe confundirse con los umbrales del tier final.

La segunda opinión del modelo puede confirmar, rechazar o quedar incierta.
Los consumidores posteriores respetan esa salida y no promocionan por su
cuenta un hallazgo para aumentar el presupuesto.

### Agente 2 · Calcular y aportar respaldo documental

Sus responsabilidades están integradas, con verificación de cierre propia:

- **Costes y cobertura, implementados:** `estimar_siniestro` valida contexto,
  clasifica hallazgos, llama a `estimar_coste` para los escenarios y calcula
  cobertura, franquicia, pérdida total e indemnización con reglas de código.
- **Composición RAG, integrada por #108:** `agente2()` conserva cifras/escenarios,
  rellena `normativa` y añade `diagnostico_rag` y `justificaciones`.
- **Equivalencias, integradas:** el módulo común del [ADR 0008][adr8] se usa
  al presupuestar sin reescribir los hallazgos originales.
- **Justificación con LLM, integrada:** [ADR 0009][adr9], #101/#103/#108 y citas
  completas por #113. El modelo recibe tema y extractos; el código comprueba
  citas y rechaza importes en texto libre. Sin autorización/pasajes no llama al LLM.

La herramienta externa `estimar_coste` aporta procedimientos, piezas, mano de
obra y totales. La lógica de cobertura reproduce el generador sintético de
siniestros de Plexus. No consulta a un LLM para decidir cuánto pagar.

La pérdida total se compara con el **subtotal sin IVA** y el valor venal.
Las reglas diferencian daños propios, cristal y tercero perjudicado; su detalle
pertenece a [#30](specs/30-costes-cobertura.md) y al código, que son la referencia
para los cálculos. La recuperación documental no sustituye esas reglas.

### Agente 3 · Explicar el resultado sin inventar importes

El [plan de #31](specs/31-informe-peritaje.md) define:

```text
generar_informe(agente1, agente2, hoy=None) -> str
comprobar_cifras(informe, agente2) -> list[float]
```

El generador integrado por #75 es determinista: cabecera y aviso, resumen, confirmados,
pendientes, detecciones fuera del coste, desglose, daños asociados, cobertura
y fuentes. No necesita una llamada de red para redactar las cifras.

El comprobador devuelve los importes en euros que no pertenecen a los campos
monetarios permitidos: claves `_eur`, importes de líneas y valores de `desglose`.
No debe aceptar `image_id`, kilómetros, años o probabilidades como dinero.
Una lista vacía significa que no encontró importes ajenos según ese control;
**no demuestra corrección jurídica, exhaustividad ni calidad de la percepción**.

La adaptación al [ADR 0008][adr8] y la representación de `justificaciones` del
[ADR 0009][adr9] están integradas. Agente 3 consume el texto guardado por Agente 2
sin llamar a otro LLM. El orquestador convierte el control de cifras en condición
de publicación. PDF e historial quedan fuera del alcance.

### Orquestación · Coordinar fases y preservar contratos

El experimento de #33 prueba ADK con OpenAI a través del conector LiteLLM.
La v1.7 aceptada de #34 usa Python directo: llamadas a las funciones existentes en
orden fijo y estado propio, pequeño y aislado por ejecución. El cambio del
18 de noviembre responde a riesgo y plazo; el smoke de ADK no llegó a ejecutarse
y no se atribuye a una incompatibilidad observada. No añade un
modelo coordinador que pueda reescribir cifras o saltarse la verificación.

La fase A termina esperando al usuario. La fase B consume la salida original
de Agente 1 y el contexto validado, llama a `agente2()`, genera Markdown y lo
comprueba. La demo de documentos está integrada; el despliegue conjunto y el recorrido con detector real siguen pendientes. ADK queda como experimento #33/#52, fuera de las dependencias del producto.

## 06 · RAG: recuperación con fuentes

> [!NOTE]
> Este apartado resume el [plan v1.7 de #32][rag-spec], revisado e integrado por #80.
> PostgreSQL con pgvector y `diagnostico_rag` están aceptados en el [ADR 0006][adr6].
> #72 integra persistencia/indexado/búsqueda y #108, `agente2()` y diagnóstico. La revisión asistida del benchmark alcanza el mínimo 23/25, conservando sus límites. Las verificaciones de cierre y documentación de #32 no se sustituyen por ese resultado.

### Por qué conviven datos estructurados y documentos

Los CSV permiten calcular cobertura y costes del prototipo. Las pólizas completas
y los textos legales permiten mostrar al lector **qué pasaje respalda el tema
consultado**. Esa función documental es distinta de volver a calcular el importe.

La entrega de RAG implementa la opción A: recuperación de respaldo para
las conclusiones calculadas. La opción B —usar el contenido para advertencias
adicionales de exclusiones o plazos— es una evolución requerida posterior, con
plan propio; no se presenta como capacidad actual.

### Dos recorridos: preparar el corpus y consultar un caso

```mermaid
flowchart TB
    subgraph preparation["Preparación explícita · puede consumir API"]
        D["4 pólizas + 7 textos legales"] --> CH["Troceado con sección y procedencia"]
        CH --> E["Embeddings OpenAI · small / large"]
        E --> PG[("PostgreSQL + pgvector · generación validada")]
    end
    subgraph query["Consulta del caso · integrada por #108"]
        CT["Contexto y escenarios calculados"] --> Q["Temas aplicables por reglas"]
        Q --> QE["Embedding de pregunta"]
        QE --> F["Filtro por póliza + búsqueda coseno"]
        PG --> F
        F --> S["Pasajes literales + fuentes"]
        S --> DG["Normativa + diagnóstico por tema"]
    end
    classDef storage fill:#eeecff,stroke:#7666ba,color:#352b62
    classDef integrated fill:#e8f7f1,stroke:#19836b,color:#153b35
    classDef proposal fill:#fff5df,stroke:#b7791f,color:#694610
    class PG storage
    class D,CH,E,QE,F,S integrated
    class CT,Q,DG integrated
```

El indexado integrado trocea pólizas por sección y legislación por artículo; los bloques
largos se dividen en ventanas. Cada generación identifica corpus, troceado,
modelo y dimensiones. Una generación incompleta no sustituye la activa.

La frontera de búsqueda integrada es
`buscar_normativa(pregunta, k=4, poliza_id="") -> list[dict]`, con tres campos
no vacíos por resultado: `tema`, `extracto`, `fuente`.

| Contexto | Corpus elegible |
|---|---|
| Póliza reconocida | Esa póliza y legislación; nunca otras pólizas por similitud. |
| `poliza_id=""` | Solo legislación. Se usa en tercero perjudicado. |
| Póliza desconocida | Error de entrada explícito. |

El top-k devuelve candidatos ordenados; no garantiza pertinencia. El plan no
fija un umbral de relevancia sin calibración ni inicia indexado al consultar.
El arranque tampoco debe generar embeddings ni lanzar evaluaciones de pago.

### Qué significa que falten fuentes

`diagnostico_rag` es una ampliación aceptada del JSON de Agente 2 (ADR 0006). Conserva
el estado global y una lista de consultas con `tema`, estado, fuentes e incidencias.
Cada incidencia tiene `codigo`, `etapa`, `mensaje` y `reintentable`.

| Estado global | Condición | Tratamiento en el informe |
|---|---|---|
| `recuperadas` | Todas las consultas aplicables recuperaron fragmentos. | Citas presentes; sin aviso preliminar por ausencia de fuentes. No se etiqueta como «verificado». |
| `parcial` | Algunas tienen fuentes y otras no o fallan. | Conservar citas válidas, mostrar aviso preliminar y motivos de los temas sin fuentes. |
| `sin_resultados` | Consultas ejecutadas correctamente, todas sin fragmentos. | Aviso preliminar y ausencia de fuentes explicada. |
| `error` | Ninguna tiene fuentes y al menos una consulta falla. | Aviso preliminar con causas; no ocultar el fallo como resultado vacío válido. |
| `no_aplica` | No hay temas que consultar. | Sin aviso de fallo; una lista vacía aquí es válida. |

Texto de referencia acordado entre los planes #32 y #31:

> Informe preliminar: no se han recuperado fuentes suficientes para respaldar
> las conclusiones indicadas sobre cobertura e indemnización. Estas conclusiones
> requieren revisión.

La [v2.1 de #31](specs/31-informe-peritaje.md) incorpora AC-014 y AC-015 para
consumir ese contrato, cuya aceptación ya está registrada en #56/#67. El lector ve tema y
mensaje, no códigos internos de infraestructura. Los errores de costes, contratos
o programación inesperados no se convertirán en un informe preliminar válido.

## 07 · Ejecución y despliegue

### Servicios y arranque disponibles

React/Vite y Bun/Hono sirven explorador y pestaña. Hono monta imágenes,
instancias, catálogos y peritajes; transporta las operaciones de peritaje al
servicio Python. El cliente del explorador requiere `DATABASE_URL`.
[`schema.sql`](app/bd/schema.sql) contiene tablas relacionales; el schema RAG
mantiene fragmentos y vectores separados en la misma PostgreSQL.

La [guía de peritaje](app/docs/peritaje-ui.md) documenta el arranque en terminales
separadas, `just orquestador-setup` y `PERITAJE_DETECTION_SOURCE=export just orquestador`.
El servicio escucha por defecto en `127.0.0.1:8004`; Hono admite `ORQUESTADOR_URL`.
La vía API del detector usa `ML_API_URL`, por defecto `http://127.0.0.1:8001`.
Clave/modelo y autorizaciones de gasto se configuran en servidor; no hay llamadas
RAG de pago habilitadas por el mero arranque.

Existen dos Compose: [`compose.yaml`](compose.yaml) para PostgreSQL/pgvector
con volumen persistente, y [ML](app/docker/ml-api/docker-compose.yml), con su
[extensión GPU](app/docker/ml-api/docker-compose.gpu.yml). **No existe todavía
un Compose que despliegue conjuntamente web/backend, orquestador, ML y PostgreSQL.**

### Servicios conectados y despliegue conjunto pendiente

```mermaid
flowchart LR
    U["Navegador"] --> W["Web y Bun/Hono"]
    W --> O["Orquestador Python · servicio local"]
    W --> P[("PostgreSQL y pgvector · Compose raíz")]
    O --> P
    E["Documentos exportados y originales locales"] --> O
    O -. "Modo API; verificación pendiente" .-> M["ML · Compose separado"]
    O --> AI["OpenAI · visión, embeddings y justificación autorizados"]
    DATA["Paquete Plexus local"] --> O
    V["Volumen persistente"] --- P
    TMP["Temporales por caso"] --- O
```

| Recurso | Persistencia y preparación |
|---|---|
| Dataset del explorador | Externo, descarga/carga explícitas; no se versionan imágenes. |
| Fragmentos y vectores RAG | Schema PostgreSQL y volumen persistente; indexado explícito. |
| Estado, recortes y Markdown del caso | Efímeros. Descarte/TTL/apagado ordenado comprobados; limpieza tras caída abrupta pendiente. |
| Catálogos, reglas y textos Plexus | Paquete local; debe estar disponible en las rutas configuradas. |
| Pesos/caché ML | Externos; necesarios para la vía API, no para el modo de documentos. |
| Claves | Entorno local del servidor, fuera del navegador y de Git. |

AC-013 de #34 exige aún preparación, salud y reinicio del conjunto desde entorno
limpio, con perfil/máquina identificados. El arranque local de la demo no acredita
ese criterio ni la portabilidad de todos los servicios.

## 08 · Estados, errores y degradación

### Ciclo de vida integrado

```mermaid
stateDiagram-v2
    [*] --> analizando: Imagen válida
    analizando --> esperando_datos: Agente 1 termina
    esperando_datos --> esperando_datos: Contexto inválido, conservar análisis
    esperando_datos --> generando_informe: Confirmación y contexto válidos
    generando_informe --> completada: Informe y cifras coherentes
    analizando --> error: Fallo técnico
    generando_informe --> error: Fallo fatal o cifras inconsistentes
    completada --> [*]: Descartar o caducar
    error --> [*]: Descartar o caducar
    esperando_datos --> [*]: Descartar o caducar
```

| Condición | Tratamiento | Frontera responsable |
|---|---|---|
| Entrada no válida | Rechazo antes de visión; el modo exportado exige documento y original asociados. | Web y orquestador |
| Detector o visión no disponibles | Error de etapa, sin cambiar de modo ni sustituir el resultado por uno vacío. | Proveedor → orquestador |
| Hallazgo dudoso, rechazado o sin regla | Pendiente o fuera del coste, con motivo. | Agente 1 y costes |
| Contexto inválido | Error recuperable y conservación del análisis. | Contexto → costes |
| Fuentes ausentes/parciales/fallo RAG | Diagnóstico por tema, citas válidas conservadas y aviso preliminar. | RAG → informe |
| Importes ajenos | Error de verificación; no se publica ni descarga informe final. | Orquestador y Agente 3 |
| Doble envío o polling | Claves de idempotencia; GET no ejecuta etapas. | Hono → Workflow |
| Caso perdido/caducado | No disponible; no se reenvía automáticamente ni se promete restauración. | Estado efímero |
| Liberar casos | Descarta retenidos y conserva llamadas activas. | Workflow |

La API montada incluye `/api/catalogos` y `/api/peritajes`: catálogo, inicio,
consulta, generación, descarga y descarte. Los errores llevan código, etapa,
mensaje y posibilidad de reintento. Un `202` no garantiza que el procesamiento
posterior termine bien: el estado refleja el resultado. Una incidencia RAG puede
producir un informe completado con aviso; una incoherencia monetaria lo impide.

## 09 · Datos, privacidad y límites de confianza

| Activo | Procedencia | Qué se puede afirmar |
|---|---|---|
| Imágenes y anotaciones | CarDD, usado en PIIA1 y pruebas de Agente 1 | Son datos de evaluación, no un historial real de una aseguradora. |
| Vehículos, piezas, tarifas, reglas y pólizas | Paquete sintético de Plexus | Permiten cálculo reproducible del prototipo; no acreditan precios comerciales. |
| Legislación | Textos reales incluidos en el paquete | Se usa el snapshot recibido, sin verificar vigencia jurídica en cada ejecución. |
| Respuesta de visión | Modelo OpenAI sobre la imagen | Puede equivocarse; tier, rechazo e incertidumbre deben conservarse. |
| Pasajes recuperados | Corpus indexado | Acreditan procedencia y recuperación, no interpretación jurídica automática. |

La fotografía y sus recortes se envían a OpenAI al usar visión. Los embeddings
envían fragmentos del corpus y preguntas al proveedor cuando hay autorización.
Los CSV de costes se procesan localmente. Esto describe fronteras de datos;
no atribuye al prototipo una auditoría de privacidad ni una garantía de producción.

Las fotos, pesos, dumps de bases de datos, claves y paquete privado permanecen
fuera del repositorio. Los ejemplos JSON versionados no incluyen las fotos.
La vista web omite rutas internas; el servidor asigna identificadores y nombres
de archivos. El Markdown se renderiza con HTML crudo deshabilitado, según #34.
Las pruebas de UI y servicio de #117 cubren estas protecciones sin sustituir
la verificación global pendiente de la pestaña.

## 10 · Evidencia, evaluación y reproducibilidad

No hay una única cifra que demuestre la calidad del sistema completo. Cada
frontera necesita su verificación, y la integración aún tiene trabajo pendiente.

| Nivel | Evidencia disponible o prevista | Límite de la afirmación |
|---|---|---|
| Contratos | Ejemplos JSON y pruebas por componente; [ADR 0002](docs/adr/0002-contrato-json-entre-agentes.md). | Coincidir en claves no demuestra calidad visual ni pericial. |
| Visión | [Lote real](app/agentes/ejemplos_contrato/agente1_real/README.md): 30 imágenes, 234 hallazgos, 94 `confirmed` y 140 `needs_review`. | Selección orientada a cubrir clases; no es una muestra representativa ni una evaluación global. |
| Costes | [#59][pr59] documenta tests y evaluación frente a siniestros sintéticos. | Reproduce el entorno sintético, no una tasación real. |
| ADK | [Prueba #33](app/agentes/orquestador/README.md): una tool real invocada una vez y `1233.55` conservado. | No prueba los tres agentes, RAG, web ni el flujo completo. |
| Recuperación | Benchmark de 25 preguntas, 16 de póliza y 9 legales: small/large 23/25 y referencia directa 16/16 en pólizas. | Revisión asistida; benchmark conocido, sin garantía de generalización. Cierre global de #32 pendiente. |
| Informe | [#31](specs/31-informe-peritaje.md), #75 y sus ampliaciones integran Markdown, equivalencias, justificaciones y comprobación monetaria. | Las pruebas por componente y el cableado de #117 no sustituyen la muestra web completa. |
| Integración | [#34][orq-spec] prevé 3–5 casos reales del recorrido web; [#46][i46] la evaluación global. | No se han ejecutado como parte de esta documentación. |

### Qué acreditó exactamente ADK

La segunda tentativa real utilizó ADK 2.12.0 y LiteLLM 1.106.0, con
`gpt-6.1-sol`, effort `high`, mediante el bridge Responses. La tool se ejecutó
una vez y devolvió el importe intacto. El proceso original terminó con código
1 porque el comparador no admitía el envoltorio `{"result": "...JSON..."}`.

Se conservó esa captura y se corrigió el comparador; su revalidación local
pasó junto a 17 pruebas deterministas. **No hubo una tercera ejecución real
del CLI corregido.** La evidencia y los límites están en
[`evidencia-33-intento-2.json`](app/agentes/orquestador/evidencia-33-intento-2.json).
Este resultado habilita estudiar la integración; no acepta por sí solo ADR 0007.

### Calidad medida del RAG

El [registro del benchmark](https://github.com/lvckss/piia2-26/issues/32#issuecomment-7196320140)
compara small (1.536 dimensiones) y large (3.072) sobre el mismo corpus, protocolo
y `k=4`: **23/25 suficientes y 25/25 hit@4 en ambos**, con fallos 24 y 25.
La referencia directa obtiene 16/16 en pólizas; las nueve legales no le aplican.
Se selecciona small por coste en el empate de calidad.

La revisión fue asistida por Codex con criterio aceptado por Lucas; no es una
lectura humana independiente de todas las preguntas. Recuperar la fuente no
basta si faltan pasajes suficientes. Los tiempos de consulta guardados no incluyen
la llamada de embeddings; los tiempos/tokens/costes de indexado están en
[evidencia de indexado](docs/evidencias/32-indexado.md). Los datos y juicios se
conservan localmente, fuera de Git; su reproducción exige esas copias.

La [evaluación de punta a punta](docs/evidencias/46-evaluacion-punta-a-punta.md)
y las [limitaciones](docs/limitaciones.md) describen la ejecución definitiva y
su muestra. No acreditan automáticamente AC-014 de la pestaña: siguen faltando
3–5 informes web identificados y leídos con toda su configuración.

## 11 · Decisiones y trazabilidad

### Decisiones aceptadas e integradas

| ADR | Decisión que documenta | Consecuencia en esta arquitectura |
|---|---|---|
| [0002 · Contrato JSON](docs/adr/0002-contrato-json-entre-agentes.md) · **Aceptado** | Hallazgos completos, confianza y dos escenarios. | Los agentes conservan el contrato; no desaparecen dudas ni se recalculan tiers. |
| [0003 · OpenAI](docs/adr/0003-proveedor-openai-clave-empresa.md) · **Aceptado** | Proveedor y clave de la empresa. | Visión usa ese proveedor; configuración y secretos quedan fuera de Git. |
| [0004 · Herramienta de costes](docs/adr/0004-herramienta-costes-datos-empresa.md) · **Aceptado** | Tool y datos recibidos de Plexus. | Cálculo determinista y datos sintéticos; el RAG no inventa procedimientos ni precios. |
| [0005 · Filtro previo](docs/adr/0005-filtro-previo-detecciones-por-clase.md) · **Aceptado** | Selección de candidatas antes de visión. | La orquestación entrega las detecciones y Agente 1 aplica su filtro. |
| [0008 · Equivalencias de reglas de coste][adr8] · **Aceptado** | Reutilizar reglas existentes mediante tabla y módulo comunes, sin modificar el hallazgo. | Módulo común, Agente 1, costes e informe integrados (#94/#95/#105); los hallazgos originales se preservan. |
| [0009 · Justificación con LLM][adr9] · **Aceptado** | Tema y pasajes como única entrada; citas comprobadas y texto sin importes. | Plan #98 y código #101/#103/#108 integrados; Agente 3 consume texto guardado sin llamar al modelo. |

### Categoría, RAG y orquestación aceptados

| Decisión | Estado y efecto |
|---|---|
| [ADR 0001 · Categoría de vehículo][adr1] / [#29][pr29] | **Aceptado** y registrado por #68; implementación #69 integrada. `desconocido` sin referencia; confirmación/procedencia en #34 y aviso del informe en #31. |
| [ADR 0006 · RAG y diagnóstico][adr6] / [#56][pr56] | **Aceptado** e integrado, aceptación registrada por #67. Persistencia vectorial y ampliación del contrato con diagnóstico; persistencia/búsqueda por #72, composición por #108 y benchmark asistido 23/25 registrado; cierre de #32 pendiente. |
| [ADR 0007 · Python directo y web efímera][adr7] / [#60][pr60] | **Aceptado** e integrado por #60; implementación web por #117. Python directo por riesgo y plazo; frontera HTTP y ciclo de vida temporal conservados. |

Este documento corresponde a [#38][i38], **NO_ADR_REQUIRED**: reúne y explica
evidencia y propuestas sin introducir ni aceptar una decisión nueva. El
[registro de ADRs](docs/adr/README.md) conserva la autoridad sobre sus estados.

### Specs y componentes que las soportan

| Spec | Componentes y frontera verificable |
|---|---|
| [Interpretación de daños](specs/interpretacion-danos-imagen.md) y [confianza](specs/agente-confianza-hallazgos.md) | API ML → Agente 1: detecciones, recortes, hallazgos y tiers. |
| [Evaluación y trazabilidad](specs/evaluacion-trazabilidad.md) | Export y evaluador PIIA1; IDs de imagen/hallazgo y evidencia de los lotes. |
| [Categoría #28](specs/28-categoria-vehiculo.md) | Consulta visual de Agente 1 → `vehiculo`; resolución en #34 y aviso en #31. |
| [Costes #30](specs/30-costes-cobertura.md) | Contexto y hallazgos → tool Plexus → ambos escenarios e indemnización. |
| [RAG #32](specs/32-rag-normativa.md) e [informe #31](specs/31-informe-peritaje.md) | Recuperación → citas y diagnóstico → Markdown y comprobación monetaria. |
| [Orquestación #34][orq-spec] | Plan/ADR aceptados; dos fases, HTTP, procedencia y descarga integrados. Compose del conjunto y verificación completa pendientes. |

### Lecturas anteriores y cómo se relacionan

La [arquitectura inicial](https://github.com/lvckss/piia2-26/blob/8a38e02310f8cb3b5e2994684715fe34dfee4613/entregas/cu-19-interpretacion-danos/specs/piia2-arquitectura-multiagente.md) explica el
origen del reparto y los contratos. Las guías de
[costes](https://github.com/lvckss/piia2-26/blob/8a38e02310f8cb3b5e2994684715fe34dfee4613/entregas/cu-19-interpretacion-danos/specs/agente2-costes-cobertura-guia.md),
[RAG](https://github.com/lvckss/piia2-26/blob/8a38e02310f8cb3b5e2994684715fe34dfee4613/entregas/cu-19-interpretacion-danos/specs/agente2-rag-normativa-guia.md),
[informe](https://github.com/lvckss/piia2-26/blob/8a38e02310f8cb3b5e2994684715fe34dfee4613/entregas/cu-19-interpretacion-danos/specs/agente3-informe-guia.md) y
[ADK](https://github.com/lvckss/piia2-26/blob/8a38e02310f8cb3b5e2994684715fe34dfee4613/entregas/cu-19-interpretacion-danos/specs/integracion-adk-guia.md) contienen referencias y ejemplos de desarrollo.
Su código ilustrativo no equivale a implementación integrada.

El [README del caso](README.md) describe la demo web integrada, los resultados y
las limitaciones actuales. El recorrido con imagen nueva sigue registrado en
[#34][scope34] y [#60][orq-spec], sin acreditarse por la demo exportada.

## 12 · Verificación pendiente y mapa del repositorio

| Pendiente | Evidencia que falta |
|---|---|
| Cierre RAG #32 | Evaluador/referencia y entorno del componente verificados en el perfil de la [evidencia de cierre](docs/evidencias/32-cierre-verificacion.md). Aceptación final e integración humanas pendientes; no falta subir de 23 a 24/25. |
| Compose del conjunto #34 AC-013 | Servicios, preparación, salud y reinicio verificados desde entorno limpio. |
| Muestra web #34 AC-014 | 3–5 imágenes identificadas e informes leídos, configuración, cifras, advertencias y uso disponible. |
| Imagen nueva y detector real | Recorrido independiente del modo exportado, con componentes/versiones identificados. |
| Limpieza tras caída #34 AC-012 | La [prueba sintética](docs/evidencias/34-revision-pendientes.md) conserva dos temporales huérfanos. Falta su retirada al reiniciar; descarte/apagado ordenado no resuelven ese caso. |
| RAG autorizado en la web | Integración final del recorrido web; benchmark y pruebas de componentes no lo sustituyen. |

Los pendientes y límites se conservan sin rebajar AC ni presentar una ejecución
por componentes como recorrido web completo. La demo integrada puede usarse
con sus límites; las Issues y el Project conservan el estado operacional.

```text
cu-19-interpretacion-danos/
├── ARCHITECTURE.md
├── README.md
├── compose.yaml                    ← PostgreSQL y pgvector; no todo el sistema
├── justfile                        ← preparación y servicios locales
├── decisions/                      ← copias ADR 0001–0009
├── docs/adr/                       ← registro canónico de decisiones
├── docs/architecture/              ← SVG históricos, con su corte indicado
├── docs/evidencias/                ← resultados y protocolos
├── docs/limitaciones.md
├── specs/                          ← planes con IDs y verificaciones
├── scripts/                        ← preparación y comprobación de entrega
└── app/
    ├── agentes/
    │   ├── comun/                  ← equivalencias
    │   ├── agente_multimodal/      ← Agente 1 y categoría
    │   ├── agente_recuperacion/    ← costes, RAG, agente2 y justificación
    │   ├── agente_redactor/        ← Markdown y comprobar_cifras
    │   ├── ejemplos_contrato/      ← fronteras JSON y salidas guardadas
    │   └── orquestador/            ← servicio Python; experimento ADK separado
    ├── frontend/                  ← explorador y Peritaje
    ├── server/                    ← Hono y proxy de peritajes
    ├── docs/peritaje-ui.md         ← arranque, configuración y límites
    ├── ml/                        ← pipeline/API ML
    ├── bd/                        ← schema, datos locales y exportaciones
    └── docker/ml-api/             ← Compose ML independiente
```

**Para seguir una cifra:** [JSON de ejemplo](app/agentes/ejemplos_contrato/agente2_salida.json)
→ [`estimar_siniestro`](app/agentes/agente_recuperacion/costes_y_cobertura.py)
→ [plan del informe](specs/31-informe-peritaje.md)
→ [verificación y publicación del orquestador](app/agentes/orquestador/pipeline.py).

**Para seguir una duda:** [`decidir_tier`](app/agentes/agente_multimodal/confianza.py)
→ [hallazgo](app/agentes/ejemplos_contrato/agente1_salida.json)
→ [clasificación económica](app/agentes/agente_recuperacion/costes_y_cobertura.py)
→ [secciones de pendientes y fuera del coste](specs/31-informe-peritaje.md).

**Para seguir una fuente:** [corpus y filtro del RAG][rag-spec]
→ [diagnóstico contractual aceptado][adr6]
→ [AC-014/015 del informe](specs/31-informe-peritaje.md).

---

<p align="center"><strong>CU-19 · Interpretar con contexto · Calcular con reglas · Explicar con fuentes</strong><br>Documento de arquitectura del snapshot · Issue #38</p>

[i28]: https://github.com/lvckss/piia2-26/issues/28
[i38]: https://github.com/lvckss/piia2-26/issues/38
[i46]: https://github.com/lvckss/piia2-26/issues/46
[pr29]: https://github.com/lvckss/piia2-26/pull/29
[pr52]: https://github.com/lvckss/piia2-26/pull/52
[pr56]: https://github.com/lvckss/piia2-26/pull/56
[pr58]: https://github.com/lvckss/piia2-26/pull/58
[pr59]: https://github.com/lvckss/piia2-26/pull/59
[pr60]: https://github.com/lvckss/piia2-26/pull/60
[pr75]: https://github.com/lvckss/piia2-26/pull/75
[rag-spec]: https://github.com/lvckss/piia2-26/blob/main/entregas/cu-19-interpretacion-danos/specs/32-rag-normativa.md
[orq-spec]: specs/34-orquestacion-web.md
[adr1]: https://github.com/lvckss/piia2-26/blob/8a38e02310f8cb3b5e2994684715fe34dfee4613/entregas/cu-19-interpretacion-danos/docs/adr/0001-categoria-vehiculo-contrato-agente1.md
[adr6]: https://github.com/lvckss/piia2-26/blob/8a38e02310f8cb3b5e2994684715fe34dfee4613/entregas/cu-19-interpretacion-danos/docs/adr/0006-rag-postgresql-estado-recuperacion.md
[adr7]: docs/adr/0007-orquestacion-adk-web-efimera.md
[scope34]: https://github.com/lvckss/piia2-26/issues/34#issuecomment-6426795027
[regla-vehiculo]: https://github.com/lvckss/piia2-26/issues/34#issuecomment-6774799685
[confirmacion-vehiculo]: https://github.com/lvckss/piia2-26/issues/34#issuecomment-6802366608
[pr72]: https://github.com/lvckss/piia2-26/pull/72
[adr8]: https://github.com/lvckss/piia2-26/blob/main/entregas/cu-19-interpretacion-danos/docs/adr/0008-equivalencias-reglas-coste.md
[adr9]: https://github.com/lvckss/piia2-26/blob/main/entregas/cu-19-interpretacion-danos/docs/adr/0009-justificacion-llm-normativa.md
[aceptacion-vehiculo]: https://github.com/lvckss/piia2-26/pull/60#issuecomment-6924027132
