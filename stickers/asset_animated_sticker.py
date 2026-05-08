import json
from pathlib import Path

from manim import Group, ImageMobject

from stickers.lifecycle import LoopableStickerMixin

MANIFEST_VERSION = 1
REQUIRED_MANIFEST_KEYS = {
    "version",
    "name",
    "fps",
    "loop",
    "default_scale",
}


class AnimatedFramesSticker(LoopableStickerMixin, Group):
    def __init__(self, manifest_path: str | Path, scale: float | None = None, autoplay: bool = False):
        super().__init__()

        manifest_file = Path(manifest_path).resolve()
        if not manifest_file.exists():
            raise FileNotFoundError(f"Manifest no encontrado: {manifest_file}")

        self.manifest = self._load_manifest(manifest_file)
        self.base_dir = manifest_file.parent
        self.fps = float(self.manifest.get("fps", 12))
        self.loop = bool(self.manifest.get("loop", True))
        self.default_scale = float(self.manifest.get("default_scale", 1.0))
        self.start_index = int(self.manifest.get("start_index", 0))
        self.end_index = self.manifest.get("end_index")
        if self.end_index is not None:
            self.end_index = int(self.end_index)
        self.frame_paths = self._resolve_frame_paths()

        if not self.frame_paths:
            raise ValueError(f"No hay frames en {self.base_dir}")

        self.frames = [ImageMobject(str(path)) for path in self.frame_paths]
        sticker_scale = self.default_scale if scale is None else scale
        for frame in self.frames:
            frame.scale(sticker_scale)

        self._frame_index = 0
        self._time_acc = 0.0
        self._playing = False
        self._seconds_per_frame = 1.0 / self.fps if self.fps > 0 else 1.0 / 12.0

        self.display = self.frames[0].copy()
        self.add(self.display)

        if autoplay:
            self.start_loop()

    def _load_manifest(self, manifest_file: Path) -> dict:
        with manifest_file.open("r", encoding="utf-8") as fh:
            manifest = json.load(fh)
        self._validate_manifest(manifest, manifest_file)
        return manifest

    def _validate_manifest(self, manifest: dict, manifest_file: Path):
        if not isinstance(manifest, dict):
            raise ValueError(f"Manifest invalido en {manifest_file}: debe ser un objeto JSON.")

        missing_keys = sorted(REQUIRED_MANIFEST_KEYS - set(manifest))
        if missing_keys:
            raise ValueError(
                f"Manifest invalido en {manifest_file}: faltan claves requeridas {missing_keys}."
            )

        version = manifest["version"]
        if version != MANIFEST_VERSION:
            raise ValueError(
                f"Manifest invalido en {manifest_file}: version={version} no soportada. "
                f"Se esperaba version={MANIFEST_VERSION}."
            )

        name = manifest["name"]
        if not isinstance(name, str) or not name.strip():
            raise ValueError(
                f"Manifest invalido en {manifest_file}: 'name' debe ser un string no vacio."
            )

        fps = manifest["fps"]
        if not isinstance(fps, (int, float)) or isinstance(fps, bool) or fps <= 0:
            raise ValueError(
                f"Manifest invalido en {manifest_file}: 'fps' debe ser un numero positivo."
            )

        loop = manifest["loop"]
        if not isinstance(loop, bool):
            raise ValueError(
                f"Manifest invalido en {manifest_file}: 'loop' debe ser booleano."
            )

        default_scale = manifest["default_scale"]
        if (
            not isinstance(default_scale, (int, float))
            or isinstance(default_scale, bool)
            or default_scale <= 0
        ):
            raise ValueError(
                f"Manifest invalido en {manifest_file}: 'default_scale' debe ser un numero positivo."
            )

        has_frames = "frames" in manifest
        has_frame_glob = "frame_glob" in manifest
        if has_frames == has_frame_glob:
            raise ValueError(
                f"Manifest invalido en {manifest_file}: debe definir exactamente uno de "
                "'frames' o 'frame_glob'."
            )

        if has_frames:
            frames = manifest["frames"]
            if not isinstance(frames, list) or not frames:
                raise ValueError(
                    f"Manifest invalido en {manifest_file}: 'frames' debe ser una lista no vacia."
                )
            if not all(isinstance(frame, str) and frame.strip() for frame in frames):
                raise ValueError(
                    f"Manifest invalido en {manifest_file}: todos los elementos de 'frames' "
                    "deben ser strings no vacios."
                )

        if has_frame_glob:
            frame_glob = manifest["frame_glob"]
            if not isinstance(frame_glob, str) or not frame_glob.strip():
                raise ValueError(
                    f"Manifest invalido en {manifest_file}: 'frame_glob' debe ser un string no vacio."
                )

        for optional_key in ("start_index", "end_index"):
            if optional_key not in manifest:
                continue
            value = manifest[optional_key]
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                raise ValueError(
                    f"Manifest invalido en {manifest_file}: '{optional_key}' debe ser un entero >= 0."
                )

    def _resolve_frame_paths(self) -> list[Path]:
        explicit_frames = self.manifest.get("frames")
        if explicit_frames:
            frame_paths = [self.base_dir / frame for frame in explicit_frames]
            missing_paths = [path for path in frame_paths if not path.exists()]
            if missing_paths:
                missing = ", ".join(str(path) for path in missing_paths[:3])
                suffix = "" if len(missing_paths) <= 3 else ", ..."
                raise FileNotFoundError(
                    f"Manifest invalido en {self.base_dir}: faltan frames explicitos [{missing}{suffix}]"
                )
        else:
            frame_glob = self.manifest["frame_glob"]
            frame_paths = sorted(self.base_dir.glob(frame_glob))

        start = max(0, self.start_index)
        end = self.end_index
        if end is not None and end <= start:
            raise ValueError(
                f"Rango de frames invalido: start_index={start}, end_index={end}"
            )
        return frame_paths[start:end]

    def _set_frame(self, idx: int):
        if idx == self._frame_index:
            return
        center = self.display.get_center()
        self.display.become(self.frames[idx].copy())
        self.display.move_to(center)
        self._frame_index = idx

    def _on_update(self, _mob, dt: float):
        if not self._playing:
            return
        self._time_acc += dt
        frame_steps = int(self._time_acc / self._seconds_per_frame)
        if frame_steps <= 0:
            return

        self._time_acc -= frame_steps * self._seconds_per_frame
        target_idx = self._frame_index + frame_steps

        if self.loop:
            target_idx %= len(self.frames)
            self._set_frame(target_idx)
            return

        if target_idx >= len(self.frames):
            self._set_frame(len(self.frames) - 1)
            self.pause()
            return

        self._set_frame(target_idx)

    def start_loop(self):
        if self.is_playing:
            return self
        self._set_playing(True)
        self.add_updater(self._on_update)
        return self

    def pause(self):
        self._set_playing(False)
        self.remove_updater(self._on_update)
        return self

    def reset(self):
        self._time_acc = 0.0
        self._set_frame(0)
        return self
