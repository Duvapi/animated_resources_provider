from pathlib import Path

from manim import (
    BLUE_A,
    BLUE_D,
    BLUE_E,
    BOLD,
    LEFT,
    UP,
    WHITE,
    Text,
    VGroup,
    ValueTracker,
    linear,
)

from stickers.svg_hierarchy_mobject import HierarchicalSVGMobject


ASSET_PATH = (
    Path(__file__).resolve().parents[2]
    / "assets"
    / "source"
    / "cono"
    / "cono_llenado.svg"
)


class FillingCone(VGroup):
    """Reusable cone with a physically-inspired filling animation."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.show_internal_labels = True
        self.dimension_overlay_enabled = False
        self.cono_svg = HierarchicalSVGMobject(str(ASSET_PATH))
        self._setup_elements()
        self._apply_styles()
        self._setup_logic()
        self.add(self.cono_svg, self.grupo_llenado, self.label_h, self.label_r)

    def _setup_elements(self):
        def get_by_any_id(mob, *ids):
            for element_id in ids:
                try:
                    return mob.get_by_id(element_id)
                except KeyError:
                    pass
            raise KeyError(f"No ids found: {ids}")

        self.contorno = self.cono_svg.get_by_id("contorno_cono")
        self.elipse = self.cono_svg.get_by_id("elipse")
        self.l_izq = self.cono_svg.get_by_id("l_izq")
        self.l_der = self.cono_svg.get_by_id("l_der")
        self.dims = get_by_any_id(self.cono_svg, "dimenciones", "dimensiones")
        self.altura = self.cono_svg.get_by_id("altura")
        self.radio = self.cono_svg.get_by_id("radio")
        self.liquido = self.cono_svg.get_by_id("liquido")
        self.liq_super = self.cono_svg.get_by_id("liq_super")
        self.liq_contorno = self.cono_svg.get_by_id("liq_contorno")

        self.label_h = Text("h", color=WHITE, weight=BOLD).scale(0.4)
        self.label_r = Text("r", color=WHITE, weight=BOLD).scale(0.4)
        self.label_h.next_to(self.altura, LEFT, buff=0.08)
        self.label_r.next_to(self.radio, UP, buff=0.08)

        self.grupo_llenado = VGroup(self.liquido, self.dims)
        self.grupo_llenado.scale(1.5, about_point=self.vertice)

        points = self.liq_contorno.get_points()
        lower_liquid_point = points[points[:, 1].argmin()]
        self.grupo_llenado.shift(self.vertice - lower_liquid_point)
        self._update_label_positions()

    @property
    def vertice(self):
        left_start = self.l_izq.get_start()
        left_end = self.l_izq.get_end()
        right_start = self.l_der.get_start()
        right_end = self.l_der.get_end()
        p1 = left_start if left_start[1] < left_end[1] else left_end
        p2 = right_start if right_start[1] < right_end[1] else right_end
        return 0.5 * (p1 + p2)

    def _update_label_positions(self):
        self.label_h.next_to(self.altura, LEFT, buff=0.08)
        self.label_r.next_to(self.radio, UP, buff=0.08)

    def get_outer_height_segment(self):
        return self.vertice.copy(), self.elipse.get_center().copy()

    def get_outer_radius_segment(self):
        start = self.elipse.get_center().copy()
        end = self.elipse.get_right().copy()
        end[1] = start[1]
        return start, end

    def get_inner_height_segment(self):
        return self.altura.get_start().copy(), self.altura.get_end().copy()

    def get_inner_radius_segment(self):
        return self.radio.get_start().copy(), self.radio.get_end().copy()

    def get_dimension_overlay_opacity(self):
        if not self.dimension_overlay_enabled:
            return 0.0
        return self.progress.get_value()

    def _apply_styles(self):
        self.elipse.set_stroke(width=3, color=WHITE)
        self.l_izq.set_stroke(color=WHITE, width=3).set_fill(opacity=0)
        self.l_der.set_stroke(color=WHITE, width=3).set_fill(opacity=0)
        self.liq_contorno.set_fill(color=BLUE_D, opacity=0.55).set_stroke(
            color=BLUE_E,
            width=1.5,
            opacity=0.8,
        )
        self.liq_super.set_fill(color=BLUE_E, opacity=0.7).set_stroke(
            color=BLUE_A,
            width=1.3,
            opacity=0.9,
        )
        self.altura.set_stroke(color=WHITE, width=2, opacity=0.9)
        self.radio.set_stroke(color=WHITE, width=2, opacity=0.9)
        self.label_h.set_opacity(0)
        self.label_r.set_opacity(0)

    def _setup_logic(self):
        self.progress = ValueTracker(1.0)
        self.escala_min = 0.01
        self._state_captured = False

        def update_filling(mob):
            if not self._state_captured:
                mob.save_state()
                self._state_captured = True

            progress = self.progress.get_value()
            scale_factor = progress ** (1 / 3) if progress > 0 else 0.0
            alpha = self.escala_min + (1.0 - self.escala_min) * scale_factor
            mob.restore().scale(alpha, about_point=self.vertice)

            label_opacity = progress if self.show_internal_labels else 0.0
            self.label_h.set_opacity(label_opacity)
            self.label_r.set_opacity(label_opacity)
            self._update_label_positions()

        self.grupo_llenado.add_updater(update_filling)

    def get_filling_animation(self, **kwargs):
        run_time = kwargs.pop("run_time", 4.0)
        rate_func = kwargs.pop("rate_func", linear)
        self.dimension_overlay_enabled = True
        self.progress.set_value(0.0)
        return self.progress.animate(run_time=run_time, rate_func=rate_func, **kwargs).set_value(1.0)
