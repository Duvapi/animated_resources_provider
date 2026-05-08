# Rol del repo frente a otros proyectos

## Objetivo

Definir con claridad qué papel cumple este repo proveedor de recursos animados estilizados cuando otro proyecto quiere reutilizar sus recursos.

Nombre planificado del proveedor:

- `animated_resources_provider`

La idea no es tratar este repo como dependencia viva, sino como:

- repo autor de recursos visuales,
- repo empaquetador de algunos recursos,
- y repo de referencia para portar o consumir resultados estables.

## Rol principal

Este repo debe entenderse como `proveedor de recursos animados estilizados`.

Eso significa:

- aquí se diseñan recursos,
- aquí se prueban visualmente,
- aquí se empaquetan cuando hace falta,
- y desde aquí se extraen artefactos o contratos consumibles por otro proyecto.

## Qué se considera exportable

### 1. Assets animados exportados

Son la forma más estable de integración entre repos.

Exportables:

- [assets/stickers/animated](../assets/stickers/animated)
- [STICKER_MANIFEST.md](./STICKER_MANIFEST.md)

Contrato:

- el otro proyecto consume `frames/` + `manifest.json`,
- no necesita conocer la escena fuente que produjo ese asset.

### 2. SVGs base estabilizados

Cuando otro proyecto necesita reusar o reinterpretar el recurso.

Exportables:

- [assets/stickers/static](../assets/stickers/static)

Contrato:

- el SVG puede ser consumido como input visual estable,
- pero la semántica de ids debe asumirse estable sólo si el recurso ya fue promovido a uso compartido.

### 3. Contratos de consumo en `stickers/`

Cuando conviene portar código en lugar de consumir frames.

Exportables como referencia o base de portado:

- [stickers/radar](../stickers/radar)
- [stickers/radar_avion](../stickers/radar_avion)
- [stickers/cono](../stickers/cono)
- [stickers/biela_manivela](../stickers/biela_manivela)
- [stickers/plane.py](../stickers/plane.py)
- [stickers/avion.py](../stickers/avion.py)
- [stickers/registry.py](../stickers/registry.py)
- [stickers/lifecycle.py](../stickers/lifecycle.py)
- [stickers/asset_animated_sticker.py](../stickers/asset_animated_sticker.py)

Contrato:

- estos módulos representan la superficie reusable más cercana a un API,
- pero se recomienda consumirlos por portado o adaptación, no por import directo entre repos.

### 4. Bundles de `resource handoff`

Cuando hace falta mover el recurso completo a otro chat, agente o contexto de trabajo.

Referencia:

- [RESOURCE_HANDOFF.md](./RESOURCE_HANDOFF.md)
- [pack_cigarrin_bundle.py](../scripts/pack_cigarrin_bundle.py)

Contrato:

- no es el contrato principal de consumo del recurso,
- no sustituye `manifest.json` ni el registry,
- y su objetivo es transferir contexto técnico reproducible, no ofrecer una dependencia estable entre repos.

### 5. Patrón de adaptadores locales

Cuando otro repo sí necesita consumir estos recursos de forma recurrente, conviene interponer una capa de adaptación local entre el backend proveedor y las escenas consumidoras.

Referencia:

- [LOCAL_ADAPTERS.md](./LOCAL_ADAPTERS.md)

Contrato:

- el backend expone ids, factories y contratos reusables,
- el repo consumidor construye sus propios adaptadores locales,
- y las escenas finales deberían depender de esa capa local, no de detalles internos del backend.

## Qué se considera interno

Estas piezas no deberían tratarse como contrato externo estable.

### Escenas de authoring o prueba

Ejemplos:

- [radar.py](../authoring/base/radar.py)
- [biela_manivela.py](../authoring/base/biela_manivela.py)
- [cono_prueba1.py](../authoring/base/cono_prueba1.py)

Razón:

- pueden cambiar sin preservar compatibilidad,
- responden a exploración visual, no a contrato de integración.

### Artefactos de render y experimentación

Ejemplos:

- [media](../media)
- escenas sueltas de prueba en raíz

Razón:

- no forman parte del contrato reusable del repo.

## Modos recomendados de consumo desde otro proyecto

### Opción A: consumo por asset exportado

Recomendado cuando:

- la animación ya está cerrada visualmente,
- el otro proyecto sólo necesita reproducirla.

Consumir:

- `assets/stickers/animated/<recurso>/`
- `manifest.json`

### Opción B: portado de módulo por recurso

Recomendado cuando:

- el otro proyecto necesita control programático,
- o necesita adaptar comportamiento sin reconstruir todo desde cero.

Consumir como base:

- `stickers/<recurso>.py`
- `lifecycle.py`
- `asset_animated_sticker.py`
- `registry.py` como referencia de ids

### Opción C: consumo de SVG estabilizado

Recomendado cuando:

- el otro proyecto quiere recrear la animación con otra lógica.

Consumir:

- `assets/stickers/static/<recurso>.svg`

## Qué no se recomienda

- No importar este repo desde otro proyecto como dependencia Python viva.
- No depender de escenas experimentales como contrato.
- No enlazar un proyecto externo a wrappers legados.
- No consumir `media/` como artefacto de integración.

## Regla práctica

Si otro proyecto pregunta “¿qué puedo usar de aquí?”, la respuesta debería ser:

1. primero assets exportados,
2. si no basta, módulos por recurso ya estabilizados,
3. si tampoco basta, SVGs base y portado controlado.

No al revés.

## Consecuencia para la evolución futura

Esta definición permite que el repo siga siendo flexible internamente sin romper a consumidores externos.

La frontera correcta queda así:

- interna:
  authoring, pruebas, renders, experimentos

- exportable:
  assets empaquetados, manifiesto, módulos por recurso estabilizados, ids canónicos

