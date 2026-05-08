from pathlib import Path

from manim import VGroup

from stickers.asset_animated_sticker import AnimatedFramesSticker
from stickers.cono.filling_cone import FillingCone
from stickers.cono.overlays import ConeDimensionOverlay


ASSETS_DIR = Path(__file__).resolve().parents[2] / "assets"
CONE_MANIFEST = ASSETS_DIR / "stickers" / "animated" / "cono_1" / "manifest.json"


class ConoSticker(VGroup):
    def __init__(
        self,
        with_dimension_overlay=False,
        overlay_config=None,
        **kwargs,
    ):
        super().__init__()
        self.cone = FillingCone(**kwargs)
        self.dimension_overlay = None

        self.add(self.cone)

        if with_dimension_overlay:
            overlay_config = overlay_config or {}
            self.dimension_overlay = ConeDimensionOverlay(
                self.cone,
                **overlay_config,
            )
            self.add(self.dimension_overlay)

    def get_filling_animation(self, *args, **kwargs):
        return self.cone.get_filling_animation(*args, **kwargs)


def create_cono_programmatic(
    with_dimension_overlay=False,
    overlay_config=None,
    **kwargs,
):
    """Factory para el recurso cono.programmatic.v1."""
    return ConoSticker(
        with_dimension_overlay=with_dimension_overlay,
        overlay_config=overlay_config,
        **kwargs,
    )


def create_cono_frames_v1(scale=None, autoplay=False):
    return AnimatedFramesSticker(CONE_MANIFEST, scale=scale, autoplay=autoplay)
