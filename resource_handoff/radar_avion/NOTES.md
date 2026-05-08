# Radar Avion Handoff

Este directorio define el handoff portable del recurso compuesto `radar_avion`.

Este handoff se trata como `cerrado`:

- incluye la capa propia del recurso compuesto,
- incluye el recurso base `radar` por frames,
- e incluye la dependencia `plane` static mínima para reconstrucción.

El bundle se genera con:

```powershell
python scripts/build_resource_handoff.py --resource radar_avion
```

La salida se escribe en:

- `resource_handoff/radar_avion/build/radar_avion_programmatic_handoff.zip`
