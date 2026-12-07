# Verificación de cierre RAG · 7 de diciembre de 2026

Plan: [Spec 32 v1.7](../../specs/32-rag-normativa.md), AC-009/014 y
AC-013 en el perfil comprobado. Continuación correctora desde `main` `180bec7`, registrada en
[#32](https://github.com/lvckss/piia2-26/issues/32#issuecomment-7480502926).
REUSE_ADR: ADR 0006 Aceptado; no cambia el buscador productivo, corpus ni protocolo.

## Evaluador y referencia directa

`evaluar_rag.py` y `probar_evaluacion_rag.py` están en
`app/agentes/agente_recuperacion/`. Red observado: cuatro tests importables,
seis aserciones fallidas por resolución de producto vacía, referencia vacía,
evaluador sin filas y juicios inválidos no rechazados. Green: cuatro tests OK;
tras añadir la regresión del quinto puesto, **5/5 OK**. No se reconstruye TDD de
la recuperación o la evaluación histórica.

```sh
python3 app/agentes/agente_recuperacion/probar_evaluacion_rag.py -v
python3 app/agentes/agente_recuperacion/evaluar_rag.py \
  --evidence .cache-rag/revision-humana-2026-11-26 \
  --package /ruta/piia2_paquete_datos \
  --output .cache-rag/revision-humana-2026-11-26/replay.json
```

El replay valida los hashes, modelo/dimensiones, protocolo y k; coteja texto,
fuente e ID de cada pasaje con el corpus. El buscador inyectado recibe solo
pregunta, k y póliza, sin gold. Se conservan 66 filas: 25 por modelo y 16 de
referencia directa, con fuentes, IDs, hit, suficiencia registrada y motivo.

| Estrategia | Pólizas | Legales | Total suficiente | hit@4 |
|---|---:|---:|---:|---:|
| small | 16/16 | 7/9 | 23/25 | 25/25 |
| large | 16/16 | 7/9 | 23/25 | 25/25 |
| Referencia directa | 16/16 | No aplica | 16/16 | 16/16 |

Se reproduce la selección de small por coste en el empate. La referencia
recalculada conserva las fuentes del registro y coste API cero. Su tiempo
incluye recuperación directa y puntuación local; no es una nueva medición de
latencia del buscador vectorial. Los juicios son los asistidos del
[26-nov](https://github.com/lvckss/piia2-26/issues/32#issuecomment-7196320140),
no juicios nuevos ni revisión humana independiente. Cero llamadas a proveedores.

Los datos siguen fuera de Git. Para repetir hacen falta las tres copias locales
indicadas en el [README](../../app/agentes/agente_recuperacion/README.md#evaluación-y-reproducción-offline)
y el mismo paquete; sin ellas no se afirma reproducibilidad desde un clone vacío.

## PostgreSQL aislada: indexado, consulta y recreación

Entorno: Linux, Python 3.12.4, Docker 29.10.0, PostgreSQL 18.6 y pgvector 0.8.7;
imagen fijada en el Compose del caso. Auxiliar local `check_compose.py` ejecutado
con `.venv-rag/bin/python`, sin claves/modelos ni cambios en la base del equipo.

Pasos realmente ejecutados:

1. Abrir la base existente con `default_transaction_read_only=on`, comprobar el
   modo y leer sus 1.981 vectores small guardados y generaciones activas.
2. Crear proyecto `cu19-close32-948b9599`, contraseña temporal y puerto dinámico,
   usando `docker compose --project-name … --env-file … --file compose.yaml up -d --wait postgres`.
   La nueva base no tenía schema RAG.
3. Cargar el corpus original con `load_corpus`, indexarlo mediante `IndexStore`
   y cliente que solo lee vectores guardados: 11 documentos y 2.032 fragmentos,
   62 lecturas locales de lotes, **cero peticiones de proveedor**. Repetir indexado
   con `embedder=None`: cero llamadas y cero vectores adicionales.
4. Consultar la primera pregunta real con su vector guardado y filtro de póliza:
   resultados idénticos al snapshot, comparando tema, extracto y fuente.
5. `up -d --force-recreate --wait postgres`: ID de contenedor nuevo, mismo volumen.
   Consulta idéntica y 2.032 asociaciones persistentes después de recrear.
6. `down --volumes --remove-orphans` sobre ese proyecto exclusivamente. Base del
   equipo consultada otra vez en solo lectura: mismas generaciones activas.

Corpus SHA-256:
`f493d6494e41c24c43b127a37e1930d6e19e4fd0426520b190be7f129189cb5c`.
Los vectores de consulta son los conservados en la revisión del 26-nov.

Esta primera comprobación leía el paquete desde el anfitrión y no acreditaba
el montaje documental. La comprobación complementaria siguiente cierra ese gap.

## Componente Python y montajes de lectura: comprobación complementaria

El comprobador entregado en
[`probar_entorno_compose.py`](../../app/agentes/agente_recuperacion/probar_entorno_compose.py)
crea un override temporal del mismo Compose con un proceso Python que ejecuta
los módulos RAG reales. El destino PostgreSQL empieza sin schema RAG; código,
dependencias, vocabulario preparado y `docs/`/`data/` del paquete se montan en
solo lectura. Los subdirectorios se resuelven antes de montar para admitir los
enlaces del paquete local hacia `datos/`. No modifica el Compose de producto.

Desde la carpeta del caso, después de `just rag-setup`, con el índice original
preparado en `DATABASE_URL`, paquete y vectores de consulta de la revisión:

```sh
.venv-rag/bin/python app/agentes/agente_recuperacion/probar_entorno_compose.py \
  --execute --package /ruta/piia2_paquete_datos \
  --evidence .cache-rag/revision-humana-2026-11-26 \
  --output .cache-rag/revision-humana-2026-11-26/compose-check.json
```

`--execute` autoriza únicamente el proyecto Docker temporal. Sin él no crea
recursos. El comprobador no recibe clave de OpenAI en el contenedor y usa
vectores ya guardados; la base original solo se abre en modo de lectura.

Resultado del proyecto `cu19-close32-c1524293`:

| Comprobación | Resultado |
|---|---|
| Perfil | Linux; anfitrión Python 3.12.4; contenedor Python 3.12.16; PostgreSQL 18.6 / pgvector 0.8.7. |
| Imagen Python observada | `python:3.12-slim`, digest `sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016`. |
| Montajes | `/package/docs` y `/package/data` verificados `ro` en `/proc/mounts`, antes y después de recrear. |
| Preparación e indexado explícitos | 11 documentos y 2.032 fragmentos desde el paquete montado; 1.981 vectores small reutilizados. Arranque de PostgreSQL sin índice previo; no indexado implícito. |
| Consulta | Primera pregunta real y su vector guardado; tema, extracto y fuente idénticos al snapshot. |
| Idempotencia | Segundo indexado con `embedder=None`: cero llamadas y cero vectores adicionales. |
| Recreación y persistencia | ID de contenedor PostgreSQL distinto, volumen conservado; consulta idéntica y 2.032 fragmentos. |
| Proveedor y origen | Cero llamadas nuevas; generaciones activas de la base original sin cambios. |
| Limpieza | Contenedores, red y volumen exclusivos de la prueba eliminados; temporales locales retirados. |

Esto acredita la parte propia de AC-013: preparación, montaje de lectura,
configuración por entorno, consulta y persistencia del componente en el perfil
identificado. Requiere las dependencias y vectores originales preparados; no
prueba una generación nueva de embeddings ni sustituye el despliegue global de
#34. Windows/macOS no se ejecutaron en esta comprobación Linux.

La revisión/aceptación e integración humanas de esta continuación siguen
pendientes antes de declarar la DoD final. Los checks técnicos anteriores no
constituyen por sí solos aprobación ni integración de la PR.
