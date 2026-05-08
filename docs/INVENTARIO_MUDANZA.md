# Inventario para mudanza física de carpetas

## Objetivo

Preparar una futura reorganización física del repo sin mezclar todavía:

- authoring,
- packaging,
- registration,
- consumption,
- assets fuente,
- assets exportados,
- y artefactos de render.

Este documento no mueve archivos. Fija:

- qué existe hoy,
- cómo debería leerse,
- a qué carpeta debería migrar,
- y con qué prioridad conviene hacerlo.

## Estructura destino propuesta

Sin imponer todavía la mudanza, la estructura objetivo razonable sería:

```text
authoring/
  radar/
  cono/
  biela_manivela/
  caja/
  plane/

scripts/
stickers/
assets/
  stickers/
    static/
    animated/
  source/

docs/
media/
```

## Criterios de clasificación

- `Mover primero`
  Infraestructura o archivos ya claramente estables.

- `Mover después`
  Archivos claros, pero que conviene reubicar sólo cuando la mudanza sea efectiva.

- `Revisar antes`
  Archivos ambiguos, experimentales o redundantes.

## Estado actual de madurez

### Listos para exportar o consolidar

#### Authoring base

- `authoring/base/biela_manivela.py`
- `authoring/base/cono_prueba1.py`
- `authoring/base/radar.py`

#### Authoring compuesto

- `authoring/composite/radar_avion3.py`

#### Ejemplo consumidor suficientemente maduro

- `examples/radar_avion2.py`

### En proceso

- `caja_plegamiento.py`
- `caja_pleg2.py`
- `caja_pleg3.py`
- `coloreado_plane.py`
- `cono_prueba2.py`
- `radar_avion.py`

Nota:

- `examples/radar_avion2.py` no es una escena fuente de authoring del recurso radar, sino una escena consumidora ya suficientemente madura como ejemplo de integración.
- `authoring/base/radar.py` sí es la escena fuente lista para exportar el asset radar.
- `authoring/composite/radar_avion3.py` consume el radar ya empaquetado, pero a la vez puede actuar como `authoring` de un recurso compuesto nuevo.

## Inventario de raíz

| Archivo o carpeta actual | Rol lógico | Destino propuesto | Prioridad | Observación |
| --- | --- | --- | --- | --- |
| `stickers/` | consumption + registration | `stickers/` | Mover primero | Ya está bastante alineado con la arquitectura. |
| `scripts/` | packaging + checks | `scripts/` | Mover primero | Ya tiene responsabilidad clara. |
| `assets/stickers/static/` | asset fuente estabilizado | `assets/stickers/static/` | Mover primero | Ya es parte del contrato exportable. |
| `assets/stickers/animated/` | asset empaquetado exportable | `assets/stickers/animated/` | Mover primero | Ya es parte del contrato exportable. |
| `media/` | artefactos de render | `media/` | Mover después | Conviene dejarlo aislado y no mezclarlo con assets exportables. |
| `stickers/svg_hierarchy_mobject.py` | infraestructura reusable | `stickers/svg_hierarchy_mobject.py` | Mover primero | Ya quedó reubicado dentro de `stickers/`. |
| `README.md` | documentación general | `README.md` | Mover primero | Punto de entrada del repo. |
| `docs/STICKER_MANIFEST.md` | documentación de packaging | `docs/` | Mover primero | Ya fue agrupada con la documentación técnica. |
| `docs/AUTHORING_PACKAGING_CONSUMPTION.md` | documentación arquitectónica | `docs/` | Mover primero | Ya fue agrupada con la documentación técnica. |
| `docs/PROVIDER_ROLE.md` | documentación de frontera exportable | `docs/` | Mover primero | Ya fue agrupada con la documentación técnica. |
| `docs/REFACTORS_RECURSOS_ANIMADOS.md` | roadmap técnico | `docs/` | Mover primero | Ya fue agrupada con la documentación técnica. |

## Escenas de raíz

### Candidatas claras a `authoring/`

| Archivo actual | Recurso / tema | Destino propuesto | Prioridad | Observación |
| --- | --- | --- | --- | --- |
| `authoring/base/radar.py` | radar | `authoring/base/radar.py` | Mover primero | Escena fuente del asset radar. |
| `authoring/base/cono_prueba1.py` | cono | `authoring/base/cono_prueba1.py` | Mover primero | Fuente del asset exportado `cono.frames.v1`. |
| `cono_prueba2.py` | cono | `authoring/cono/cono_prueba2.py` | Mover después | Authoring / exploración. |
| `authoring/base/biela_manivela.py` | biela-manivela | `authoring/base/biela_manivela.py` | Mover primero | Lista para exportar. |
| `coloreado_plane.py` | plane | `authoring/plane/coloreado_plane.py` | Mover después | Exploración visual del asset. |
| `caja_plegamiento.py` | caja | `authoring/caja/caja_plegamiento.py` | Revisar antes | No pertenece claramente a la línea de stickers actual, pero sí a experimentación visual. |
| `caja_pleg2.py` | caja | `authoring/caja/caja_pleg2.py` | Revisar antes | Igual caso que anterior. |
| `caja_pleg3.py` | caja | `authoring/caja/caja_pleg3.py` | Revisar antes | Igual caso que anterior. |

### Candidatas a `authoring/` compuesto

| Archivo actual | Recurso / tema | Destino propuesto | Prioridad | Observación |
| --- | --- | --- | --- | --- |
| `authoring/composite/radar_avion3.py` | radar-avión compuesto | `authoring/composite/radar_avion3.py` | Mover primero | Consume `radar.frames.v1`, pero puede convertirse en asset compuesto reutilizable. |

### Candidatas claras a `consumption/ejemplos`

| Archivo actual | Recurso / tema | Destino propuesto | Prioridad | Observación |
| --- | --- | --- | --- | --- |
| `radar_avion.py` | integración programática | `examples/radar/radar_avion.py` o `consumption_examples/radar_avion.py` | Mover después | Ejemplo de consumo en escena matemática. |
| `examples/radar_avion2.py` | integración por frames | `examples/radar_avion2.py` o `consumption_examples/radar_avion2.py` | Mover primero | Ejemplo de consumo con asset empaquetado ya suficientemente maduro. |
| `authoring/composite/radar_avion3.py` | integración por frames | `examples/radar/radar_avion3.py` o `consumption_examples/radar_avion3.py` | Revisar antes | Puede ser ejemplo consumidor o authoring compuesto según decisión final de empaquetado. |

## Assets de raíz

### SVGs ya movidos a `assets/source/`

| Archivo actual | Destino propuesto | Prioridad | Observación |
| --- | --- | --- | --- |
| `assets/source/biela_manivela/biela_manivela_original.svg` | `assets/source/biela_manivela/biela_manivela_original.svg` | Mover primero | Fuente clara de authoring. |
| `assets/source/biela_manivela/biela_manivela.svg` | `assets/source/biela_manivela/biela_manivela.svg` | Mover primero | Variante del mismo recurso. |
| `assets/source/cono/cono_llenado.svg` | `assets/source/cono/cono_llenado.svg` | Mover primero | Fuente del recurso cono. |
| `assets/source/cono/cono_prueba1.svg` | `assets/source/cono/cono_prueba1.svg` | Mover primero | Fuente de authoring. |
| `assets/source/plane/plane.svg` | `assets/source/plane/plane.svg` | Mover primero | Fuente general del avión estilizado. |
| `assets/source/radar/radar_prueba.svg` | `assets/source/radar/radar_prueba.svg` | Mover primero | Fuente/experimento del radar. |

### Assets que requieren revisión antes de mover

| Archivo actual | Motivo |
| --- | --- |
| `assets/source/biela_manivela/biela_manivela_legacy.svg` | Variante legacy del original. Ya no contamina la raíz, pero conviene decidir más adelante si se conserva como referencia histórica. |

## Módulos de `stickers/`

### Estables y alineados con la estructura futura

| Archivo actual | Rol | Destino propuesto | Prioridad | Observación |
| --- | --- | --- | --- | --- |
| `stickers/radar/` | contrato por recurso | `stickers/radar/` | Mover primero | Expone variantes estática, programática y por frames separadas por módulo interno. |
| `stickers/radar_avion/` | contrato por recurso compuesto | `stickers/radar_avion/` | Mover primero | Expone el diagrama compuesto radar-avión y su factory programática. |
| `stickers/cono/` | contrato por recurso | `stickers/cono/` | Mover primero | Expone variantes programática y por frames con implementación reusable separada de authoring. |
| `stickers/biela_manivela/` | contrato por recurso | `stickers/biela_manivela/` | Mover primero | Expone variante programática con mecanismo, overlays y factory separados por módulo interno. |
| `stickers/plane.py` | contrato por recurso | `stickers/plane.py` | Mover primero | Ya es punto de entrada correcto. |
| `stickers/avion.py` | contrato por recurso | `stickers/avion.py` | Mover primero | Ya es punto de entrada correcto. |
| `stickers/registry.py` | registration | `stickers/registry.py` | Mover primero | Ya estabilizado. |
| `stickers/lifecycle.py` | contrato común | `stickers/lifecycle.py` | Mover primero | Ya estabilizado. |
| `stickers/asset_animated_sticker.py` | loader reusable | `stickers/asset_animated_sticker.py` | Mover primero | Ya estabilizado. |

### Limpieza legacy ya completada

Los wrappers `*_sticker.py` ya fueron retirados. La capa `stickers/` quedó concentrada en módulos por recurso y en la infraestructura reusable estable.

## Scripts

| Archivo actual | Rol | Destino propuesto | Prioridad | Observación |
| --- | --- | --- | --- | --- |
| `scripts/build_sticker_asset.py` | packaging principal | `scripts/build_sticker_asset.py` | Mover primero | Contrato central. |
| `scripts/check_stickers.py` | checks de infraestructura | `scripts/check_stickers.py` | Mover primero | Smoke checks útiles antes y después de la mudanza. |

## Documentación

| Archivo actual | Rol | Destino propuesto | Prioridad | Observación |
| --- | --- | --- | --- | --- |
| `README.md` | entrada principal | `README.md` | Mover primero | No se mueve. |
| `docs/STICKER_MANIFEST.md` | contrato técnico | `docs/STICKER_MANIFEST.md` | Mover primero | Ya agrupado con documentación técnica. |
| `docs/AUTHORING_PACKAGING_CONSUMPTION.md` | arquitectura operativa | `docs/AUTHORING_PACKAGING_CONSUMPTION.md` | Mover primero | Ya agrupado con documentación técnica. |
| `docs/PROVIDER_ROLE.md` | contrato con otros proyectos | `docs/PROVIDER_ROLE.md` | Mover primero | Ya agrupado con documentación técnica. |
| `docs/REFACTORS_RECURSOS_ANIMADOS.md` | roadmap | `docs/REFACTORS_RECURSOS_ANIMADOS.md` | Mover primero | Ya agrupado con documentación técnica. |

## Artefactos que no deben contaminar la mudanza

| Carpeta actual | Acción sugerida | Observación |
| --- | --- | --- |
| `media/` | dejar fuera del rediseño lógico | Es output de render, no infraestructura reusable. |
| `__pycache__/` | ignorar | No forma parte del inventario funcional. |
| `scripts/__pycache__/` | ignorar | No forma parte del inventario funcional. |
| `stickers/__pycache__/` | ignorar | No forma parte del inventario funcional. |

## Orden sugerido para la mudanza futura

1. Revisar consistencia de documentación ya movida a `docs/`.
2. Confirmar si `examples/` será el destino definitivo de escenas consumidoras.
3. Dejar `media/` explícitamente fuera de la arquitectura lógica.

## Decisiones que todavía requieren confirmación

- Si `caja_plegamiento.py`, `caja_pleg2.py` y `caja_pleg3.py` pertenecen de verdad a esta línea de recursos o deberían salir a otro repo/proyecto.
- Si `radar_avion.py`, `radar_avion2.py` y `radar_avion3.py` se quieren conservar todos como ejemplos o si alguno debe archivarse.
- Si `radar_avion3.py` quedará formalmente como ejemplo consumidor, como authoring compuesto, o en ambos lugares con una sola fuente canónica.
- Si `assets/source/biela_manivela/biela_manivela_legacy.svg` debe conservarse como referencia histórica o archivarse definitivamente.
- Si conviene usar `examples/` o `consumption_examples/` como carpeta destino para escenas consumidoras.

## Recomendación práctica

La mudanza física ya puede planearse, pero todavía conviene hacerla en dos tandas:

- `tanda 1`
  documentación + scenes de authoring + examples

- `tanda 2`
  limpieza de wrappers legados + revisión final de compatibilidad

Eso reduce el riesgo de romper imports y rutas en demasiados frentes al mismo tiempo.
