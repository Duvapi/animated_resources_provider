from __future__ import annotations

from pathlib import Path

from manim import SVGMobject


_ASSETS_DIR = Path(__file__).resolve().parents[2] / "assets"
_STICKERS_STATIC_DIR = _ASSETS_DIR / "stickers" / "static"


def _resolve_cilindro_path() -> Path:
    candidates = [
        _STICKERS_STATIC_DIR / "cilindro_1.svg",
        _ASSETS_DIR / "source" / "cilindro" / "cilindro_vista_trimensional_plano_manim.svg",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(
        "No se encontro cilindro_1.svg en assets/stickers/static ni el SVG fuente en assets/source/cilindro."
    )


def create_cilindro_static_v1(scale=0.45):
    sticker = SVGMobject(str(_resolve_cilindro_path()))
    sticker.scale(scale)
    return sticker
