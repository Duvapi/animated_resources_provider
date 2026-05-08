# Cigarrin Handoff

Este directorio define el handoff portable del recurso `cigarrin`.

Archivos principales:

- `manifest.json`
  Lista exhaustiva de archivos necesarios para transferir el recurso.

El bundle se genera con:

```powershell
python scripts/build_resource_handoff.py --resource cigarrin
```

Compatibilidad historica:

```powershell
python scripts/pack_cigarrin_bundle.py
```

La salida se escribe en:

- `resource_handoff/cigarrin/build/cigarrin_animation_bundle.zip`

Este bundle sirve para continuidad de trabajo entre chats o agentes. No reemplaza el packaging normal de assets ni el registro del recurso en el backend.
