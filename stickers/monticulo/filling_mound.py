from pathlib import Path

from manim import (
    BOLD,
    LEFT,
    PI,
    UP,
    WHITE,
    GOLD_A,
    GOLD_D,
    GOLD_E,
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
    / "cono_monticulo.svg"
)


class FillingMound(VGroup):
    """Reusable sand mound with a growth animation driven by volume."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.monticulo_svg = HierarchicalSVGMobject(str(ASSET_PATH))
        self._setup_elements()
        self._apply_styles()
        self._setup_logic()
        self.add(
            self.monticulo_svg,
            self.grupo_monticulo,
            self.label_h,
            self.label_r,
        )

    def _setup_elements(self):
        def get_by_any_id(mob, *ids):
            for element_id in ids:
                try:
                    return mob.get_by_id(element_id)
                except KeyError:
                    pass
            raise KeyError(f"No ids found: {ids}")

        self.liquido = self.monticulo_svg.get_by_id("liquido")
        self.monticulo_contorno = self.monticulo_svg.get_by_id("monticulo_contorno")
        self.monticulo_super = self.monticulo_svg.get_by_id("monticulo_super")
        self.dims = get_by_any_id(self.monticulo_svg, "dimenciones", "dimensiones")
        self.altura = self.monticulo_svg.get_by_id("altura")
        self.radio = self.monticulo_svg.get_by_id("radio")

        self._orient_mound_upward()

        self.label_h = Text("h", color=WHITE, weight=BOLD).scale(0.4)
        self.label_r = Text("r", color=WHITE, weight=BOLD).scale(0.4)

        self.grupo_monticulo = VGroup(self.liquido, self.dims)
        self.base_anchor = self._get_base_anchor()
        self._update_label_positions()

    def _get_base_anchor(self):
        points = self.monticulo_contorno.get_points()
        lower_point = points[points[:, 1].argmin()]
        return lower_point.copy()

    def _orient_mound_upward(self):
        center = self.monticulo_svg.get_center()
        self.liquido.rotate(PI, about_point=center)
        self.dims.rotate(PI, about_point=center)

    def _update_label_positions(self):
        self.label_h.next_to(self.altura, LEFT, buff=0.08)
        self.label_r.next_to(self.radio, UP, buff=0.08)

    def _apply_styles(self):
        self.monticulo_contorno.set_fill(color=GOLD_D, opacity=0.85).set_stroke(
            color=GOLD_E,
            width=1.8,
            opacity=0.95,
        )
        self.monticulo_super.set_fill(color=GOLD_A, opacity=0.95).set_stroke(
            color=GOLD_D,
            width=1.4,
            opacity=0.95,
        )
        self.altura.set_stroke(color=WHITE, width=2, opacity=0.9)
        self.radio.set_stroke(color=WHITE, width=2, opacity=0.9)
        self.label_h.set_opacity(0)
        self.label_r.set_opacity(0)

    def _setup_logic(self):
        self.progress = ValueTracker(1.0)
        self.escala_min = 0.01
        self._state_captured = False

        def update_mound(mob):
            if not self._state_captured:
                mob.save_state()
                self._state_captured = True

            progress = self.progress.get_value()
            scale_factor = progress ** (1 / 3) if progress > 0 else 0.0
            alpha = self.escala_min + (1.0 - self.escala_min) * scale_factor
            mob.restore().scale(alpha, about_point=self.base_anchor)

            self.label_h.set_opacity(progress)
            self.label_r.set_opacity(progress)
            self._update_label_positions()

        self.grupo_monticulo.add_updater(update_mound)

    def get_filling_animation(self, **kwargs):
        run_time = kwargs.pop("run_time", 4.0)
        rate_func = kwargs.pop("rate_func", linear)
        self.progress.set_value(0.0)
        return self.progress.animate(
            run_time=run_time,
            rate_func=rate_func,
            **kwargs,
        ).set_value(1.0)
