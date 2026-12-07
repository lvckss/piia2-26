# Revisión de pendientes web · 7 de diciembre de 2026

Solicitud de Lucas; plan [Spec 34 v1.7](../../specs/34-orquestacion-web.md) y
complementos UI de la Issue. Snapshot revisado: `main` `180bec7`.
No se cambia código del recorrido, alcance ni DoD. La demo de #117 conserva
la aprobación, integración y validación general de Lucas ya registradas.

Las [limitaciones](../limitaciones.md), integradas por #120/#122, ya documentan
los cinco pendientes. Esas limitaciones permiten describir la entrega con
exactitud; no acreditan que los AC incompletos estén satisfechos.

| Pendiente | Resultado de esta revisión |
|---|---|
| AC-013: Compose del conjunto | Sigue pendiente. El Compose raíz solo tiene PostgreSQL; ML tiene otro Compose. |
| AC-014: 3–5 informes web identificados y leídos | Sigue pendiente. La tabla parcial de #34 identifica 001422, 001248, 002859 y 003806, con límites distintos. No constituye esa muestra. La revisión de informes CLI de #46/#97 tampoco la sustituye. |
| Imagen nueva y detector real | Sigue pendiente; la demo usa documentos exportados, sin ejecutar SAM3. |
| AC-012: limpieza tras caída abrupta | Comprobación sintética nueva: los temporales huérfanos permanecen tras reiniciar. No es únicamente una prueba sin registrar. |
| RAG real autorizado en la web | Sigue pendiente; benchmark y ensayos CLI no acreditan el recorrido web. |

## AC-012: comprobación de terminación abrupta

Con Python 3.12.4 y las dependencias del orquestador, se ejecutó el auxiliar
local `check_abrupt_cleanup.py`, usando `Workflow` real y proveedores falsos:

1. Crear una imagen PNG blanca de 8×8 y un caso dentro de un `TemporaryDirectory`
   propio, sin tocar casos de la demo. El doble entrega detecciones vacías y
   devuelve el mismo `image_id` con categoría desconocida coherente.
2. Esperar al estado `esperando_datos`. El hijo termina con `os._exit(0)`, sin
   invocar `close()` ni el apagado ordenado.
3. En otro proceso, crear `Workflow(None, root=la_misma_ruta)`, ejecutar `cleanup()`
   y `close()`. El estado en memoria está vacío; los dos archivos del caso
   anterior (`imagen.png` y `deteccion.json`) permanecen.
4. El proceso de comprobación elimina su propio directorio temporal al terminar.

Resultado: **2 archivos antes, 2 después; limpieza de huérfanos no implementada**.
El constructor no descubre esos casos y `cleanup()` solo recorre `self.cases`;
consultar [`workflow.py`](../../app/agentes/orquestador/workflow.py).
Con raíz predeterminada se crea además otro directorio temporal, por lo que
no se recuperan los casos del proceso anterior. No se simularon llamadas GPT
ni se enviaron datos: imagen y salidas son sintéticas.

Siguiente trabajo necesario para ese AC: decidir y verificar cómo retirar
temporales propios abandonados al reiniciar, conservando datos persistentes y
casos activos. Esta revisión no implementa ni presupone esa política.

**Pendientes ya resueltos que no se vuelven a exigir:** revisión/integración de
#117, repetición de AC-019, descarte colectivo y validación manual general de la
demo. La [guía](../../app/docs/peritaje-ui.md) se actualiza para evitar presentar
otra vez el botón de descarte como sin comprobar. #34 conserva En curso.
