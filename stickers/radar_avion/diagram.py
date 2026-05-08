import numpy as np
from manim import (
    BLUE,
    DOWN,
    GREEN,
    RED,
    RIGHT,
    UP,
    WHITE,
    YELLOW,
    Angle,
    DashedLine,
    Dot,
    Group,
    Line,
    MathTex,
    RightAngle,
    ValueTracker,
    always_redraw,
)


class RadarPlaneDiagram(Group):
    """Composite diagram that links a radar and a plane in a related-rates setup."""

    def __init__(self, altura=4, inicial_x=5, **kwargs):
        super().__init__(**kwargs)
        self.altura_val = altura
        self.x_tracker = ValueTracker(inicial_x)

        self._setup_components()
        self._setup_geometry()
        self._setup_labels()

    def _setup_components(self):
        from stickers.registry import StickerFactory

        self.radar = StickerFactory.create(
            "radar.frames.v1",
            scale=0.5,
            autoplay=False,
        )
        self.avion = StickerFactory.create("plane.static.v1", scale=0.2, color=BLUE)
        self.radar_punto_fijo = Dot(color=RED, radius=0.05)
        self.radar_punto_fijo.add_updater(
            lambda dot: dot.move_to(
                self.radar.get_center() + UP * (0.1 * self.radar.height)
            )
        )
        self.radar_punto_fijo.update()
        self.add(self.radar, self.avion, self.radar_punto_fijo)

    def _get_p_radar(self):
        point = self.radar_punto_fijo.get_center()
        return np.array([point[0], point[1], 0.0])

    def _get_p_avion(self):
        point = self._get_p_radar() + RIGHT * self.x_tracker.get_value() + UP * self.altura_val
        return np.array([point[0], point[1], 0.0])

    def _get_p_base(self):
        return np.array([self._get_p_avion()[0], self._get_p_radar()[1], 0.0])

    def _setup_geometry(self):
        self.linea_h = always_redraw(
            lambda: Line(self._get_p_radar(), self._get_p_base(), color=BLUE)
        )
        self.linea_v = always_redraw(
            lambda: DashedLine(self._get_p_base(), self._get_p_avion(), color=GREEN)
        )
        self.linea_s = always_redraw(
            lambda: Line(self._get_p_radar(), self._get_p_avion(), color=YELLOW)
        )

        self.angulo_recto = always_redraw(
            lambda: RightAngle(
                self.linea_h,
                self.linea_v,
                length=0.25,
                quadrant=(-1, 1),
            )
        )
        self.angulo_theta = always_redraw(
            lambda: Angle(self.linea_h, self.linea_s, radius=0.6, color=WHITE)
        )

        self.avion.move_to(self._get_p_avion())
        self.avion.add_updater(lambda mob: mob.move_to(self._get_p_avion()))
        self.add(
            self.linea_h,
            self.linea_v,
            self.linea_s,
            self.angulo_recto,
            self.angulo_theta,
        )

    def _setup_labels(self):
        self.etiqueta_x = always_redraw(
            lambda: MathTex("x(t)", color=BLUE)
            .scale(0.8)
            .move_to(self.linea_h.get_center() + DOWN * 0.35)
        )
        self.etiqueta_h = always_redraw(
            lambda: MathTex("h", color=GREEN)
            .scale(0.8)
            .move_to(self.linea_v.get_center() + RIGHT * 0.45)
        )
        self.etiqueta_s = always_redraw(
            lambda: MathTex("s(t)", color=YELLOW)
            .scale(0.8)
            .move_to(self.linea_s.get_center() + UP * 0.35)
        )

        def get_theta_pos():
            p_radar = self._get_p_radar()
            p_avion = self._get_p_avion()
            angle = np.arctan2(p_avion[1] - p_radar[1], p_avion[0] - p_radar[0]) / 2
            return p_radar + np.array([np.cos(angle), np.sin(angle), 0]) * 0.95

        self.etiqueta_theta = always_redraw(
            lambda: MathTex(r"\theta", color=WHITE)
            .scale(0.8)
            .move_to(get_theta_pos())
        )
        self.add(
            self.etiqueta_x,
            self.etiqueta_h,
            self.etiqueta_s,
            self.etiqueta_theta,
        )

    def get_movement_animation(self, target_x, **kwargs):
        return self.x_tracker.animate(**kwargs).set_value(target_x)
