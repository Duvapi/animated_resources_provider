from __future__ import annotations

from pathlib import Path

import numpy as np
from manim import ORIGIN, VGroup, ValueTracker, VectorizedPoint, AnimationGroup

from stickers.svg_hierarchy_mobject import HierarchicalSVGMobject


ASSET_PATH = (
    Path(__file__).resolve().parents[2]
    / "assets"
    / "source"
    / "cilindro"
    / "cilindro_vista_trimensional_plano_manim.svg"
)


class CilindroMechanism(VGroup):
    """Modelo visual reusable para un cilindro parametrizado sobre un SVG base."""

    def __init__(
        self,
        radius=1.0,
        height=2.0,
        center=ORIGIN,
        scale=1.0,
        x_scale=1.15,
        y_scale=0.85,
        ellipse_ratio=0.27,
        **kwargs,
    ):
        super().__init__(**kwargs)

        self.display_scale = scale
        self.x_scale = x_scale
        self.y_scale = y_scale
        self.ellipse_ratio = ellipse_ratio

        self.svg = HierarchicalSVGMobject(str(ASSET_PATH))
        self._setup_elements()
        self._capture_templates()

        self.anchor = VectorizedPoint(center)
        self.radius_tracker = ValueTracker(radius)
        self.height_tracker = ValueTracker(height)

        self.add(
            self.manto,
            self.base_relleno,
            self.base_visible,
            self.base_oculta,
            self.borde_izq,
            self.borde_der,
            self.tapa_relleno,
            self.tapa_contorno,
            self.anchor,
        )

        self.refresh_geometry()

    def _setup_elements(self):
        self.manto = self.svg.get_by_id("manto_cilindrico")
        self.base_relleno = self.svg.get_by_id("base_inferior_relleno")
        self.base_visible = self.svg.get_by_id("base_inferior_contorno_visible")
        self.base_oculta = self.svg.get_by_id("base_inferior_contorno_oculto")
        self.borde_izq = self.svg.get_by_id("borde_lateral_izquierdo")
        self.borde_der = self.svg.get_by_id("borde_lateral_derecho")
        self.tapa_relleno = self.svg.get_by_id("tapa_superior_relleno")
        self.tapa_contorno = self.svg.get_by_id("tapa_superior_contorno")

        self.anchor_top_center = self.svg.get_by_id("anchor_top_center")
        self.anchor_bottom_center = self.svg.get_by_id("anchor_bottom_center")
        self.anchor_left_mid = self.svg.get_by_id("anchor_left_mid")
        self.anchor_right_mid = self.svg.get_by_id("anchor_right_mid")

    def _capture_templates(self):
        self.manto_template = self.manto.copy()
        self.base_relleno_template = self.base_relleno.copy()
        self.base_visible_template = self.base_visible.copy()
        self.base_oculta_template = self.base_oculta.copy()
        self.borde_izq_template = self.borde_izq.copy()
        self.borde_der_template = self.borde_der.copy()
        self.tapa_relleno_template = self.tapa_relleno.copy()
        self.tapa_contorno_template = self.tapa_contorno.copy()

        self._base_top_center = np.array(self.anchor_top_center.get_center())
        self._base_bottom_center = np.array(self.anchor_bottom_center.get_center())
        self._base_left_mid = np.array(self.anchor_left_mid.get_center())
        self._base_right_mid = np.array(self.anchor_right_mid.get_center())
        self._manto_template_width = float(self.manto_template.width)
        self._manto_template_height = float(self.manto_template.height)
        self._base_relleno_template_width = float(self.base_relleno_template.width)
        self._base_relleno_template_height = float(self.base_relleno_template.height)
        self._base_visible_template_width = float(self.base_visible_template.width)
        self._base_visible_template_height = float(self.base_visible_template.height)
        self._base_oculta_template_width = float(self.base_oculta_template.width)
        self._base_oculta_template_height = float(self.base_oculta_template.height)
        self._tapa_relleno_template_width = float(self.tapa_relleno_template.width)
        self._tapa_relleno_template_height = float(self.tapa_relleno_template.height)
        self._tapa_contorno_template_width = float(self.tapa_contorno_template.width)
        self._tapa_contorno_template_height = float(self.tapa_contorno_template.height)

    def _scaled(self, value: float) -> float:
        return value * self.display_scale

    def _stretch_from_anchor(
        self,
        template,
        *,
        target_width: float,
        target_height: float,
        template_width: float,
        template_height: float,
        about_point: np.ndarray,
        target_center: np.ndarray,
    ):
        updated = template.copy()
        updated.stretch(target_width / template_width, 0, about_point=about_point)
        updated.stretch(target_height / template_height, 1, about_point=about_point)
        updated.shift(target_center - about_point)
        return updated

    def _geometry_state(self) -> dict[str, np.ndarray | float]:
        radius = self._scaled(self.get_radius())
        height = self._scaled(self.get_height())
        rx = self.x_scale * radius
        visual_height = self.y_scale * height
        ry = self.ellipse_ratio * rx

        center = self.anchor.get_center()
        cx, cy, _ = center
        top_y = cy + visual_height / 2
        bottom_y = cy - visual_height / 2

        return {
            "center": center,
            "cx": cx,
            "cy": cy,
            "rx": rx,
            "ry": ry,
            "visual_height": visual_height,
            "top_center": np.array([cx, top_y, 0]),
            "bottom_center": np.array([cx, bottom_y, 0]),
            "left_top": np.array([cx - rx, top_y, 0]),
            "right_top": np.array([cx + rx, top_y, 0]),
            "left_bottom": np.array([cx - rx, bottom_y, 0]),
            "right_bottom": np.array([cx + rx, bottom_y, 0]),
        }

    def _update_manto(self, mob):
        state = self._geometry_state()
        updated = self.manto_template.copy()
        updated.stretch(
            (2 * state["rx"]) / self._manto_template_width,
            0,
            about_point=self._base_top_center,
        )
        updated.stretch(
            (state["visual_height"] + state["ry"]) / self._manto_template_height,
            1,
            about_point=self._base_top_center,
        )
        updated.shift(state["top_center"] - self._base_top_center)
        mob.become(updated)

    def _update_base_relleno(self, mob):
        state = self._geometry_state()
        mob.become(
            self._stretch_from_anchor(
                self.base_relleno_template,
                target_width=2 * state["rx"],
                target_height=2 * state["ry"],
                template_width=self._base_relleno_template_width,
                template_height=self._base_relleno_template_height,
                about_point=self._base_bottom_center,
                target_center=state["bottom_center"],
            )
        )

    def _update_base_visible(self, mob):
        state = self._geometry_state()
        mob.become(
            self._stretch_from_anchor(
                self.base_visible_template,
                target_width=2 * state["rx"],
                target_height=state["ry"],
                template_width=self._base_visible_template_width,
                template_height=self._base_visible_template_height,
                about_point=self._base_bottom_center,
                target_center=state["bottom_center"],
            )
        )

    def _update_base_oculta(self, mob):
        state = self._geometry_state()
        mob.become(
            self._stretch_from_anchor(
                self.base_oculta_template,
                target_width=2 * state["rx"],
                target_height=state["ry"],
                template_width=self._base_oculta_template_width,
                template_height=self._base_oculta_template_height,
                about_point=self._base_bottom_center,
                target_center=state["bottom_center"],
            )
        )

    def _update_tapa_relleno(self, mob):
        state = self._geometry_state()
        mob.become(
            self._stretch_from_anchor(
                self.tapa_relleno_template,
                target_width=2 * state["rx"],
                target_height=2 * state["ry"],
                template_width=self._tapa_relleno_template_width,
                template_height=self._tapa_relleno_template_height,
                about_point=self._base_top_center,
                target_center=state["top_center"],
            )
        )

    def _update_tapa_contorno(self, mob):
        state = self._geometry_state()
        mob.become(
            self._stretch_from_anchor(
                self.tapa_contorno_template,
                target_width=2 * state["rx"],
                target_height=2 * state["ry"],
                template_width=self._tapa_contorno_template_width,
                template_height=self._tapa_contorno_template_height,
                about_point=self._base_top_center,
                target_center=state["top_center"],
            )
        )

    def _update_borde_izq(self, mob):
        state = self._geometry_state()
        mob.become(
            self.borde_izq_template.copy().put_start_and_end_on(
                state["left_top"],
                state["left_bottom"],
            )
        )

    def _update_borde_der(self, mob):
        state = self._geometry_state()
        mob.become(
            self.borde_der_template.copy().put_start_and_end_on(
                state["right_top"],
                state["right_bottom"],
            )
        )

    def refresh_geometry(self):
        current_radius = self.radius_tracker.get_value()
        current_height = self.height_tracker.get_value()

        self.manto.clear_updaters()
        self.base_relleno.clear_updaters()
        self.base_visible.clear_updaters()
        self.base_oculta.clear_updaters()
        self.borde_izq.clear_updaters()
        self.borde_der.clear_updaters()
        self.tapa_relleno.clear_updaters()
        self.tapa_contorno.clear_updaters()

        self.manto.add_updater(self._update_manto)
        self.base_relleno.add_updater(self._update_base_relleno)
        self.base_visible.add_updater(self._update_base_visible)
        self.base_oculta.add_updater(self._update_base_oculta)
        self.borde_izq.add_updater(self._update_borde_izq)
        self.borde_der.add_updater(self._update_borde_der)
        self.tapa_relleno.add_updater(self._update_tapa_relleno)
        self.tapa_contorno.add_updater(self._update_tapa_contorno)

        self.radius_tracker.set_value(current_radius)
        self.height_tracker.set_value(current_height)

        self.manto.update(0)
        self.base_relleno.update(0)
        self.base_visible.update(0)
        self.base_oculta.update(0)
        self.borde_izq.update(0)
        self.borde_der.update(0)
        self.tapa_relleno.update(0)
        self.tapa_contorno.update(0)
        return self

    def get_radius(self) -> float:
        return float(self.radius_tracker.get_value())

    def get_height(self) -> float:
        return float(self.height_tracker.get_value())

    def get_measurement_points(self) -> dict[str, np.ndarray]:
        state = self._geometry_state()
        return {
            "top_center": np.array(state["top_center"]),
            "bottom_center": np.array(state["bottom_center"]),
            "right_top": np.array(state["right_top"]),
            "right_bottom": np.array(state["right_bottom"]),
            "radius_end": np.array(state["top_center"] + np.array([state["rx"], 0, 0])),
        }

    def set_radius(self, radius: float):
        if radius <= 0:
            raise ValueError("El radio debe ser positivo.")
        self.radius_tracker.set_value(radius)
        return self.refresh_geometry()

    def set_height(self, height: float):
        if height <= 0:
            raise ValueError("La altura debe ser positiva.")
        self.height_tracker.set_value(height)
        return self.refresh_geometry()

    def set_dimensions(self, radius: float, height: float):
        if radius <= 0 or height <= 0:
            raise ValueError("Radio y altura deben ser positivos.")
        self.radius_tracker.set_value(radius)
        self.height_tracker.set_value(height)
        return self.refresh_geometry()

    def animate_to_dimensions(self, radius=None, height=None, **kwargs):
        animations = []
        if radius is not None:
            if radius <= 0:
                raise ValueError("El radio debe ser positivo.")
            animations.append(self.radius_tracker.animate(**kwargs).set_value(radius))
        if height is not None:
            if height <= 0:
                raise ValueError("La altura debe ser positiva.")
            animations.append(self.height_tracker.animate(**kwargs).set_value(height))
        if not animations:
            raise ValueError("Debes indicar al menos una dimensión a animar.")
        return AnimationGroup(*animations)
