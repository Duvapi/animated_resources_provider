from pathlib import Path

from manim import WHITE, SVGMobject


_ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
_STICKERS_STATIC_DIR = _ASSETS_DIR / "stickers" / "static"


def _resolve_plane_path() -> Path:
    candidates = [
        _STICKERS_STATIC_DIR / "plane_1.svg",
        _ASSETS_DIR / "source" / "plane" / "plane.svg",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(
        "No se encontro plane_1.svg en assets/stickers/static ni plane.svg en assets."
    )


def create_plane_static_v1(scale=0.2, color=WHITE):
    sticker = SVGMobject(str(_resolve_plane_path()))
    sticker.set_color(color)
    sticker.scale(scale)
    return sticker
