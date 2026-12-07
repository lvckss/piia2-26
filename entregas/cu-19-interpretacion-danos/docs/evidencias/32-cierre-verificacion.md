# Verificación de cierre RAG · 7 de diciembre de 2026

Plan: [Spec 32 v1.7](../../specs/32-rag-normativa.md), AC-009/014 y
parte de AC-013. Continuación correctora desde `main` `180bec7`, registrada en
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

**Límite de AC-013:** destino PostgreSQL limpio y persistencia/consulta acreditados
para small con vectores reales reutilizados. El paquete se leyó desde el
anfitrión: no se comprobó el montaje documental de lectura dentro de un servicio
RAG contenedorizado ni una instalación de todos los servicios desde cero. El
Compose global sigue en #34. La aceptación final y esta parte restante del
entorno impiden declarar toda la DoD de #32 satisfecha.
