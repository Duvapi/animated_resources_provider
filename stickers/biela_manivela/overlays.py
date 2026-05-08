import numpy as np
from manim import (
    DOWN,
    GOLD_D,
    GRAY_B,
    LEFT,
    RIGHT,
    TAU,
    UP,
    Arc,
    Line,
    MathTex,
    VGroup,
    always_redraw,
)


class BielaManivelaLabels(VGroup):
    def __init__(
        self,
        mechanism,
        show_o=True,
        show_a=True,
        show_b=True,
        scale_factor=0.4,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.mechanism = mechanism

        self.label_o = None
        self.label_a = None
        self.label_b = None

        if show_o:
            self.label_o = MathTex("O").scale(scale_factor)
            self.label_o.add_updater(
                lambda m: m.next_to(
                    self.mechanism.get_pivot_point(),
                    DOWN + LEFT,
                    buff=0.08,
                )
            )
            self.add(self.label_o)

        if show_a:
            self.label_a = MathTex("A").scale(scale_factor)
            self.label_a.add_updater(
                lambda m: m.next_to(
                    self.mechanism.get_crank_pin_point(),
                    UP,
                    buff=0.08,
                )
            )
            self.add(self.label_a)

        if show_b:
            self.label_b = MathTex("B").scale(scale_factor)
            self.label_b.add_updater(
                lambda m: m.next_to(
                    self.mechanism.get_slider_pin_point(),
                    RIGHT,
                    buff=0.15,
                )
            )
            self.add(self.label_b)


class BielaManivelaAngleOverlay(VGroup):
    def __init__(
        self,
        mechanism,
        radius=0.45,
        base_line_length=1.8,
        show_base_line=True,
        label_buff=0.14,
        arc_color=GOLD_D,
        base_line_color=GRAY_B,
        label_scale=0.55,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.mechanism = mechanism
        self.radius = radius
        self.base_line_length = base_line_length
        self.show_base_line = show_base_line
        self.label_buff = label_buff
        self.arc_color = arc_color
        self.base_line_color = base_line_color
        self.label_scale = label_scale

        self.base_line = always_redraw(self._build_base_line)
        self.theta_arc = always_redraw(self._build_theta_arc)
        self.theta_label = MathTex(r"\theta").scale(self.label_scale)
        self.theta_label.add_updater(self._update_theta_label)
        self._update_theta_label(self.theta_label)

        if self.show_base_line:
            self.add(self.base_line)

        self.add(self.theta_arc, self.theta_label)

    def _normalized_theta(self):
        return self.mechanism.get_theta() % TAU

    def _build_base_line(self):
        origin = self.mechanism.get_pivot_point()
        return Line(
            origin,
            origin + RIGHT * self.base_line_length,
            color=self.base_line_color,
            stroke_width=2.2,
        )

    def _build_theta_arc(self):
        origin = self.mechanism.get_pivot_point()
        return Arc(
            radius=self.radius,
            start_angle=0,
            angle=self._normalized_theta(),
            arc_center=origin,
            color=self.arc_color,
            stroke_width=3,
        )

    def _update_theta_label(self, mob):
        origin = self.mechanism.get_pivot_point()
        half_angle = self._normalized_theta() / 2
        direction = np.array([np.cos(half_angle), np.sin(half_angle), 0.0])
        mob.move_to(origin + direction * (self.radius + self.label_buff))
