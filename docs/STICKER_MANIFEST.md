# Contrato de `manifest.json` para stickers por frames

## Objetivo

Definir un formato estable para los assets animados consumidos por `AnimatedFramesSticker`.

El manifest describe:

- identidad del asset,
- velocidad de reproducción,
- comportamiento de loop,
- escala por defecto,
- y cómo resolver los frames.

## Formato mínimo

```json
{
  "version": 1,
  "name": "radar_1",
  "fps": 15,
  "loop": true,
  "default_scale": 0.75,
  "frame_glob": "frames/frame_*.png"
}
```

## Claves requeridas

- `version`
  Versión del contrato. Actualmente sólo se soporta `1`.

- `name`
  Nombre lógico del asset. Debe ser `string` no vacío.

- `fps`
  Frames por segundo. Debe ser número positivo.

- `loop`
  Indica si la reproducción debe reiniciarse al llegar al final. Debe ser booleano.

- `default_scale`
  Escala por defecto aplicada por el loader cuando el consumidor no pasa `scale`.

## Resolución de frames

El manifest debe definir exactamente una de estas dos opciones:

- `frame_glob`
  Patrón relativo al directorio del manifest.

- `frames`
  Lista explícita de rutas relativas.

No se permite definir ambas a la vez ni omitir ambas.

## Claves opcionales

- `start_index`
  Entero `>= 0`. Permite recortar el inicio de la secuencia lógica.

- `end_index`
  Entero `>= 0`. Marca el límite exclusivo superior de la secuencia lógica.

## Ejemplo con rango

```json
{
  "version": 1,
  "name": "radar_1",
  "fps": 15,
  "loop": true,
  "default_scale": 0.75,
  "start_index": 12,
  "frame_glob": "frames/frame_*.png"
}
```

## Validaciones actuales del loader

`AnimatedFramesSticker` falla temprano si:

- faltan claves requeridas,
- `version` no es soportada,
- `fps` o `default_scale` no son positivos,
- `loop` no es booleano,
- `name` es vacío,
- `start_index` o `end_index` no son enteros válidos,
- `frames` y `frame_glob` están ambos presentes o ambos ausentes,
- `frames` no es una lista válida,
- faltan archivos de frames explícitos,
- o el rango final de frames es inválido.

## Relación con el builder

El builder genérico:

- [build_sticker_asset.py](../scripts/build_sticker_asset.py)

escribe manifests compatibles con este contrato.

