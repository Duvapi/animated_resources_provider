from pathlib import Path

import numpy as np
from manim import BLUE, Polygon, SVGMobject, VGroup


_STICKERS_ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets" / "stickers"


def _fallback_avion(color=BLUE) -> VGroup:
    cuerpo = Polygon(
        np.array([-1.4, 0.0, 0.0]),
        np.array([0.2, 0.0, 0.0]),
        np.array([1.7, 0.35, 0.0]),
        np.array([2.1, 0.2, 0.0]),
        np.array([1.5, 0.0, 0.0]),
        np.array([2.1, -0.2, 0.0]),
        np.array([1.7, -0.35, 0.0]),
        np.array([0.2, 0.0, 0.0]),
        color=color,
        fill_opacity=1,
    )
    ala_superior = Polygon(
        np.array([-0.3, 0.0, 0.0]),
        np.array([0.6, 0.7, 0.0]),
        np.array([1.0, 0.7, 0.0]),
        np.array([0.35, 0.0, 0.0]),
        color=color,
        fill_opacity=1,
    )
    ala_inferior = Polygon(
        np.array([-0.3, 0.0, 0.0]),
        np.array([0.6, -0.7, 0.0]),
        np.array([1.0, -0.7, 0.0]),
        np.array([0.35, 0.0, 0.0]),
        color=color,
        fill_opacity=1,
    )
    cola_superior = Polygon(
        np.array([-1.2, 0.0, 0.0]),
        np.array([-1.6, 0.45, 0.0]),
        np.array([-1.0, 0.45, 0.0]),
        np.array([-0.7, 0.0, 0.0]),
        color=color,
        fill_opacity=1,
    )
    cola_inferior = Polygon(
        np.array([-1.2, 0.0, 0.0]),
        np.array([-1.6, -0.45, 0.0]),
        np.array([-1.0, -0.45, 0.0]),
        np.array([-0.7, 0.0, 0.0]),
        color=color,
        fill_opacity=1,
    )
    return VGroup(cuerpo, ala_superior, ala_inferior, cola_superior, cola_inferior).set_color(color)


def create_avion_static_v1(scale=0.3, color=BLUE):
    sticker_path = _STICKERS_ASSETS_DIR / "static" / "avion_1.svg"
    if sticker_path.exists():
        sticker = SVGMobject(str(sticker_path))
        sticker.set_color(color)
    else:
        sticker = _fallback_avion(color=color)
    sticker.scale(scale)
    return sticker
