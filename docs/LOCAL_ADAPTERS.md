# Adaptadores locales en repos consumidores

Este documento describe la integracion con el repo proveedor de recursos animados estilizados, con nombre planificado:

- `animated_resources_provider`

## Objetivo

Documentar cómo debería integrarse este backend proveedor desde otro repo sin importar directamente toda su estructura interna en las escenas consumidoras.

La idea central es distinguir tres niveles:

- `backend provider`
  Este repo, que expone recursos, ids canónicos y contratos reusables.

- `local adapter`
  Una capa del repo consumidor que traduce el contrato del backend a una API local más cómoda.

- `consumer scene`
  La escena final que usa el recurso ya adaptado al contexto del repo local.

## Qué expone el backend

El backend proveedor debería exponer:

- ids canónicos en [stickers/registry.py](../stickers/registry.py)
- factories públicas por recurso en `stickers/`
- contratos mínimos de ciclo de vida y reproducción
- assets exportados por frames cuando aplica

En la ruta programática, el backend no exporta un asset empaquetado por frames. Exporta una API reusable o portables factories por recurso.

## Qué hace un adaptador local

El adaptador local pertenece al repo consumidor, no a este repo.

Su función es:

- resolver dónde vive el backend proveedor,
- crear el recurso por id canónico o por manifest externo,
- fijar defaults locales del repo consumidor,
- traducir nombres, métodos o atributos a una API más cómoda para la escena,
- y desacoplar las escenas del consumidor frente a cambios internos del backend.

Un adaptador local no crea el recurso desde cero. Envuelve o reconstruye el contrato del proveedor para uso local.

## Qué no debería hacer

Un adaptador local no debería:

- depender de rutas internas que el backend no trata como contrato,
- mezclar decisiones narrativas de una escena con la lógica reusable del recurso,
- reimplementar innecesariamente la lógica del recurso programático,
- ni obligar a las escenas a conocer detalles internos del backend.

## Patrón observado

En el repo consumidor local:

- [animated_resources/external_repo.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/external_repo.py)
  resuelve la raíz del repo proveedor.

- [animated_resources/frames.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/frames.py)
  define un loader local para recursos por frames.

- [animated_resources/cono_programmatic.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/cono_programmatic.py)
- [animated_resources/biela_manivela_programmatic.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/biela_manivela_programmatic.py)
- [animated_resources/monticulo2_programmatic.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/monticulo2_programmatic.py)
- [animated_resources/radar_avion_programmatic.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/radar_avion_programmatic.py)
  implementan adaptadores locales para recursos programáticos concretos.

El patrón común en esos módulos es:

1. resolver `StickerFactory` del backend,
2. crear el recurso por id canónico,
3. aplicar defaults locales como `scale`,
4. exponer una API local más conveniente para la escena consumidora.

## Adaptadores para recursos por frames

En la ruta por `frames`, el adaptador local suele:

- resolver un `manifest.json` en el repo proveedor,
- instanciar un loader local,
- preservar el contrato de `fps`, `loop`, `default_scale` y rango de frames,
- y evitar que la escena consumidora conozca directamente la ubicación del asset externo.

Este tipo de adaptador suele ser `delgado`:

- no redefine la semántica del recurso,
- no expone una capa rica de atributos locales,
- y su función principal es resolver el asset externo y cargarlo de forma estable.

Ejemplos:

- [animated_resources/radar.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/radar.py)
- [animated_resources/cono.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/cono.py)

## Adaptadores para recursos programáticos

En la ruta programática, el adaptador local suele:

- crear el recurso desde `StickerFactory`,
- capturar el mobject original como `inner_mobject`,
- extraer la subestructura relevante del recurso,
- exponer setters, getters y animaciones alineadas con el uso local,
- y encapsular cualquier conocimiento sobre atributos internos del backend.

Este tipo de adaptador suele ser `rico`:

- sí agrega una API local más expresiva,
- sí traduce partes internas del recurso a nombres o accesos más convenientes,
- y sí actúa como capa semántica estable para las escenas consumidoras.

Ejemplos:

- `ConoResource`
  en [animated_resources/cono_programmatic.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/cono_programmatic.py)

- `MecanismoResource`
  en [animated_resources/biela_manivela_programmatic.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/biela_manivela_programmatic.py)

- `Monticulo2Resource`
  en [animated_resources/monticulo2_programmatic.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/monticulo2_programmatic.py)

- `RadarAvionResource`
  en [animated_resources/radar_avion_programmatic.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/radar_avion_programmatic.py)

## Criterio para diseñar un adaptador

Conviene construir un adaptador local cuando:

- el repo consumidor necesita defaults propios,
- la escena usaría repetidamente el mismo recurso,
- hace falta estabilizar nombres de métodos o atributos,
- o no quieres acoplar las escenas directamente al backend proveedor.

No hace falta construir un adaptador rico cuando:

- el recurso se usa una sola vez,
- el contrato del backend ya coincide casi exactamente con lo que necesita la escena,
- o el consumo se limita a reproducir un asset por frames sin más semántica local.

## Relación con recursos compuestos

La existencia de adaptadores locales para un recurso compuesto es señal fuerte de que ese recurso ya funciona como unidad reusable y no solo como demo de integración.

Ejemplo actual:

- [animated_resources/radar_avion_programmatic.py](C:/Users/Personal/Documents/GitHub/razon_camb_rel/animated_resources/radar_avion_programmatic.py)

Eso refuerza que `radar_avion.programmatic.v1` puede tratarse como recurso compuesto con API propia.

## Regla práctica

Si el problema principal es:

- `¿Dónde está el asset externo y cómo lo cargo sin acoplar mis escenas a esa ruta?`

normalmente basta un adaptador `delgado`.

Si el problema principal es:

- `¿Cómo expongo este recurso con una semántica local estable y cómoda para mis escenas?`

normalmente hace falta un adaptador `rico`.

Si la escena del repo consumidor necesita decir:

- `quiero este recurso con esta semántica local`

entonces debería hablar con un adaptador local.

Si necesita decir:

- `quiero construir o estabilizar el recurso base`

entonces el trabajo pertenece al backend proveedor, no al adaptador.

