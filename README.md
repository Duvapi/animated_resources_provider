# animated_resources_provider

Nombre planificado del repo proveedor. Mientras no se renombre la carpeta o el remoto, algunos enlaces y rutas internas siguen apuntando al nombre actual `razones_cambio_relacionadas`.

Repositorio de experimentación y producción de recursos visuales para problemas de razón de cambio relacionada en Manim.

Este repo cumple dos funciones:

- autoría de animaciones y diagramas visuales,
- y empaquetado de algunos de esos recursos como stickers reutilizables.

No está concebido como plantilla general de escenas pedagógicas. Su foco es producir y probar animaciones, SVGs y recursos visuales que luego pueden consumirse en otras escenas o incluso en otro proyecto.

## Qué contiene

El repo mezcla tres tipos de trabajo:

- escenas de prueba y exploración,
- recursos SVG editados en Inkscape,
- infraestructura para stickers programáticos y stickers basados en fotogramas.

## Estructura principal

- `assets/`
  SVGs fuente y assets visuales.

- `assets/stickers/static/`
  SVGs base de stickers reutilizables.

- `assets/stickers/animated/`
  Stickers exportados como secuencias de fotogramas con `manifest.json`.

- `assets/source/`
  SVGs fuente y variantes de authoring aún no empaquetadas.

- `scripts/`
  Scripts auxiliares para empaquetar assets animados.

- `stickers/`
  Capa de consumo reusable desde Manim.

- `media/`
  Renders generados por Manim.

- `stickers/svg_hierarchy_mobject.py`
  Helper interno para cargar SVGs jerárquicos y acceder a elementos por `id`.

- `authoring/`, `examples/`, `stickers/`, etc.
  Escenas fuente, ejemplos consumidores e infraestructura reusable.

## Separación de etapas

La lectura correcta del repo distingue cuatro etapas:

- `authoring`
  diseño y animación del recurso visual.

- `packaging`
  exportación del recurso a un artefacto consumible.

- `registration`
  exposición del recurso mediante ids estables.

- `consumption`
  uso del recurso desde escenas o módulos reutilizables.

No todos los recursos recorren esas cuatro etapas del mismo modo:

- la ruta por `frames` sí pasa por `authoring -> packaging -> registration -> consumption`,
- la ruta `programática` sigue `authoring -> API reusable -> registration -> consumption`,
- y la ruta `static` sigue `asset estabilizado -> factory simple -> registration -> consumption`.

La convención detallada está documentada en:

- [AUTHORING_PACKAGING_CONSUMPTION.md](./docs/AUTHORING_PACKAGING_CONSUMPTION.md)

## Tres rutas de producción

El repo ya soporta tres rutas distintas para construir recursos reutilizables.

### 1. Ruta programática

En esta ruta el recurso se define como comportamiento en Python.

Flujo:

1. se parte de un SVG fuente o de geometría generada en Manim,
2. se carga como mobject reusable,
3. se construye una clase o factory con comportamiento propio,
4. se registra en `StickerFactory`,
5. se consume desde una escena.

Ejemplos:

- `stickers/radar/`
- `stickers/cono/`
- `stickers/biela_manivela/`
- `stickers/cigarrin/`
- `stickers/monticulo/`
- `stickers/monticulo2/`
- `stickers/radar_avion/`

### 2. Ruta asset por frames

En esta ruta primero se crea una escena Manim autoral y luego se exporta como secuencia de imágenes.

Flujo:

1. se anima una escena fuente,
2. se renderiza a PNG con transparencia,
3. se recortan los frames con un bounding box global,
4. se escribe un `manifest.json`,
5. el resultado se consume como sticker animado por frames.

Ejemplo actual:

- escena fuente: `authoring/base/radar.py`
- builder genérico: `scripts/build_sticker_asset.py`
- asset generado: `assets/stickers/animated/radar_1/`

### 3. Ruta static

En esta ruta el recurso exportable principal no es una animación por frames ni una clase con comportamiento, sino un asset visual estabilizado con una factory mínima de consumo.

Flujo:

1. se prepara un SVG o mobject base,
2. se define una factory simple de consumo,
3. se registra en `StickerFactory`,
4. se usa desde una escena o desde otro módulo.

Ejemplos:

- `stickers/plane.py`
- `stickers/avion.py`
- variante static de `stickers/radar/`

## Pipeline actual del sticker por frames

El pipeline actual funciona así:

### Autoría

La animación fuente vive en una escena dedicada, por ejemplo:

- `authoring/base/radar.py`

Ahí se construye y anima el recurso visual que luego se quiere reutilizar.

### Exportación

El builder principal:

- `scripts/build_sticker_asset.py`

realiza estas tareas:

1. renderiza la escena a PNG con transparencia,
2. busca los frames generados,
3. calcula un bounding box global a partir del canal alpha,
4. recorta todos los frames con ese mismo bbox,
5. escribe `manifest.json`,
6. limpia carpetas temporales opcionalmente.

### Empaquetado

El asset final queda así:

- `assets/stickers/animated/<asset_name>/manifest.json`
- `assets/stickers/animated/<asset_name>/frames/frame_XXXX.png`

### Consumo

El loader:

- `stickers/asset_animated_sticker.py`

lee el `manifest.json`, resuelve frames, controla `fps`, `loop`, `default_scale` y reproduce la animación mediante un updater.

### Registro

Un wrapper específico como:

- `stickers/radar/`

crea el sticker concreto y lo registra en:

- `stickers/registry.py`

### Uso en escena

La escena consumidora llama:

```python
from stickers import StickerFactory

radar = StickerFactory.create("radar.frames.v1", scale=0.5, autoplay=False)
radar.start_loop()
```

Ejemplo:

- `authoring/composite/radar_avion3.py`

## Pipeline actual del sticker programático

El sticker programático parte de un SVG o composición reusable y expone comportamiento directamente como código.

Ejemplo:

- `stickers/radar/`

En ese caso:

1. el SVG base se carga con `HierarchicalSVGMobject`,
2. se accede a elementos por `id`,
3. se definen animaciones como métodos (`sweep`, `pulse`, `oscillation_cycle`),
4. se registra en `StickerFactory`,
5. la escena lo usa como recurso reusable.

En esta ruta no hay `packaging` como asset por frames. Lo que se estabiliza es una API o contrato reusable que otro proyecto puede portar o adaptar sin depender de imports vivos desde este repo.

Esta ruta es más flexible, pero también más acoplada a la estructura interna del SVG y a la lógica específica del recurso.

## Pipeline actual del recurso static

El recurso static parte de un asset visual estabilizado y expone una factory mínima de consumo.

Ejemplos:

- `stickers/plane.py`
- `stickers/avion.py`
- `stickers/radar/`

En ese caso:

1. se estabiliza el SVG o mobject base,
2. se define una factory simple,
3. se registra en `StickerFactory`,
4. la escena lo consume como recurso estático reusable.

## Infraestructura reusable

### `stickers/svg_hierarchy_mobject.py`

Permite cargar SVGs manteniendo acceso a elementos por `id`. Es especialmente útil cuando el SVG fue preparado en Inkscape con nombres de capa o ids estables.

### `stickers/asset_animated_sticker.py`

Define `AnimatedFramesSticker`, que consume un asset animado exportado por frames.
Comparte la interfaz mínima de ciclo de vida:

- `start_loop()`
- `pause()`
- `reset()`

con los stickers animados programáticos.
Además valida el contrato de `manifest.json` antes de cargar frames.

### `stickers/registry.py`

Define `StickerFactory`, que centraliza la creación de recursos registrados.
Ahora expone únicamente ids canónicos.

### Módulos por recurso

La capa `stickers/` ya se organiza por contrato de recurso:

- `stickers/radar/`
- `stickers/radar_avion/`
- `stickers/cono/`
- `stickers/biela_manivela/`
- `stickers/plane.py`
- `stickers/avion.py`

### `stickers/lifecycle.py`

Define el contrato mínimo común de ciclo de vida para stickers animados reutilizables.

### `docs/STICKER_MANIFEST.md`

Documenta el contrato formal de `manifest.json` para assets por frames.

### `docs/AUTHORING_PACKAGING_CONSUMPTION.md`

Documenta la separación operativa entre authoring, packaging, registration y consumption.

### `docs/PROVIDER_ROLE.md`

Documenta qué partes del repo son exportables frente a otros proyectos y cuáles deben tratarse como internas.

### `docs/RESOURCE_HANDOFF.md`

Documenta el workflow auxiliar para transferir recursos completos entre chats o agentes y el estado actual de los handoffs ya formalizados.

### `docs/LOCAL_ADAPTERS.md`

Documenta el patrón de adaptadores locales en repos consumidores y cómo encajan entre la API del backend y las escenas finales.

### `docs/INVENTARIO_MUDANZA.md`

Documenta el inventario operativo para una futura mudanza física de carpetas.

### `scripts/check_stickers.py`

Ejecuta un smoke test de infraestructura para:

- registry,
- manifest,
- resolución de ids canónicos,
- rechazo de ids legados,
- y creación básica de recursos.

## Estado actual del repo

El repo ya es suficientemente sólido como:

- laboratorio de autoría visual,
- repo productor de un primer conjunto de stickers,
- y prueba de concepto de una futura capa de recursos animados estilizados.

Pero todavía no está del todo generalizado como backend estable para cualquier recurso. El builder ya se generalizó, el registro ya tiene convención canónica y los wrappers ya se orientan por recurso, pero el catálogo exportable sigue siendo pequeño:

- recursos programáticos: radar, cono, biela-manivela, cigarrín, montículo, montículo2 y radar-avión compuesto,
- recursos por frames: radar y cono,
- recursos estáticos: avión, plane y radar.

## Limitaciones actuales

Las principales limitaciones del estado actual son:

- el builder de assets ya es genérico, pero el resto del pipeline no,
- la convención de ids ya existe, pero todavía está aplicada a un catálogo muy pequeño,
- la interfaz mínima ya quedó unificada para los stickers animados principales, pero falta extender la convención al resto del catálogo,
- el manifest ya quedó documentado y validado, pero falta consolidarlo como convención de todos los assets futuros,
- la organización por recurso ya existe, pero todavía conviene consolidarla al crecer el catálogo,
- el smoke test mínimo ya existe, pero todavía no hay suite formal de tests,
- la mudanza de SVGs fuente y del helper jerárquico ya quedó hecha en la parte estable,
- la frontera exportable ya quedó documentada, pero todavía sobre un catálogo pequeño,
- y el repo mezcla autoría, pruebas e integración en un mismo espacio.

## Convención de ids

Los ids canónicos siguen esta forma:

- `<recurso>.static.v1`
- `<recurso>.programmatic.v1`
- `<recurso>.frames.v1`

Ejemplos actuales:

- `avion.static.v1`
- `biela_manivela.programmatic.v1`
- `cigarrin.programmatic.v1`
- `cono.frames.v1`
- `cono.programmatic.v1`
- `monticulo.programmatic.v1`
- `monticulo2.programmatic.v1`
- `plane.static.v1`
- `radar.static.v1`
- `radar.programmatic.v1`
- `radar.frames.v1`
- `radar_avion.programmatic.v1`

## Qué papel puede jugar frente a otro proyecto

Este repo puede funcionar como `repo autor` de recursos animados estilizados.

Eso significa:

- aquí se diseñan, animan, prueban y exportan recursos,
- y otro proyecto puede consumir el resultado como asset estable o como código portado.

La recomendación arquitectónica es:

- no importar directamente este repo desde otro proyecto como dependencia viva,
- sino consumir productos estables:
  - assets exportados,
  - manifests,
  - SVGs preparados,
  - o código ya estabilizado y portado.

La formalización de esa frontera está documentada en:

- [PROVIDER_ROLE.md](./docs/PROVIDER_ROLE.md)

## Uso rápido

### Renderizar una escena

```powershell
manim -pql authoring/base/radar.py AnimarRadar3
```

### Construir un asset animado genérico

```powershell
python scripts/build_sticker_asset.py --scene-file authoring/base/radar.py --scene-name AnimarRadar3 --asset-dir assets/stickers/animated/radar_1 --default-scale 0.75
```

### Ejecutar checks mínimos de infraestructura

```powershell
python scripts/check_stickers.py
```

## Siguiente nivel de consolidación

Si este repo va a servir como proveedor formal de recursos animados estilizados para otro proyecto, conviene hacer estos refactors mínimos:

1. consolidar el builder genérico como contrato estable,
2. extender la interfaz mínima común al resto de recursos que todavía no la necesiten explícitamente,
3. extender la convención de naming/registro a más recursos y wrappers,
4. mantener el manifest como contrato congelado para assets nuevos,
5. evolucionar el smoke test actual hacia pruebas más sistemáticas,
6. separar con más claridad autoría, empaquetado y consumo.

## Resumen

La idea central del repo es esta:

- producir recursos visuales reutilizables,
- ya sea por código o por exportación a frames,
- registrarlos como stickers consumibles,
- y probar su integración en escenas de razón de cambio relacionada.

Ese es el pipeline real del proyecto hoy.

