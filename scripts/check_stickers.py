from __future__ import annotations

import json
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from stickers import StickerFactory
from stickers.asset_animated_sticker import AnimatedFramesSticker


RADAR_MANIFEST = REPO_ROOT / "assets" / "stickers" / "animated" / "radar_1" / "manifest.json"
CONE_MANIFEST = REPO_ROOT / "assets" / "stickers" / "animated" / "cono_1" / "manifest.json"


def check_registry() -> None:
    StickerFactory.validate_registry()


def check_manifest_load() -> None:
    manifests = [
        ("radar", RADAR_MANIFEST),
        ("cono", CONE_MANIFEST),
    ]
    for name, manifest_path in manifests:
        sticker = AnimatedFramesSticker(manifest_path)
        if not sticker.frame_paths:
            raise AssertionError(f"El manifest de {name} no resolvio frames.")


def check_manifest_validation() -> None:
    tmp_dir = REPO_ROOT / ".tmp_check_stickers"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    bad_manifest = tmp_dir / "manifest.json"
    bad_manifest.write_text(
        json.dumps(
            {
                "version": 1,
                "name": "bad",
                "fps": 15,
                "loop": True,
                "default_scale": 1.0,
            }
        ),
        encoding="utf-8",
    )
    try:
        try:
            AnimatedFramesSticker(bad_manifest)
        except ValueError:
            return
        raise AssertionError("El loader acepto un manifest invalido.")
    finally:
        if bad_manifest.exists():
            bad_manifest.unlink()
        if tmp_dir.exists():
            tmp_dir.rmdir()


def check_registry_resolution() -> None:
    expected = [
        "biela_manivela.programmatic.v1",
        "cilindro.programmatic.v1",
        "cilindro.static.v1",
        "cono.frames.v1",
        "radar.frames.v1",
        "radar.programmatic.v1",
        "plane.static.v1",
        "avion.static.v1",
    ]
    for canonical_id in expected:
        resolved = StickerFactory.resolve_id(canonical_id)
        if resolved != canonical_id:
            raise AssertionError(
                f"Id canonico mal resuelto: {canonical_id} -> {resolved}"
            )


def check_legacy_ids_rejected() -> None:
    legacy_ids = [
        "radar_asset_anim_1",
        "radar_anim_1",
        "plane_1",
        "avion_1",
    ]
    for legacy_id in legacy_ids:
        try:
            StickerFactory.resolve_id(legacy_id)
        except ValueError:
            continue
        raise AssertionError(f"El id legacy sigue siendo aceptado: {legacy_id}")


def check_basic_creation() -> None:
    ids = [
        "biela_manivela.programmatic.v1",
        "cilindro.programmatic.v1",
        "cilindro.static.v1",
        "cono.frames.v1",
        "radar.frames.v1",
        "radar.programmatic.v1",
        "radar.static.v1",
        "plane.static.v1",
        "avion.static.v1",
    ]
    for sticker_id in ids:
        StickerFactory.create(sticker_id)


def main() -> int:
    checks = [
        ("registry", check_registry),
        ("manifest-load", check_manifest_load),
        ("manifest-validation", check_manifest_validation),
        ("registry-resolution", check_registry_resolution),
        ("legacy-rejected", check_legacy_ids_rejected),
        ("basic-creation", check_basic_creation),
    ]

    for name, fn in checks:
        fn()
        print(f"[ok] {name}")

    print("Sticker infrastructure checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
