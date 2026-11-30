# Agentes — PIIA2

Sistema multiagente que genera el informe de peritaje (costes, cobertura e
indemnización) a partir de la salida de detección de daños de PIIA-1
(`../ml/`) y de los datos del siniestro.

Diseño previo, contrato entre agentes y decisiones tomadas con la empresa:
[`../../docs/piia2-arquitectura-multiagente.md`](../../docs/piia2-arquitectura-multiagente.md).
Los contratos vigentes están en [`../../specs/`](../../specs/) y los
[ADR](../../docs/adr/README.md).

```text
agentes/
  agente_multimodal/     # Agente 1 — visión: ¿hay daño?, ¿qué pieza?, ¿qué severidad? (Lucía)
  agente_recuperacion/   # Agente 2 — costes y cobertura (Víctor) + RAG de normativa (Lucas)
  agente_redactor/       # Agente 3 — informe de peritaje en markdown (Víctor)
  comun/                 # Módulo común de equivalencias de reglas de coste (#88): tabla, `regla_efectiva` y pruebas
  informes_reales/       # 30 informes de las salidas reales del Agente 1 en línea de comandos (#84, Víctor)
  #   evaluar_informes.py: comprobaciones de la Parte 1 de la evaluación de punta a punta (#46)
  orquestador/           # integración de los tres agentes en Python directo (ADR 0007) y servicio de la web (#34, Lucas);
  #   conserva la prueba de viabilidad con Google ADK (#33)
  ejemplos_contrato/     # JSON de ejemplo del contrato entre agentes, con cifras reales
```

La documentación de cada pieza está en el `README.md` de su subcarpeta; el
arranque del servicio de la web, en la
[guía de la pestaña Peritaje](../docs/peritaje-ui.md). Las guías paso a paso
anteriores están en [`../../docs/guias/`](../../docs/guias/), organizadas por
contenido (no por persona): `agente2-costes-cobertura-guia.md`,
`agente2-rag-normativa-guia.md`, `agente3-informe-guia.md` e
`integracion-adk-guia.md`. Conservan ejemplos de versiones previas. El reparto y
el plan por hitos, en `piia2-arquitectura-multiagente.md`.

## Paquete de datos de la empresa

La empresa entregó `piia2_paquete_datos.zip` (herramienta de costes, catálogo
de piezas y reglas, pólizas, legislación y preguntas de evaluación). Se
extrae en la raíz del repo como `piia2_paquete_datos/`. Está en
`.gitignore`: **cada miembro lo extrae en su copia, no se sube a git**.

## Problemas conocidos

**`TypeError: Decompressor.decompress() got an unexpected keyword argument
'output_buffer_limit'`** al llamar a la API de OpenAI. No es de la clave ni de
nuestro código: en algunas instalaciones de Anaconda el paquete `brotli` es en
realidad `brotlipy` (antiguo), que no entiende lo que le pide la librería HTTP
del SDK de OpenAI al leer respuestas comprimidas con `br`. Soluciones, de
menos a más invasiva:

1. **Crear el cliente sin pedir brotli** (lo hace ya `crear_cliente_openai()` en
   `agente_multimodal/agente1.py`; usadlo, o en vuestro propio código):
   `OpenAI(default_headers={"Accept-Encoding": "gzip, deflate"})`.
2. Usar un entorno virtual limpio (`python -m venv .venv`) en vez del Anaconda base.
3. Actualizar la librería de brotli: `pip install -U brotlicffi`.

## Reglas comunes

- La API Key de OpenAI va solo en la variable de entorno `OPENAI_API_KEY`;
  nunca en el repo ni en el chat. El id del modelo, en `OPENAI_MODEL`.
- Nadie hace commits directos en `main`: rama + PR que mergea el equipo.
- Cada agente se prueba aislado con `ejemplos_contrato/`, sin esperar a los
  otros dos.
