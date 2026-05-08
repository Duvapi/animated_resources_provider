# Workflow auxiliar de `resource handoff`

Este documento asume la lectura del repo como proveedor de recursos animados estilizados, con nombre planificado:

- `animated_resources_provider`

## Objetivo

Formalizar un workflow auxiliar para transferir un recurso completo a otro chat, agente o contexto de trabajo cuando no basta con compartir un archivo puntual.

Este workflow no nace de una necesidad intrínseca del pipeline de authoring de videos. Nace de una necesidad de continuidad operativa:

- preservar contexto técnico,
- compartir código completo de un recurso,
- permitir que otro entorno reconstruya el recurso sin explorar todo el repo,
- y reducir el riesgo de que una tarea quede bloqueada a mitad de camino.

## Qué es `resource handoff`

`Resource handoff` significa preparar un recurso como unidad portable de trabajo.

La salida típica no es un asset final para consumo en escenas, sino un bundle reproducible que incluye:

- assets fuente del recurso,
- escenas de authoring relevantes,
- módulos de consumo o comportamiento,
- documentación técnica específica,
- y dependencias compartidas mínimas necesarias para reconstruir el contexto.

## Qué no es

No debe confundirse con:

- `authoring`
  Diseñar o animar el recurso.

- `packaging`
  Exportar un artefacto consumible como `frames/` + `manifest.json`.

- `registration`
  Exponer ids canónicos en el registry.

- `consumption`
  Usar el recurso desde otra escena.

`Resource handoff` es un workflow auxiliar de transferencia de contexto, no una etapa principal del pipeline de animación.

## Cuándo conviene usarlo

Conviene cuando:

- el recurso ya tiene suficiente tamaño o complejidad como para perder contexto al moverlo,
- necesitas continuar trabajo en otro chat o agente,
- necesitas compartir una unidad técnica autocontenida,
- o quieres congelar un snapshot reproducible del recurso para revisión externa.

No conviene usarlo como reemplazo del packaging normal de assets animados.

## Forma del handoff

La forma más simple de handoff es un `.zip` generado desde una lista exhaustiva de archivos.

Esa lista funciona como un `manifest de portabilidad del recurso`.

Ese manifiesto debería responder:

- qué archivos forman parte del recurso,
- cuáles son obligatorios,
- cuáles pertenecen al recurso y cuáles son infraestructura compartida,
- qué script construye el bundle,
- y qué comando o punto de entrada permite reconstruir el trabajo.

Si el workflow se formaliza, conviene guardar esos manifiestos en una carpeta dedicada, por ejemplo:

- `resource_handoff/<recurso>/manifest.json`

Y conviene tener un builder genérico, por ejemplo:

- `python scripts/build_resource_handoff.py --resource <recurso>`
- o `python scripts/build_resource_handoff.py --manifest resource_handoff/<recurso>/manifest.json`

## Caso actual: `cigarrin`

Ejemplo real:

- [build_resource_handoff.py](../scripts/build_resource_handoff.py)
- [pack_cigarrin_bundle.py](../scripts/pack_cigarrin_bundle.py)
- [resource_handoff/cigarrin/manifest.json](../resource_handoff/cigarrin/manifest.json)

Ese script empaqueta una unidad portable del recurso `cigarrin` incluyendo:

- SVGs fuente en `assets/source/cigarrin/`,
- escenas de authoring en `authoring/base/`,
- módulos de `stickers/cigarrin/`,
- documentación técnica específica,
- y helper compartido mínimo para reconstrucción.

Importante:

- este bundle no representa el contrato normal de consumo del recurso,
- representa un contrato de transferencia técnica del recurso.

## Distinción entre manifiestos

En este repo conviene distinguir dos tipos de manifiesto:

### 1. Manifiesto de consumo animado

Ejemplo:

- [assets/stickers/animated/cono_1/manifest.json](../assets/stickers/animated/cono_1/manifest.json)

Describe cómo reproducir un asset por frames.

### 2. Manifiesto de portabilidad del recurso

Ejemplo actual implícito:

- [resource_handoff/cigarrin/manifest.json](../resource_handoff/cigarrin/manifest.json)

Describe cómo transferir y reconstruir el recurso completo.

## Recomendación operativa

Si este workflow se vuelve recurrente, conviene que cada recurso portable tenga:

- un manifiesto por recurso,
- una lista exhaustiva de archivos,
- una distinción explícita entre archivos propios e infraestructura compartida,
- y una nota breve sobre cómo reanudar trabajo con ese recurso fuera del repo principal.

Y a nivel repo:

- un builder genérico de handoff,
- y wrappers específicos sólo cuando haga falta mantener compatibilidad o atajos históricos.

No hace falta convertir cada recurso en subrepo físico para obtener ese beneficio.

## Estado actual

### Handoffs ya formalizados

Actualmente ya existe manifiesto de `resource handoff` para estos recursos:

- [resource_handoff/cigarrin/manifest.json](../resource_handoff/cigarrin/manifest.json)
- [resource_handoff/radar/manifest.json](../resource_handoff/radar/manifest.json)
- [resource_handoff/cono/manifest.json](../resource_handoff/cono/manifest.json)
- [resource_handoff/biela_manivela/manifest.json](../resource_handoff/biela_manivela/manifest.json)
- [resource_handoff/monticulo/manifest.json](../resource_handoff/monticulo/manifest.json)
- [resource_handoff/monticulo2/manifest.json](../resource_handoff/monticulo2/manifest.json)
- [resource_handoff/radar_avion/manifest.json](../resource_handoff/radar_avion/manifest.json)

Estos casos ya pueden generar bundles con:

- [build_resource_handoff.py](../scripts/build_resource_handoff.py)

### Pendientes o en revisión

Por ahora quedan fuera de la formalización automática los casos donde todavía conviene revisar mejor la frontera del recurso antes de congelar un manifiesto exhaustivo.

Hoy no hay un caso principal bloqueado en esa categoría. Si aparece un nuevo recurso compuesto o híbrido, conviene decidir explícitamente si su handoff será:

- `cerrado`
  incluye dependencias base mínimas para reconstrucción,

- o `abierto`
  incluye solo la capa propia del recurso y asume dependencias externas ya presentes.

## Criterio práctico

Si la pregunta es:

- `¿Cómo consumo esta animación?`

la respuesta suele ser:

- asset exportado,
- wrapper reusable,
- o SVG estabilizado.

Si la pregunta es:

- `¿Cómo le paso este recurso completo a otro contexto de trabajo para seguir desarrollándolo?`

la respuesta correcta es:

- `resource handoff`.

