from pathlib import Path

import numpy as np
from manim import (
    BLUE_D,
    GRAY_B,
    GREEN_D,
    ORIGIN,
    RIGHT,
    TAU,
    VGroup,
    ValueTracker,
    WHITE,
    YELLOW_D,
    angle_of_vector,
    linear,
    rotate_vector,
)

from stickers.svg_hierarchy_mobject import HierarchicalSVGMobject


ASSET_PATH = (
    Path(__file__).resolve().parents[2]
    / "assets"
    / "source"
    / "biela_manivela"
    / "biela_manivela_original_v2.svg"
)


class BielaManivelaMechanism(VGroup):
    """Reusable visual and kinematic model for the crank-slider mechanism."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.svg = HierarchicalSVGMobject(str(ASSET_PATH))
        self._setup_elements()
        self._apply_styles()
        self.theta_tracker = ValueTracker(0.0)
        self.refresh_geometry()

    def _setup_elements(self):
        self.crank_group = self.svg.get_by_id("disco_manivela")
        self.disco = self.svg.get_by_id("disco")
        self.manivela = self.svg.get_by_id("manivela")
        self.manivela_pin = self.svg.get_by_id("manivela_pin")
        self.biela = self.svg.get_by_id("biela")
        self.piston = self.svg.get_by_id("piston")
        self.cilindro = self.svg.get_by_id("cilindro")
        self.piston_pin = self.svg.get_by_id("piston_pin")
        self.add(self.crank_group, self.biela, self.piston, self.cilindro)

    def _apply_styles(self):
        self.disco.set_stroke(color=GRAY_B, width=3.2)
        self.manivela.set_stroke(color=BLUE_D, width=3.2)
        self.manivela_pin.set_stroke(color=BLUE_D, width=2.6)
        self.biela.set_stroke(color=YELLOW_D, width=3.2)
        self.piston.set_stroke(color=WHITE, width=2.4)
        self.cilindro.set_stroke(color=GREEN_D, width=3.2)

    def _crank_pin_position(self, theta: float):
        return self.pivot + rotate_vector(self.crank_pin_offset, theta)

    def _slider_pin_position(self, theta: float):
        p1 = self._crank_pin_position(theta)
        dx = np.sqrt(max(self.rod_length**2 - (p1[1] - self.slider_axis_y) ** 2, 0))
        return np.array([p1[0] + dx, self.slider_axis_y, 0.0])

    def _update_crank(self, mob):
        mob.become(
            self.crank_template.copy().rotate(
                self.theta_tracker.get_value(),
                about_point=self.pivot,
            )
        )

    def _update_rod(self, mob):
        theta = self.theta_tracker.get_value()
        p1 = self._crank_pin_position(theta)
        p2 = self._slider_pin_position(theta)
        mob.become(
            self.rod_template.copy()
            .rotate(angle_of_vector(p2 - p1), about_point=ORIGIN)
            .move_to((p1 + p2) / 2)
        )

    def _update_piston(self, mob):
        theta = self.theta_tracker.get_value()
        p2 = self._slider_pin_position(theta)
        mob.become(self.piston_template.copy().move_to(p2 - self.piston_pin_offset))

    def refresh_geometry(self):
        current_theta = self.theta_tracker.get_value()

        self.crank_group.clear_updaters()
        self.biela.clear_updaters()
        self.piston.clear_updaters()

        pivot = self.disco.get_center()
        crank_pin = self.manivela_pin.get_center()
        slider_pin = self.piston_pin.get_center()
        rod_vector = slider_pin - crank_pin

        self.pivot = self.disco.get_center()
        self.crank_pin_offset = crank_pin - pivot
        self.crank_radius = np.linalg.norm(self.crank_pin_offset)
        self.rod_length = np.linalg.norm(rod_vector)
        self.piston_pin_offset = self.piston_pin.get_center() - self.piston.get_center()
        self.slider_axis_y = slider_pin[1]

        self.crank_template = self.crank_group.copy().rotate(
            -current_theta,
            about_point=pivot,
        )
        self.rod_template = self.biela.copy().rotate(
            -angle_of_vector(rod_vector),
            about_point=self.biela.get_center(),
        ).move_to(ORIGIN)
        self.piston_template = self.piston.copy().move_to(ORIGIN)

        self.crank_group.add_updater(self._update_crank)
        self.biela.add_updater(self._update_rod)
        self.piston.add_updater(self._update_piston)

        self.theta_tracker.set_value(current_theta)
        self.crank_group.update(0)
        self.biela.update(0)
        self.piston.update(0)
        return self

    def get_rotation_animation(self, revs=1, **kwargs):
        run_time = kwargs.pop("run_time", 4)
        rate_func = kwargs.pop("rate_func", linear)
        return self.theta_tracker.animate(
            run_time=run_time,
            rate_func=rate_func,
            **kwargs,
        ).set_value(self.theta_tracker.get_value() + revs * TAU)

    def get_pivot_point(self):
        return np.array(self.pivot)

    def get_crank_pin_point(self):
        return self._crank_pin_position(self.theta_tracker.get_value())

    def get_slider_pin_point(self):
        return self._slider_pin_position(self.theta_tracker.get_value())

    def get_slider_axis_y(self):
        return float(self.slider_axis_y)

    def get_theta(self):
        return float(self.theta_tracker.get_value())

    def get_horizontal_reference_point(self, length=1.0):
        return self.get_pivot_point() + RIGHT * length
