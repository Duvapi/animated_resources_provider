# Refactors para recursos animados estilizados

## Objetivo

Convertir este repo desde una prueba de concepto funcional hacia un proveedor más estable de recursos animados estilizados para otros proyectos.

La meta no es volverlo una librería completamente general, sino dejarlo lo bastante consistente para:

- producir recursos reutilizables,
- empaquetarlos de forma predecible,
- registrarlos con una convención clara,
- y permitir que otro repo los consuma sin depender de detalles internos.

## Diagnóstico resumido

Hoy el repo ya tiene dos rutas válidas:

- stickers programáticos,
- stickers por frames con manifest.

Pero todavía hay varios puntos demasiado específicos al caso radar:

- ids de registro centrados en radar
- interfaz desigual entre assets por frames y stickers programáticos

## Meta arquitectónica

El repo debería quedar organizado alrededor de cuatro etapas:

1. `authoring`
   Diseño y animación del recurso.

2. `packaging`
   Exportación a un formato consumible.

3. `registration`
   Exposición mediante una convención estable.

4. `consumption`
   Uso del recurso desde una escena, sin depender de cómo fue producido.

## Refactors priorizados

### `P0` Generalizar el empaquetado de assets por frames

Estado actual: `hecho`.

#### Problema

El builder original estaba acoplado al radar.

#### Refactor

- crear `scripts/build_sticker_asset.py` como builder genérico,
- conservar la lógica de exportación actual,
- quitar los nombres radar-específicos del contrato principal.

#### Resultado esperado

Cualquier escena autoral debería poder exportarse como asset animado con el mismo script.

#### Criterio de salida

Debe ser posible hacer algo como:

```powershell
python scripts/build_sticker_asset.py --scene-file cono.py --scene-name AnimarCono --asset-dir assets/stickers/animated/cono_1
```

#### Nota

Queda pendiente sólo consolidar el builder como contrato estable y reflejarlo en el resto de la documentación y convenciones del repo. La capa legacy ya fue retirada.

---

### `P0` Definir interfaz mínima común de consumo

Estado actual: `hecho` para los stickers animados principales.

#### Problema

Hoy los dos tipos de recurso no exponen una interfaz suficientemente pareja:

- `AnimatedFramesSticker` tiene `start_loop()`, `pause()`, `reset()`
- `AnimatedRadarSticker` expone `sweep()`, `pulse()`, `oscillation_cycle()`

#### Refactor

Definir una interfaz mínima común para recursos animados consumibles:

- `start_loop()`
- `pause()`
- `reset()`

Y dejar capacidades extra como extensión opcional:

- `pulse()`
- `sweep()`
- `play_once()`
- `set_progress(t)`

#### Resultado esperado

Una escena consumidora debería poder tratar ambos recursos como “animables” sin ramificar demasiado por backend.

#### Criterio de salida

Un sticker programático y uno por frames deben compartir al menos:

- creación,
- escalado,
- posicionamiento,
- loop,
- pausa,
- reset.

#### Nota

Esto ya quedó aplicado en:

- `stickers/asset_animated_sticker.py`
- `stickers/radar/`
- `stickers/lifecycle.py`

La extensión de esta convención al resto del catálogo queda como trabajo menor posterior, no como bloqueo principal.

---

### `P0` Estandarizar el manifiesto de assets

Estado actual: `hecho`.

#### Problema

El manifest ya existe, pero su formato todavía no está formalizado como contrato.

#### Refactor

Documentar y congelar un formato mínimo de `manifest.json`:

- `version`
- `name`
- `fps`
- `loop`
- `default_scale`
- `frame_glob`
- opcionales:
  - `start_index`
  - `end_index`
  - `frames`

#### Resultado esperado

El loader deja de depender de convenciones implícitas.

#### Criterio de salida

Debe existir documentación explícita del manifest y el loader debe validar errores básicos de formato.

#### Nota

Esto ya quedó aplicado en:

- `STICKER_MANIFEST.md`
- `stickers/asset_animated_sticker.py`

El builder genérico ya escribe manifests compatibles con ese contrato.

---

### `P1` Separar mejor authoring, packaging y consumption

Estado actual: `hecho` como convención documentada.

#### Problema

Hoy el repo mezcla:

- escenas de autoría,
- pruebas de integración,
- stickers consumibles,
- assets exportados.

#### Refactor

Hacer más visible esta distinción, aunque no se mueva todo de inmediato:

- `authoring/` o convención equivalente para escenas fuente
- `scripts/` para empaquetado
- `stickers/` para consumo reusable
- `assets/stickers/animated/` para resultados exportados

Si no quieres mover carpetas todavía, al menos documentarlo como convención.

#### Resultado esperado

Menos ambigüedad entre “escena autoral” y “recurso listo para consumo”.

#### Nota

Esto ya quedó documentado en:

- `AUTHORING_PACKAGING_CONSUMPTION.md`
- `README.md`

No se hizo todavía una migración física masiva de carpetas, pero la convención ya quedó explícita y usable.

---

### `P1` Estandarizar naming y registro

Estado actual: `hecho`.

#### Problema

El naming original estaba dominado por ids ad hoc centrados en un recurso concreto.

#### Refactor

Definir una convención de ids, por ejemplo:

- `<recurso>.static.<version>`
- `<recurso>.programmatic.<version>`
- `<recurso>.frames.<version>`

O una variante más simple, pero consistente.

También conviene decidir si el registry debe ser:

- manual,
- semiautomático,
- o basado en módulos por recurso.

#### Resultado esperado

El crecimiento de la capa no depende de nombres improvisados.

#### Nota

Esto ya quedó aplicado en:

- `stickers/registry.py`

Convención actual:

- `<recurso>.static.v1`
- `<recurso>.programmatic.v1`
- `<recurso>.frames.v1`

Lo pendiente ya no es definir la convención, sino extenderla al resto del catálogo y reorganizar wrappers por recurso.

---

### `P1` Agregar wrappers por recurso, no por técnica

Estado actual: `hecho` para el catálogo actual.

#### Problema

Hoy el código tendía a organizarse por implementación más que por contrato de recurso.

#### Refactor

Explorar una organización donde el consumidor vea primero el recurso, y luego la implementación.

Por ejemplo:

- `stickers/radar/`
- `stickers/radar_avion/`
- `stickers/cono/`
- `stickers/biela_manivela/`

Y dentro de cada uno se expongan variantes:

- programática
- por frames

#### Resultado esperado

La capa se vuelve más comprensible desde el punto de vista del consumidor.

#### Nota

Esto ya quedó aplicado en:

- `stickers/radar/`
- `stickers/radar_avion/`
- `stickers/cono/`
- `stickers/biela_manivela/`
- `stickers/plane.py`
- `stickers/avion.py`

---

### `P2` Introducir pruebas mínimas de infraestructura

Estado actual: `hecho` como smoke checks ejecutables.

#### Problema

La validación actual es mayormente manual.

#### Refactor

Agregar tests o checks básicos para:

- carga de manifest,
- resolución de frames,
- errores por asset incompleto,
- stickers no registrados,
- ids duplicados en registry.

#### Resultado esperado

Menos regresiones silenciosas al crecer la capa.

#### Nota

Esto ya quedó aplicado en:

- `scripts/check_stickers.py`
- `stickers/registry.py`

Checks actuales:

- carga de manifest real,
- rechazo de manifest inválido,
- validación del registry,
- resolución de ids canónicos,
- rechazo de ids legados,
- creación básica de recursos canónicos.

Lo que sigue pendiente es subir de smoke checks a una suite más sistemática.

---

### `P2` Formalizar el rol del repo frente a otros proyectos

Estado actual: `hecho` como frontera documentada.

#### Problema

Hoy el repo ya puede actuar como productor de recursos, pero ese rol no está formalizado del todo.

#### Refactor

Dejar explícito en documentación:

- qué partes se consideran internas,
- qué partes se consideran exportables,
- qué se espera consumir desde otro repo,
- y qué no debe consumirse directamente.

#### Resultado esperado

Otros proyectos pueden integrar recursos sin acoplarse a detalles accidentales.

#### Nota

Esto ya quedó documentado en:

- `PROVIDER_ROLE.md`
- `README.md`

La frontera actual distingue:

- exportable:
  assets empaquetados, manifiesto, módulos por recurso estabilizados, ids canónicos

- interno:
  escenas de authoring, pruebas, renders y experimentos

## Orden recomendado

1. Generalizar builder de assets.
2. Definir interfaz mínima común.
3. Congelar formato del manifest.
4. Estandarizar naming y registro.
5. Separar mejor authoring / packaging / consumption.
6. Agregar validaciones y pruebas mínimas.
7. Formalizar el rol del repo como proveedor.

## Refactors mínimos para declarar el repo “listo para integración”

Si quieres una versión pragmática del umbral de salida, yo pediría sólo esto:

1. builder generalizado,
2. manifiesto documentado,
3. interfaz mínima común entre programático y frames,
4. convención de naming/registro,
5. README coherente con ese estado.

Con eso ya se podría usar este repo como proveedor razonable de la futura capa de recursos animados estilizados.

## Resumen ejecutivo

Este repo ya resuelve bien la parte difícil: producir recursos animados útiles.

Lo que falta no es capacidad de animación, sino estabilizar el contrato.

Ese contrato depende sobre todo de:

- empaquetado general,
- interfaz común,
- naming consistente,
- y documentación suficiente.
