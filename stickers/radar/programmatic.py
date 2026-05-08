import math

from manim import (
    BLUE,
    GRAY,
    PI,
    TAU,
    YELLOW,
    AnimationGroup,
    FadeIn,
    FadeOut,
    Rotate,
    Succession,
    Wait,
)

from stickers.lifecycle import LoopableStickerMixin
from stickers.radar.paths import resolve_radar_path
from stickers.svg_hierarchy_mobject import HierarchicalSVGMobject


class AnimatedRadarSticker(LoopableStickerMixin, HierarchicalSVGMobject):
    def __init__(
        self,
        scale=0.5,
        base_color=GRAY,
        plato_color=BLUE,
        ondas_color=YELLOW,
        ondas_opacity=1.0,
    ):
        super().__init__(str(resolve_radar_path()))

        self.base = self._safe_get("base")
        self.plato = self._safe_get("plato")
        self.grupo_ondas = self._safe_get("ondas")
        self.onda1 = self._safe_get("onda1")
        self.onda2 = self._safe_get("onda2")
        self.onda3 = self._safe_get("onda3")
        self._ondas = [
            mob for mob in (self.onda1, self.onda2, self.onda3) if mob is not None
        ]

        if self.base is not None:
            self.base.set_color(base_color)
        if self.plato is not None:
            self.plato.set_color(plato_color)
        for onda in self._ondas:
            onda.set_color(ondas_color)
        if self.grupo_ondas is not None:
            self.grupo_ondas.set_opacity(ondas_opacity)

        self.scale(scale)
        self._loop_time = 0.0
        self._loop_speed = 1.0
        self._loop_period = 2.2
        self._loop_sweep_amplitude = PI / 10
        self._current_sweep_angle = 0.0
        self._wave_baselines: list[dict] = []
        self._loop_baseline_ready = False

    def _safe_get(self, element_id):
        try:
            return self.get_by_id(element_id)
        except KeyError:
            return None

    def _capture_loop_baseline(self):
        self._current_sweep_angle = 0.0
        self._wave_baselines = []
        for onda in self._ondas:
            self._wave_baselines.append(
                {
                    "mob": onda,
                    "width": onda.width,
                    "opacity": onda.get_opacity(),
                }
            )
        self._loop_baseline_ready = True

    def _pulse_strength(self, phase: float, index: int) -> float:
        shifted = (phase - index * 0.12) % 1.0
        rise_window = 0.18
        fall_window = 0.36
        if shifted < rise_window:
            return shifted / rise_window
        if shifted < fall_window:
            return 1.0 - ((shifted - rise_window) / (fall_window - rise_window))
        return 0.0

    def _loop_updater(self, _mob, dt: float):
        if not self.is_playing:
            return

        self._loop_time += dt * self._loop_speed
        phase = (self._loop_time / self._loop_period) % 1.0

        if self.plato is not None:
            target_angle = self._loop_sweep_amplitude * math.sin(TAU * phase)
            delta = target_angle - self._current_sweep_angle
            if abs(delta) > 1e-6:
                self.plato.rotate(delta, about_point=self.plato.get_center())
                self._current_sweep_angle = target_angle

        for index, baseline in enumerate(self._wave_baselines):
            onda = baseline["mob"]
            strength = self._pulse_strength(phase, index)

            target_width = baseline["width"] * (1.0 + 0.08 * strength)
            current_width = onda.width
            if current_width > 1e-6 and abs(target_width - current_width) > 1e-6:
                onda.scale(target_width / current_width, about_point=onda.get_center())

            target_opacity = baseline["opacity"] * (0.4 + 0.6 * strength)
            onda.set_opacity(target_opacity)

    def sweep(self, angle=PI / 10, run_time=0.6):
        if self.plato is None:
            return Wait(0)
        return Rotate(
            self.plato,
            angle=angle,
            about_point=self.plato.get_center(),
            run_time=run_time,
        )

    def pulse(self):
        if not self._ondas:
            return Wait(0)

        fade_in = AnimationGroup(
            *[FadeIn(onda, scale=0.8) for onda in self._ondas],
            lag_ratio=0.2,
            run_time=0.8,
        )
        expand = AnimationGroup(
            self.onda1.animate.scale(1.08).set_opacity(0.25)
            if self.onda1 is not None
            else Wait(0),
            self.onda2.animate.scale(1.08).set_opacity(0.18)
            if self.onda2 is not None
            else Wait(0),
            self.onda3.animate.scale(1.08).set_opacity(0.10)
            if self.onda3 is not None
            else Wait(0),
            lag_ratio=0.1,
            run_time=0.8,
        )

        if self.grupo_ondas is not None:
            fade_out = FadeOut(self.grupo_ondas, run_time=0.5)
        else:
            fade_out = AnimationGroup(
                *[FadeOut(onda) for onda in self._ondas],
                run_time=0.5,
            )

        return Succession(fade_in, expand, fade_out)

    def pulse_train(self, pulses=2, gap=0.15):
        if pulses <= 0:
            return Wait(0)

        sequence = []
        for idx in range(pulses):
            sequence.append(self.pulse())
            if idx < pulses - 1 and gap > 0:
                sequence.append(Wait(gap))
        return Succession(*sequence)

    def oscillation_cycle(self):
        return Succession(
            self.sweep(angle=PI / 10, run_time=0.6),
            self.pulse(),
            self.sweep(angle=-PI / 5, run_time=1.0),
            self.pulse(),
            self.sweep(angle=PI / 10, run_time=0.6),
            self.pulse(),
        )

    def start_loop(self, speed=1.0, sweep_amplitude=PI / 10):
        if not self._loop_baseline_ready:
            self._capture_loop_baseline()
        self._loop_speed = speed
        self._loop_sweep_amplitude = sweep_amplitude
        if self.is_playing:
            return self
        self._set_playing(True)
        self.add_updater(self._loop_updater)
        return self

    def pause(self):
        self._set_playing(False)
        self.remove_updater(self._loop_updater)
        return self

    def reset(self):
        self.pause()
        if not self._loop_baseline_ready:
            self._capture_loop_baseline()
            return self

        self._loop_time = 0.0

        if self.plato is not None and abs(self._current_sweep_angle) > 1e-6:
            self.plato.rotate(-self._current_sweep_angle, about_point=self.plato.get_center())
        self._current_sweep_angle = 0.0

        for baseline in self._wave_baselines:
            onda = baseline["mob"]
            current_width = onda.width
            baseline_width = baseline["width"]
            if current_width > 1e-6 and abs(baseline_width - current_width) > 1e-6:
                onda.scale(baseline_width / current_width, about_point=onda.get_center())
            onda.set_opacity(baseline["opacity"])

        return self


def create_radar_static_v1(
    scale=0.25,
    base_color=GRAY,
    plato_color=BLUE,
    ondas_color=YELLOW,
    ondas_opacity=0.2,
):
    return AnimatedRadarSticker(
        scale=scale,
        base_color=base_color,
        plato_color=plato_color,
        ondas_color=ondas_color,
        ondas_opacity=ondas_opacity,
    )


def create_radar_programmatic_v1(
    scale=0.25,
    base_color=GRAY,
    plato_color=BLUE,
    ondas_color=YELLOW,
    ondas_opacity=0.2,
):
    return create_radar_static_v1(
        scale=scale,
        base_color=base_color,
        plato_color=plato_color,
        ondas_color=ondas_color,
        ondas_opacity=ondas_opacity,
    )
