from manim import VGroup, TAU
from stickers.lifecycle import LoopableStickerMixin

from stickers.biela_manivela.mechanism import BielaManivelaMechanism
from stickers.biela_manivela.overlays import (
    BielaManivelaAngleOverlay,
    BielaManivelaLabels,
)


class BielaManivelaSticker(VGroup, LoopableStickerMixin):
    def __init__(
        self,
        with_labels=False,
        label_config=None,
        with_angle_overlay=False,
        angle_overlay_config=None,
        **kwargs,
    ):
        super().__init__()

        self.mechanism = BielaManivelaMechanism(**kwargs)
        self.labels = None
        self.angle_overlay = None

        self.add(self.mechanism)

        if with_labels:
            label_config = label_config or {}
            self.labels = BielaManivelaLabels(self.mechanism, **label_config)
            self.add(self.labels)

        if with_angle_overlay:
            angle_overlay_config = angle_overlay_config or {}
            self.angle_overlay = BielaManivelaAngleOverlay(
                self.mechanism,
                **angle_overlay_config,
            )
            self.add(self.angle_overlay)

    def start_loop(self, speed=0.5):
        """Inicia la rotación continua (revoluciones por segundo)."""
        if not self.is_playing:
            self.mechanism.theta_tracker.add_updater(
                lambda m, dt: m.increment_value(dt * speed * TAU)
            )
            self._set_playing(True)
        return self

    def pause(self):
        self.mechanism.theta_tracker.clear_updaters()
        return self._set_playing(False)

    def get_rotation_animation(self, *args, **kwargs):
        return self.mechanism.get_rotation_animation(*args, **kwargs)

    def refresh_geometry(self):
        self.mechanism.refresh_geometry()
        return self

    def get_pivot_point(self):
        return self.mechanism.get_pivot_point()

    def get_crank_pin_point(self):
        return self.mechanism.get_crank_pin_point()

    def get_slider_pin_point(self):
        return self.mechanism.get_slider_pin_point()

    def get_slider_axis_y(self):
        return self.mechanism.get_slider_axis_y()

    def get_theta(self):
        return self.mechanism.get_theta()

    def get_horizontal_reference_point(self, length=1.0):
        return self.mechanism.get_horizontal_reference_point(length=length)


def create_biela_manivela_programmatic(
    with_labels=False,
    label_config=None,
    with_angle_overlay=False,
    angle_overlay_config=None,
    **kwargs,
):
    """Factory publica del sticker biela_manivela.programmatic.v1."""
    return BielaManivelaSticker(
        with_labels=with_labels,
        label_config=label_config,
        with_angle_overlay=with_angle_overlay,
        angle_overlay_config=angle_overlay_config,
        **kwargs,
    )
