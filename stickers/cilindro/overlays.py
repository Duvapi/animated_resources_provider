from __future__ import annotations

from manim import (
    BLACK,
    DashedLine,
    Dot,
    DoubleArrow,
    MathTex,
    RIGHT,
    UP,
    VGroup,
)


class CilindroDimensionOverlay(VGroup):
    """Overlay reusable para medidas de radio y altura."""

    def __init__(
        self,
        mechanism,
        height_measure_gap=0.45,
        label_scale=0.7,
        radius_dash_length=0.08,
        guide_dash_length=0.06,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.mechanism = mechanism
        self.height_measure_gap = height_measure_gap
        self.label_scale = label_scale
        self.radius_dash_length = radius_dash_length
        self.guide_dash_length = guide_dash_length

        self.add_updater(lambda mob: mob.become(self._build_overlay()))
        self.refresh_geometry()

    def _build_overlay(self) -> VGroup:
        points = self.mechanism.get_measurement_points()
        display_scale = self.mechanism.display_scale

        top_center = points["top_center"]
        bottom_center = points["bottom_center"]
        right_top = points["right_top"]
        right_bottom = points["right_bottom"]
        radius_end = points["radius_end"]

        center_dot = Dot(
            top_center,
            radius=0.045 * display_scale,
            color=BLACK,
        )
        radius_segment = DashedLine(
            top_center,
            radius_end,
            dash_length=self.radius_dash_length * display_scale,
            color=BLACK,
            stroke_width=3,
        )
        label_r = MathTex("r").scale(self.label_scale * display_scale)
        label_r.next_to(radius_segment, UP, buff=0.05)

        x_h = right_top[0] + self.height_measure_gap * display_scale
        top_measure_point = [x_h, top_center[1], 0]
        bottom_measure_point = [x_h, bottom_center[1], 0]

        flecha_h = DoubleArrow(
            bottom_measure_point,
            top_measure_point,
            buff=0,
            color="#263238",
            stroke_width=3.5,
            max_tip_length_to_length_ratio=0.08,
        )
        guia_top = DashedLine(
            right_top,
            top_measure_point,
            dash_length=self.guide_dash_length * display_scale,
            color="#263238",
            stroke_width=2,
        )
        guia_bottom = DashedLine(
            right_bottom,
            bottom_measure_point,
            dash_length=self.guide_dash_length * display_scale,
            color="#263238",
            stroke_width=2,
        )
        label_h = MathTex("h").scale(self.label_scale * display_scale)
        label_h.next_to(flecha_h, RIGHT, buff=0.08)

        return VGroup(
            center_dot,
            radius_segment,
            label_r,
            guia_top,
            guia_bottom,
            flecha_h,
            label_h,
        )

    def refresh_geometry(self):
        self.update(0)
        return self
