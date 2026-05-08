# Convención de authoring, packaging y consumption

Este documento asume la lectura del repo como proveedor de recursos animados estilizados, con nombre planificado:

- `animated_resources_provider`

## Objetivo

Reducir la ambigüedad entre:

- escenas fuente usadas para diseñar o animar un recurso,
- scripts y assets que empaquetan ese recurso,
- y código que lo consume como sticker reusable.

Esta convención no implica mover carpetas inmediatamente. Primero fija una lectura clara del repo.

## Alcance

Esta convención describe las cuatro etapas principales del pipeline del recurso:

- `authoring`
- `packaging`
- `registration`
- `consumption`

Fuera de esas cuatro etapas puede existir un workflow auxiliar de transferencia de contexto entre chats o agentes. Ese caso se documenta aparte en:

- [RESOURCE_HANDOFF.md](./RESOURCE_HANDOFF.md)

## Rutas del recurso

No todos los recursos de este repo siguen la misma ruta.

Hoy conviene distinguir al menos tres:

### 1. Ruta por `frames`

Esta ruta sí completa las cuatro etapas:

- `authoring`
- `packaging`
- `registration`
- `consumption`

Aquí el recurso nace en una escena fuente, se exporta como secuencia de frames con `manifest.json`, se registra con id canónico y luego se consume mediante un loader reusable.

Ejemplos actuales:

- `radar.frames.v1`
- `cono.frames.v1`

### 2. Ruta `programática`

Esta ruta no tiene etapa de `packaging` en el sentido de asset exportado por frames.

Su lectura correcta es:

- `authoring`
- `API o contrato reusable`
- `registration`
- `consumption`

Aquí el recurso se define como comportamiento o composición reusable en código. En vez de empaquetarse como asset, se estabiliza mediante una API de uso o un módulo por recurso que otro proyecto pueda portar o adaptar sin depender de imports vivos desde este repo.

Ejemplos actuales:

- `radar.programmatic.v1`
- `cono.programmatic.v1`
- `biela_manivela.programmatic.v1`
- `cigarrin.programmatic.v1`
- `monticulo.programmatic.v1`
- `monticulo2.programmatic.v1`
- `radar_avion.programmatic.v1`

### 3. Ruta `static`

Esta ruta tampoco requiere `packaging` animado.

Su lectura correcta es:

- asset base estabilizado
- factory o contrato simple
- `registration`
- `consumption`

Aquí el recurso exportable principal es el SVG o mobject estático, junto con una factory mínima de consumo.

Ejemplos actuales:

- `avion.static.v1`
- `plane.static.v1`
- `radar.static.v1`

## Etapas

### `authoring`

Corresponde a la autoría del recurso visual.

Aquí viven:

- escenas Manim fuente usadas para diseñar o explorar una animación,
- SVGs editados en Inkscape,
- pruebas visuales del recurso en aislamiento.

Ejemplos actuales:

- [radar.py](../authoring/base/radar.py)
- [biela_manivela.py](../authoring/base/biela_manivela.py)
- [cono_prueba1.py](../authoring/base/cono_prueba1.py)
- [assets/stickers/static](../assets/stickers/static)

Regla:

- una escena de `authoring` puede ser fea, experimental o específica, siempre que ayude a producir el recurso.

### `packaging`

Corresponde a transformar un recurso autoral en un artefacto estable y consumible.

Aquí viven:

- builders de assets por frames,
- manifiestos,
- secuencias exportadas,
- y convenciones de empaquetado.

Ejemplos actuales:

- [build_sticker_asset.py](../scripts/build_sticker_asset.py)
- [STICKER_MANIFEST.md](./STICKER_MANIFEST.md)
- [assets/stickers/animated](../assets/stickers/animated)

Regla:

- `packaging` no debería contener decisiones narrativas de una escena consumidora.
- su salida debe ser reproducible y estable.
- `packaging` no es una obligación universal del repo: aplica sobre todo a la ruta por `frames`.

### `registration`

Corresponde a exponer el recurso mediante ids y factories estables.

Aquí viven:

- ids canónicos,
- mapping entre id y constructor.

Ejemplo actual:

- [registry.py](../stickers/registry.py)

Regla:

- la escena consumidora no debería depender de nombres de archivo ni de rutas internas del asset.

### `consumption`

Corresponde al uso del recurso desde otras escenas.

Aquí viven:

- módulos por recurso en `stickers/`,
- loaders,
- wrappers de compatibilidad,
- y escenas que integran el recurso con contenido matemático.

Ejemplos actuales:

- [stickers/radar](../stickers/radar)
- [stickers/plane.py](../stickers/plane.py)
- [stickers/avion.py](../stickers/avion.py)
- [radar_avion.py](../radar_avion.py)
- [radar_avion3.py](../authoring/composite/radar_avion3.py)

Regla:

- `consumption` debería depender del contrato del recurso, no del detalle de cómo fue producido.

## Qué no mezclar

- No meter lógica de exportación dentro de un módulo de `stickers/`.
- No usar una escena consumidora como escena fuente de empaquetado.
- No registrar recursos directamente desde escenas.
- No hacer que una escena consumidora dependa de detalles internos de `assets/stickers/animated/...`.
- No confundir `packaging` de assets consumibles con scripts de `resource handoff` para transferir contexto técnico completo.
- No asumir que todo recurso maduro debe pasar por `packaging`: los recursos programáticos y estáticos siguen otra ruta.

## Lectura práctica del repo actual

Hoy el repo sigue mezclando físicamente varias etapas, pero la lectura correcta ya debería ser:

- raíz del repo: mezcla histórica de escenas de `authoring` y escenas de `consumption`,
- `scripts/`: `packaging`,
- `assets/stickers/animated/`: salida de `packaging`,
- `stickers/`: `consumption` + `registration`,
- `assets/stickers/static/`: insumo principal de `authoring`.

## Criterio para escenas nuevas

Antes de crear un archivo nuevo, conviene decidir:

1. `¿Estoy diseñando el recurso o usándolo?`
2. `¿Este recurso va por frames, por ruta programática o por ruta static?`
3. `¿Necesito exportar frames o estabilizar una API reusable?`
4. `¿Este archivo pertenece a authoring, packaging, registration o consumption?`

Si la respuesta no es clara, probablemente el archivo está mezclando responsabilidades.

## Consecuencia arquitectónica

Esta convención permite que otro proyecto consuma resultados estables de este repo sin depender de:

- escenas experimentales,
- scripts ad hoc,
- ni estructura accidental de archivos.

