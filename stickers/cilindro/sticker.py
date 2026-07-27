from manim import VGroup

from stickers.cilindro.mechanism import CilindroMechanism
from stickers.cilindro.overlays import CilindroDimensionOverlay


class CilindroSticker(VGroup):
    def __init__(
        self,
        with_dimension_overlay=True,
        overlay_config=None,
        **kwargs,
    ):
        super().__init__()

        self.mechanism = CilindroMechanism(**kwargs)
        self.dimension_overlay = None

        self.add(self.mechanism)

        if with_dimension_overlay:
            overlay_config = overlay_config or {}
            self.dimension_overlay = CilindroDimensionOverlay(
                self.mechanism,
                **overlay_config,
            )
            self.add(self.dimension_overlay)

    def refresh_geometry(self):
        self.mechanism.refresh_geometry()
        if self.dimension_overlay is not None:
            self.dimension_overlay.refresh_geometry()
        return self

    def get_radius(self):
        return self.mechanism.get_radius()

    def get_height(self):
        return self.mechanism.get_height()

    def set_radius(self, radius: float):
        self.mechanism.set_radius(radius)
        return self

    def set_height(self, height: float):
        self.mechanism.set_height(height)
        return self

    def set_dimensions(self, radius: float, height: float):
        self.mechanism.set_dimensions(radius, height)
        return self

    def animate_to_dimensions(self, radius=None, height=None, **kwargs):
        return self.mechanism.animate_to_dimensions(
            radius=radius,
            height=height,
            **kwargs,
        )


def create_cilindro_programmatic_v1(
    with_dimension_overlay=True,
    overlay_config=None,
    **kwargs,
):
    """Factory publica del sticker cilindro.programmatic.v1."""
    return CilindroSticker(
        with_dimension_overlay=with_dimension_overlay,
        overlay_config=overlay_config,
        **kwargs,
    )
