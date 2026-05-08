import numpy as np
from manim import (
    AnimationGroup,
    DOWN,
    RIGHT,
    Succession,
    TAU,
    UP,
    UpdateFromAlphaFunc,
    VGroup,
    ValueTracker,
    Wait,
    linear,
    smooth,
)

from stickers.cigarrin.assets import FRONT_VIEW_ASSET_PATH
from stickers.cigarrin.base_view import BaseCigarrinView


class CigarrinFrontView(BaseCigarrinView):
    """Front-facing Cigarrin view with blink, flap and flight skills."""

    VIEW_NAME = "front"
    ASSET_PATH = FRONT_VIEW_ASSET_PATH
    SHADOW_CONE_MAX_ALTITUDE = 4.0
    SHADOW_CONE_APEX_PENETRATION = 2.0

    def _setup_elements(self):
        self.shadow = self.svg.get_by_id("sombra")

        self.patas = self.svg.get_by_id("patas")
        self.cuerpo = self.svg.get_by_id("cuerpo")
        self.cabeza = self.svg.get_by_id("cabeza")
        self.antenas = self.svg.get_by_id("antenas")
        self.brazos = self.svg.get_by_id("brazos")

        self.ala_izq = self.svg.get_by_id("ala_izq")
        self.ala_der = self.svg.get_by_id("ala_der")
        self.venas_ala_izq = self.svg.get_by_id("venas_ala_izq")
        self.venas_ala_der = self.svg.get_by_id("venas_ala_der")
        self.ala_izq_group = VGroup(self.ala_izq, self.venas_ala_izq)
        self.ala_der_group = VGroup(self.ala_der, self.venas_ala_der)
        self.alas = VGroup(self.ala_izq_group, self.ala_der_group)

        self.ojos_abiertos = self.svg.get_by_id("ojos_abiertos")
        self.ojos_cerrados = self.svg.get_by_id("ojos_cerrados")

        self.centro_cabeza = self.svg.get_by_id("centro_cabeza")
        self.centro_torax = self.svg.get_by_id("centro_torax")
        self.centro_ala_izq = self.svg.get_by_id("centro_ala_izq")
        self.centro_ala_der = self.svg.get_by_id("centro_ala_der")
        self.reference_group = VGroup(
            self.centro_cabeza,
            self.centro_torax,
            self.centro_ala_izq,
            self.centro_ala_der,
        )

        self.character = VGroup(
            self.patas,
            self.ala_izq_group,
            self.ala_der_group,
            self.cuerpo,
            self.cabeza,
            self.antenas,
            self.brazos,
        )
        self.character_group = VGroup(self.character, self.reference_group)

    def _apply_styles(self):
        self._eyes_closed = False
        super()._apply_styles()
        self._set_eyes_open()
        self.ojos_cerrados.set_z_index(5)

    def _setup_dynamics(self):
        self.wing_phase_tracker = ValueTracker(0.0)
        self.wing_amplitude = 0.28
        self._wing_loop_speed = 3.0
        self._left_wing_angle = 0.0
        self._right_wing_angle = 0.0

        self.ala_izq_group.add_updater(self._update_left_wing)
        self.ala_der_group.add_updater(self._update_right_wing)

    def _get_left_wing_pivot(self):
        torax = self.centro_torax.get_center()
        wing = self.centro_ala_izq.get_center()
        return 0.6 * torax + 0.4 * wing

    def _get_right_wing_pivot(self):
        torax = self.centro_torax.get_center()
        wing = self.centro_ala_der.get_center()
        return 0.6 * torax + 0.4 * wing

    def _current_wing_angle(self):
        return self.wing_amplitude * np.sin(self.wing_phase_tracker.get_value())

    def _set_eyes_open(self):
        self._eyes_closed = False
        self.ojos_abiertos.set_opacity(1.0)
        self.ojos_cerrados.set_opacity(0.0)

    def _set_eyes_closed(self):
        self._eyes_closed = True
        self.ojos_abiertos.set_opacity(0.0)
        self.ojos_cerrados.set_opacity(1.0)

    def _apply_eye_visibility(self, opacity_scale=1.0):
        if self._eyes_closed:
            self.ojos_abiertos.set_opacity(0.0)
            self.ojos_cerrados.set_opacity(opacity_scale)
            return
        self.ojos_abiertos.set_opacity(opacity_scale)
        self.ojos_cerrados.set_opacity(0.0)

    def compute_shadow_projection_state(
        self,
        anchor_x=None,
        altitude=None,
        opacity_scale=1.0,
        depth_z=None,
        ground_point_3d=None,
        reference_depth_z=None,
    ):
        if ground_point_3d is not None:
            return super().compute_shadow_projection_state(
                anchor_x=anchor_x,
                altitude=altitude,
                opacity_scale=opacity_scale,
                depth_z=depth_z,
                ground_point_3d=ground_point_3d,
                reference_depth_z=reference_depth_z,
            )
        if anchor_x is None:
            anchor_x = self.get_shadow_anchor_x()
        if altitude is None:
            altitude = self.get_altitude_above_ground()
        body_axis_point_3d = np.array(
            [
                float(anchor_x),
                float(altitude),
                0.0 if depth_z is None else float(depth_z),
            ]
        )
        return self.ground_plane.compute_body_shadow_state(
            body_axis_point_3d=body_axis_point_3d,
            altitude=altitude,
            max_altitude=self.SHADOW_CONE_MAX_ALTITUDE,
            cone_apex_penetration=self.SHADOW_CONE_APEX_PENETRATION,
            contact_shadow_scale=1.0,
            opacity_scale=opacity_scale,
            reference_depth_z=reference_depth_z,
        )

    def compute_body_projection_state(
        self,
        body_axis_point_3d=None,
        anchor_x=None,
        altitude=None,
        depth_z=None,
        opacity_scale=1.0,
        reference_depth_z=None,
    ):
        if anchor_x is None:
            anchor_x = self.get_shadow_anchor_x()
        if altitude is None:
            altitude = self.get_altitude_above_ground()
        if depth_z is None:
            depth_z = 0.0
        if body_axis_point_3d is None:
            body_axis_point_3d = np.array([float(anchor_x), float(altitude), float(depth_z)])
        return self.ground_plane.compute_body_projection_state(
            body_axis_point_3d=body_axis_point_3d,
            altitude=altitude,
            max_altitude=self.SHADOW_CONE_MAX_ALTITUDE,
            cone_apex_penetration=self.SHADOW_CONE_APEX_PENETRATION,
            contact_shadow_scale=1.0,
            opacity_scale=opacity_scale,
            reference_depth_z=reference_depth_z,
        )

    def _update_left_wing(self, mob):
        target_angle = self._current_wing_angle()
        delta = target_angle - self._left_wing_angle
        if abs(delta) > 1e-6:
            mob.rotate(delta, about_point=self._get_left_wing_pivot())
            self._left_wing_angle = target_angle

    def _update_right_wing(self, mob):
        target_angle = -self._current_wing_angle()
        delta = target_angle - self._right_wing_angle
        if abs(delta) > 1e-6:
            mob.rotate(delta, about_point=self._get_right_wing_pivot())
            self._right_wing_angle = target_angle

    def _wing_loop_updater(self, _mob, dt):
        if not self.is_playing:
            return
        self.wing_phase_tracker.increment_value(dt * self._wing_loop_speed * TAU)

    def get_close_eyes_animation(self, run_time=0.18):
        return AnimationGroup(
            self.ojos_abiertos.animate(run_time=run_time, rate_func=smooth).set_opacity(0.0),
            self.ojos_cerrados.animate(run_time=run_time, rate_func=smooth).set_opacity(1.0),
            lag_ratio=0.0,
        )

    def get_open_eyes_animation(self, run_time=0.18):
        return AnimationGroup(
            self.ojos_abiertos.animate(run_time=run_time, rate_func=smooth).set_opacity(1.0),
            self.ojos_cerrados.animate(run_time=run_time, rate_func=smooth).set_opacity(0.0),
            lag_ratio=0.0,
        )

    def get_blink_animation(self, blinks=1, run_time=0.36):
        sequence = []
        for _ in range(max(1, blinks)):
            sequence.append(self.get_close_eyes_animation(run_time=run_time * 0.4))
            sequence.append(Wait(run_time * 0.18))
            sequence.append(self.get_open_eyes_animation(run_time=run_time * 0.42))
        return Succession(*sequence)

    def get_wing_flap_animation(self, cycles=3, run_time=1.0, amplitude=None):
        if amplitude is not None:
            self.wing_amplitude = amplitude
        return self.wing_phase_tracker.animate(
            run_time=run_time,
            rate_func=linear,
        ).set_value(self.wing_phase_tracker.get_value() + cycles * TAU)

    def start_wing_flap(self, speed=3.0, amplitude=0.28):
        self.wing_amplitude = amplitude
        self._wing_loop_speed = speed
        if self.is_playing:
            return self
        self._set_playing(True)
        self.add_updater(self._wing_loop_updater)
        return self

    def pause(self):
        self.remove_updater(self._wing_loop_updater)
        return self._set_playing(False)

    def get_fly_away_animation(
        self,
        run_time=1.6,
        shift=UP * 3.8 + RIGHT * 2.6,
        wing_cycles=6,
        amplitude=0.36,
    ):
        self.wing_amplitude = amplitude
        start_phase = self.wing_phase_tracker.get_value()
        self.character_group.save_state()
        self.shadow.save_state()

        def update_fly_away(_mob, alpha):
            self.character_group.restore()
            self.shadow.restore()

            self.wing_phase_tracker.set_value(start_phase + alpha * wing_cycles * TAU)
            self.character_group.shift(shift * alpha)
            self.character_group.scale(1.0 - 0.65 * alpha)
            self.character_group.rotate(-0.18 * alpha, about_point=self.centro_torax.get_center())
            self.character_group.set_opacity(1.0 - alpha)
            self._apply_eye_visibility(1.0 - alpha)

            self.project_shadow(
                anchor_x=self.centro_torax.get_center()[0],
                altitude=self.get_altitude_above_ground(),
                opacity_scale=1.0 - alpha,
            )

        return UpdateFromAlphaFunc(self, update_fly_away, run_time=run_time, rate_func=smooth)

    def get_fly_motion_animation(
        self,
        run_time=1.6,
        shift=UP * 3.8 + RIGHT * 2.6,
        wing_cycles=8,
        amplitude=0.42,
    ):
        self.wing_amplitude = amplitude
        start_phase = self.wing_phase_tracker.get_value()
        self.character_group.save_state()
        self.shadow.save_state()

        def update_fly_motion(_mob, alpha):
            self.character_group.restore()
            self.shadow.restore()

            self.wing_phase_tracker.set_value(start_phase + alpha * wing_cycles * TAU)
            self.character_group.shift(shift * alpha)
            self.character_group.scale(1.0 - 0.65 * alpha)
            self.character_group.rotate(-0.18 * alpha, about_point=self.centro_torax.get_center())
            self.character_group.set_opacity(1.0 - alpha)
            self._apply_eye_visibility(1.0 - alpha)

            self.project_shadow(
                anchor_x=self.centro_torax.get_center()[0],
                altitude=self.get_altitude_above_ground(),
                opacity_scale=1.0 - alpha,
            )

        return UpdateFromAlphaFunc(self, update_fly_motion, run_time=run_time, rate_func=smooth)

    def _figure_eight_offset(self, alpha, width, height, tilt):
        angle = TAU * alpha
        point = np.array(
            [
                width * np.sin(angle),
                0.5 * height * np.sin(2 * angle),
                0.0,
            ]
        )
        rotation = np.array(
            [
                [np.cos(tilt), -np.sin(tilt), 0.0],
                [np.sin(tilt), np.cos(tilt), 0.0],
                [0.0, 0.0, 1.0],
            ]
        )
        return rotation @ point

    def get_figure_eight_flight_animation(
        self,
        loops=1,
        run_time=3.0,
        width=1.6,
        height=1.0,
        tilt=-0.35,
        wing_cycles=14,
        amplitude=0.42,
        body_tilt=0.22,
    ):
        self.wing_amplitude = amplitude
        start_phase = self.wing_phase_tracker.get_value()
        self.character_group.save_state()
        self.shadow.save_state()

        def update_flight(_mob, alpha):
            self.character_group.restore()
            self.shadow.restore()

            self.wing_phase_tracker.set_value(
                start_phase + alpha * wing_cycles * loops * TAU
            )

            path_alpha = loops * alpha
            local_alpha = path_alpha % 1.0
            next_point = self._figure_eight_offset(local_alpha, width, height, tilt)
            self.character_group.shift(next_point)
            self.shadow.shift(np.array([next_point[0], 0.45 * next_point[1], 0.0]))

            tangent_alpha = (local_alpha + 1e-3) % 1.0
            tangent_point = self._figure_eight_offset(tangent_alpha, width, height, tilt)
            tangent = tangent_point - next_point
            target_angle = np.arctan2(tangent[1], tangent[0]) * 0.3 + body_tilt
            self.character_group.rotate(
                target_angle,
                about_point=self.centro_torax.get_center(),
            )
            self.project_shadow(
                anchor_x=self.centro_torax.get_center()[0],
                altitude=self.get_altitude_above_ground(),
                opacity_scale=max(0.35, 1.0 - 0.22 * abs(next_point[1]) / max(height, 1e-6)),
            )

        return UpdateFromAlphaFunc(self, update_flight, run_time=run_time, rate_func=smooth)

    def get_burrow_animation(self, run_time=1.2, depth=DOWN * 1.4):
        return AnimationGroup(
            self.character_group.animate(
                run_time=run_time,
                rate_func=smooth,
            ).shift(depth).scale(0.6).set_opacity(0.0),
            self.shadow.animate(
                run_time=run_time,
                rate_func=smooth,
            ).scale(0.6).set_opacity(0.2),
            lag_ratio=0.0,
        )
