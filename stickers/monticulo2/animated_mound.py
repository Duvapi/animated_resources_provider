from pathlib import Path

import numpy as np
from manim import (
    BLACK,
    BOLD,
    BLUE_B,
    GREEN_B,
    LEFT,
    RED_B,
    RIGHT,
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
    / "monticulo_arena_cono_perfecto.svg"
)


class AnimatedMound(VGroup):
    """Sand mound sticker with ground, texture and dimensional guides."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.monticulo_svg = HierarchicalSVGMobject(str(ASSET_PATH))
        self._setup_elements()
        self._apply_styles()
        self._setup_logic()
        self.add(
            self.static_group,
            self.animated_group,
            self.reference_group,
            self.label_h,
            self.label_r,
            self.label_s,
        )

    def _setup_elements(self):
        def maybe_get_by_id(element_id):
            try:
                return self.monticulo_svg.get_by_id(element_id)
            except KeyError:
                return None

        self.suelo = self.monticulo_svg.get_by_id("suelo")
        self.sombra = self.monticulo_svg.get_by_id("sombra_monticulo")
        self.relleno = self.monticulo_svg.get_by_id("monticulo_relleno")
        self.borde = self.monticulo_svg.get_by_id("borde_monticulo")
        self.textura_1 = maybe_get_by_id("curva_textura_1")
        self.textura_2 = maybe_get_by_id("curva_textura_2")
        self.granos = maybe_get_by_id("granos_arena")
        self.altura = self.monticulo_svg.get_by_id("altura_h")
        self.radio = self.monticulo_svg.get_by_id("radio_r")
        self.generatriz = self.monticulo_svg.get_by_id("generatriz_s")
        self.punto_cima = self.monticulo_svg.get_by_id("punto_cima")
        self.punto_base = self.monticulo_svg.get_by_id("punto_base_centro")

        self.static_group = VGroup(self.suelo)
        mound_parts = [self.sombra, self.relleno, self.borde]
        for optional_part in (self.textura_1, self.textura_2, self.granos):
            if optional_part is not None:
                mound_parts.append(optional_part)
        self.mound_group = VGroup(*mound_parts)
        self.guides_group = VGroup(
            self.altura,
            self.radio,
            self.generatriz,
        )
        self.reference_group = VGroup(self.punto_cima, self.punto_base)
        self.animated_group = VGroup(self.mound_group, self.guides_group)

        self._build_labels()

    def _build_labels(self):
        self.label_h = self._make_label("h")
        self.label_r = self._make_label("r")
        self.label_s = self._make_label("s")
        self._update_label_positions()

    def _make_label(self, text):
        label = Text(text, color=WHITE, weight=BOLD).scale(0.35)
        label.set_stroke(color=BLACK, width=5, opacity=1.0, background=True)
        label.set_z_index(20)
        return label

    def _midpoint_offset(self, line, fallback_direction, buff=0.12):
        vector = line.get_end() - line.get_start()
        perpendicular = np.array([-vector[1], vector[0], 0.0])
        norm = np.linalg.norm(perpendicular)
        if norm < 1e-6:
            return fallback_direction * buff
        return perpendicular / norm * buff

    def _update_label_positions(self):
        self.label_h.move_to(
            self.altura.get_center() + self._midpoint_offset(self.altura, LEFT)
        )
        self.label_r.move_to(
            self.radio.get_center() + self._midpoint_offset(self.radio, UP)
        )
        self.label_s.move_to(
            self.generatriz.get_center() + self._midpoint_offset(self.generatriz, UP)
        )

    def _apply_styles(self):
        self.static_group.set_z_index(0)
        self.mound_group.set_z_index(5)
        self.guides_group.set_z_index(10)
        self.reference_group.set_z_index(-1)

        self.suelo.set_stroke(color=WHITE, width=3.5, opacity=0.75)
        self.sombra.set_stroke(opacity=0)
        self.sombra.set_fill(opacity=0.0)
        self.relleno.set_fill(color="#d9ad5b", opacity=0.95).set_stroke(opacity=0)

        self.borde.set_stroke(color="#8c6239", width=3, opacity=0.95)
        if self.textura_1 is not None:
            self.textura_1.set_stroke(color="#fff0bd", width=2.2, opacity=0.45)
        if self.textura_2 is not None:
            self.textura_2.set_stroke(color="#a87832", width=2.2, opacity=0.35)
        if self.granos is not None:
            self.granos.set_fill(color="#8c6239", opacity=0.0).set_stroke(opacity=0)

        self.altura.set_stroke(color=BLUE_B, width=2.5, opacity=0.0)
        self.radio.set_stroke(color=RED_B, width=2.5, opacity=0.0)
        self.generatriz.set_stroke(color=GREEN_B, width=2.2, opacity=0.0)
        self.punto_cima.set_fill(opacity=0).set_stroke(opacity=0)
        self.punto_base.set_fill(opacity=0).set_stroke(opacity=0)

        self.label_h.set_opacity(0)
        self.label_r.set_opacity(0)
        self.label_s.set_opacity(0)

    def _put_non_degenerate_segment(self, mob, start, end, fallback_direction):
        direction = end - start
        if np.linalg.norm(direction) < 1e-6:
            fallback_norm = np.linalg.norm(fallback_direction)
            if fallback_norm < 1e-6:
                fallback_direction = UP
            else:
                fallback_direction = fallback_direction / fallback_norm
            end = start + fallback_direction * 1e-3
        mob.put_start_and_end_on(start, end)

    def _setup_logic(self):
        self.progress = ValueTracker(1.0)
        self.min_scale_x = 0.18
        self.min_scale_y = 0.02
        self._state_captured = False

        def update_mound(_):
            if not self._state_captured:
                self.mound_group.save_state()
                self.guides_group.save_state()
                self._state_captured = True

            progress = self.progress.get_value()
            base_anchor = self.punto_base.get_center()
            top_anchor = self.punto_cima.get_center()
            scale_y = self.min_scale_y + (1.0 - self.min_scale_y) * progress
            scale_x = self.min_scale_x + (1.0 - self.min_scale_x) * (progress ** 0.75)

            self.mound_group.restore()
            self.guides_group.restore()
            self.mound_group.stretch(scale_x, 0, about_point=base_anchor)
            self.mound_group.stretch(scale_y, 1, about_point=base_anchor)

            shadow_opacity = 0.08 + 0.04 * progress
            self.sombra.set_fill(opacity=shadow_opacity * progress)
            if self.granos is not None:
                self.granos.set_fill(opacity=0.65 * progress)

            guide_opacity = max(0.0, min(1.0, (progress - 0.35) / 0.65))
            radio_tip = self.radio.get_end().copy()
            generatriz_start = self.generatriz.get_start().copy()
            generatriz_end = self.generatriz.get_end().copy()
            altura_direction = top_anchor - base_anchor
            radio_direction = radio_tip - base_anchor
            generatriz_direction = generatriz_end - generatriz_start
            self._put_non_degenerate_segment(
                self.altura,
                base_anchor,
                base_anchor + (top_anchor - base_anchor) * guide_opacity,
                altura_direction,
            )
            self._put_non_degenerate_segment(
                self.radio,
                base_anchor,
                base_anchor + (radio_tip - base_anchor) * guide_opacity,
                radio_direction,
            )
            self._put_non_degenerate_segment(
                self.generatriz,
                base_anchor + (generatriz_start - base_anchor) * guide_opacity,
                base_anchor + (generatriz_end - base_anchor) * guide_opacity,
                generatriz_direction,
            )
            self.altura.set_stroke(opacity=0.95 * guide_opacity)
            self.radio.set_stroke(opacity=0.95 * guide_opacity)
            self.generatriz.set_stroke(opacity=0.9 * guide_opacity)

            self.label_h.set_opacity(guide_opacity)
            self.label_r.set_opacity(guide_opacity)
            self.label_s.set_opacity(guide_opacity)
            self._update_label_positions()

        self.animated_group.add_updater(update_mound)

    def get_growth_animation(self, **kwargs):
        run_time = kwargs.pop("run_time", 4.0)
        rate_func = kwargs.pop("rate_func", linear)
        self.progress.set_value(0.0)
        return self.progress.animate(
            run_time=run_time,
            rate_func=rate_func,
            **kwargs,
        ).set_value(1.0)
