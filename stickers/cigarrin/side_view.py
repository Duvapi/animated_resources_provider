import numpy as np
from manim import (
    AnimationGroup,
    Dot,
    LEFT,
    PI,
    TAU,
    UP,
    Succession,
    UpdateFromAlphaFunc,
    VGroup,
    ValueTracker,
    Wait,
    linear,
    smooth,
)

from stickers.cigarrin.assets import SIDE_VIEW_ASSET_PATH
from stickers.cigarrin.base_view import BaseCigarrinView
from stickers.cigarrin.programmatic_leg import ProgrammaticLeg
from stickers.cigarrin.space_3d import Space3D


class CigarrinSideView(BaseCigarrinView):
    """Side-facing Cigarrin view prepared for walk-specific behaviors."""

    VIEW_NAME = "side"
    ASSET_PATH = SIDE_VIEW_ASSET_PATH

    def _setup_elements(self):
        self.shadow = self.svg.get_by_id("sombra")
        self.patas = self.svg.get_by_id("patas")
        self.cuerpo = self.svg.get_by_id("cuerpo")
        self.cabeza = self.svg.get_by_id("cabeza")
        self.antenas = self.svg.get_by_id("antenas")
        self.alas = self.svg.get_by_id("alas")
        self.articulaciones = self.svg.get_by_id("articulaciones")
        self.ala_principal = self.svg.get_by_id("ala_principal")
        self.ala_secundaria_superpuesta = self.svg.get_by_id("ala_secundaria_superpuesta")
        self.venas_ala_principal = self.svg.get_by_id("venas_ala_principal")
        self.celdas_ala = self.svg.get_by_id("celdas_ala")
        self.wing_motion_group = self.alas

        self.ojo_visible = self.svg.get_by_id("ojo_visible")
        self.pupila_visible = self.svg.get_by_id("pupila_visible")
        self.brillo_ojo_visible = self.svg.get_by_id("brillo_ojo_visible")
        self.pata_delantera_superior = self.svg.get_by_id("pata_delantera_superior")
        self.pata_delantera_inferior = self.svg.get_by_id("pata_delantera_inferior")
        self.pata_media_superior = self.svg.get_by_id("pata_media_superior")
        self.pata_media_inferior = self.svg.get_by_id("pata_media_inferior")
        self.pata_trasera_superior = self.svg.get_by_id("pata_trasera_superior")
        self.pata_trasera_inferior = self.svg.get_by_id("pata_trasera_inferior")
        self.ojo_abierto_group = VGroup(
            self.ojo_visible,
            self.pupila_visible,
            self.brillo_ojo_visible,
        )
        self.ojos_cerrados = self.svg.get_by_id("ojos_cerrados")

        self.centro_cabeza = self.svg.get_by_id("centro_cabeza")
        self.centro_torax = self.svg.get_by_id("centro_torax")
        self.centro_abdomen = self.svg.get_by_id("centro_abdomen")
        self.pivote_ala = self.svg.get_by_id("pivote_ala")
        self.pivote_pata_delantera = self.svg.get_by_id("pivote_pata_delantera")
        self.pivote_pata_media = self.svg.get_by_id("pivote_pata_media")
        self.pivote_pata_trasera = self.svg.get_by_id("pivote_pata_trasera")
        self.reference_group = VGroup(
            self.centro_cabeza,
            self.centro_torax,
            self.centro_abdomen,
            self.pivote_ala,
            self.pivote_pata_delantera,
            self.pivote_pata_media,
            self.pivote_pata_trasera,
        )
        self.front_leg = ProgrammaticLeg(
            self.pata_delantera_superior,
            self.pata_delantera_inferior,
            self.pivote_pata_delantera,
        )
        self.middle_leg = ProgrammaticLeg(
            self.pata_media_superior,
            self.pata_media_inferior,
            self.pivote_pata_media,
        )
        self.rear_leg = ProgrammaticLeg(
            self.pata_trasera_superior,
            self.pata_trasera_inferior,
            self.pivote_pata_trasera,
        )
        neutral_foot_points = np.array(
            [leg.lower_segment.get_end() for leg in (self.front_leg, self.middle_leg, self.rear_leg)]
        )
        self.ground_contact_anchor = Dot(
            np.array(
                [
                    float(np.mean(neutral_foot_points[:, 0])),
                    float(np.min(neutral_foot_points[:, 1])),
                    0.0,
                ]
            ),
            radius=0.03,
            fill_opacity=0.0,
            stroke_width=0.0,
        )
        self.programmatic_legs = VGroup(
            self.front_leg,
            self.middle_leg,
            self.rear_leg,
        )
        self.reference_group.add(self.ground_contact_anchor)

        self.character = VGroup(
            self.programmatic_legs,
            self.cuerpo,
            self.cabeza,
            self.antenas,
            self.alas,
            self.articulaciones,
        )
        self.bob_group = VGroup(
            self.character,
            self.centro_cabeza,
            self.centro_torax,
            self.centro_abdomen,
            self.pivote_ala,
            self.pivote_pata_delantera,
            self.pivote_pata_media,
            self.pivote_pata_trasera,
        )
        self.character_group = VGroup(self.character, self.reference_group)

    def _apply_styles(self):
        self._eyes_closed = False
        super()._apply_styles()
        self.patas.set_opacity(0)
        self._set_eyes_open()
        self.ojos_cerrados.set_z_index(5)

    def _setup_dynamics(self):
        self.forward_direction = LEFT
        self._shadow_base_opacity = self.shadow.get_fill_opacity()
        self.wing_phase_tracker = ValueTracker(0.0)
        self.wing_amplitude = 0.18
        self._wing_loop_speed = 3.2
        self._wing_angle = 0.0
        self._walk_leg_specs = [
            {
                "leg": self.front_leg,
                "phase": 0.0,
                "upper_amp": 0.18,
                "lower_amp": -0.24,
            },
            {
                "leg": self.middle_leg,
                "phase": PI,
                "upper_amp": 0.15,
                "lower_amp": -0.18,
            },
            {
                "leg": self.rear_leg,
                "phase": 0.0,
                "upper_amp": -0.19,
                "lower_amp": 0.24,
            },
        ]
        self.wing_motion_group.add_updater(self._update_wing_group)

    def _set_eyes_open(self):
        self._eyes_closed = False
        self.ojo_abierto_group.set_opacity(1.0)
        self.ojos_cerrados.set_opacity(0.0)

    def _set_eyes_closed(self):
        self._eyes_closed = True
        self.ojo_abierto_group.set_opacity(0.0)
        self.ojos_cerrados.set_opacity(1.0)

    def get_close_eyes_animation(self, run_time=0.18):
        return AnimationGroup(
            self.ojo_abierto_group.animate(run_time=run_time, rate_func=smooth).set_opacity(0.0),
            self.ojos_cerrados.animate(run_time=run_time, rate_func=smooth).set_opacity(1.0),
            lag_ratio=0.0,
        )

    def get_open_eyes_animation(self, run_time=0.18):
        return AnimationGroup(
            self.ojo_abierto_group.animate(run_time=run_time, rate_func=smooth).set_opacity(1.0),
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

    def _get_wing_pivot(self):
        return self.pivote_ala.get_center()

    def _current_wing_angle(self):
        phase = self.wing_phase_tracker.get_value()
        return self.wing_amplitude * (0.35 + np.sin(phase))

    def _update_wing_group(self, mob):
        target_angle = self._current_wing_angle()
        delta = target_angle - self._wing_angle
        if abs(delta) > 1e-6:
            mob.rotate(delta, about_point=self._get_wing_pivot())
            self._wing_angle = target_angle

    def _wing_loop_updater(self, _mob, dt):
        if not self.is_playing:
            return
        self.wing_phase_tracker.increment_value(dt * self._wing_loop_speed * TAU)

    def get_wing_flap_animation(self, cycles=3, run_time=1.0, amplitude=None):
        if amplitude is not None:
            self.wing_amplitude = amplitude
        return self.wing_phase_tracker.animate(
            run_time=run_time,
            rate_func=linear,
        ).set_value(self.wing_phase_tracker.get_value() + cycles * TAU)

    def start_wing_flap(self, speed=3.2, amplitude=0.18):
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

    def _apply_walk_pose(self, phase: float):
        for spec in self._walk_leg_specs:
            local_phase = phase + spec["phase"]
            upper_angle = spec["upper_amp"] * np.sin(local_phase)
            lower_angle = spec["lower_amp"] * np.sin(local_phase - PI / 7)
            spec["leg"].apply_pose(upper_angle, lower_angle)

    def get_ground_contact_point(self):
        return self.ground_contact_anchor.get_center()

    @staticmethod
    def _as_point_3d(point):
        return Space3D.as_point_3d(point, planar_axes="xy")

    @classmethod
    def _normalize_control_points_3d(cls, control_points_3d):
        return Space3D.normalize_control_points_3d(control_points_3d, planar_axes="xy")

    @staticmethod
    def _project_point_to_scene(point_3d):
        return Space3D.project_point_to_view_plane(point_3d)

    def _project_ground_path_point_to_scene(self, point_3d):
        return self.ground_plane.project_ground_point(point_3d)

    def _build_ground_path_lookup(self, control_points_3d, sample_count=120):
        sample_count = max(int(sample_count), 2)
        sample_alphas = np.linspace(0.0, 1.0, sample_count)
        sample_points_3d = np.array(
            [self._evaluate_smooth_path_point(control_points_3d, alpha) for alpha in sample_alphas]
        )
        sample_projections = np.array(
            [self._project_ground_path_point_to_scene(point) for point in sample_points_3d]
        )
        segment_lengths = np.linalg.norm(
            np.diff(sample_projections[:, :2], axis=0),
            axis=1,
        )
        cumulative_lengths = np.concatenate(([0.0], np.cumsum(segment_lengths)))
        total_length = float(cumulative_lengths[-1])
        if total_length <= 1e-8:
            length_progress = sample_alphas.copy()
        else:
            length_progress = cumulative_lengths / total_length
        return {
            "sample_alphas": sample_alphas,
            "length_progress": length_progress,
            "total_length": total_length,
            "alpha_step": 1.0 / (sample_count - 1),
        }

    @staticmethod
    def _flatten_ground_point(point_3d):
        return Space3D.flatten_ground_point(point_3d)

    @classmethod
    def _compute_ground_depth_scale(
        cls,
        current_point_3d,
        start_point_3d,
        observer_point_3d,
        minimum_depth=1e-3,
    ):
        return Space3D(observer_point_3d).ground_distance_scale_factor(
            current_point_3d=current_point_3d,
            reference_point_3d=start_point_3d,
            minimum_depth=minimum_depth,
        )

    @staticmethod
    def _catmull_rom_point(p0, p1, p2, p3, t):
        return Space3D.catmull_rom_point(p0, p1, p2, p3, t)

    @classmethod
    def _evaluate_smooth_path_point(cls, control_points_3d, alpha):
        return Space3D.evaluate_smooth_path_point(control_points_3d, alpha, planar_axes="xy")

    def get_walk_animation(
        self,
        steps=3,
        run_time=2.4,
        distance=2.1,
        direction=None,
        bob_amplitude=0.08,
        shadow_squash=0.08,
    ):
        travel_direction = self.forward_direction if direction is None else direction
        norm = np.linalg.norm(travel_direction)
        if norm <= 1e-8:
            raise ValueError("direction must be a non-zero vector")
        travel = travel_direction / norm * distance
        cycles = max(1, steps)

        self.character_group.save_state()
        self.shadow.save_state()

        def update_walk(_mob, alpha):
            self.character_group.restore()
            self.shadow.restore()

            phase = alpha * cycles * TAU
            progress = smooth(alpha)
            bob = UP * bob_amplitude * np.sin(phase * 2)

            self.character_group.shift(travel * progress)
            self._apply_walk_pose(phase)
            self.bob_group.shift(bob)
            self.project_shadow(
                anchor_x=self.centro_torax.get_center()[0],
                altitude=self.get_altitude_above_ground(),
                opacity_scale=1.0 - 0.14 * abs(np.sin(phase)),
            )
            self.shadow.stretch(
                1.0 - shadow_squash * abs(np.sin(phase)),
                0,
                about_point=self.shadow.get_center(),
            )

        return UpdateFromAlphaFunc(
            self,
            update_walk,
            run_time=run_time,
            rate_func=smooth,
        )

    def get_walk_path_animation(
        self,
        control_points_3d,
        steps=3,
        run_time=2.8,
        bob_amplitude=0.08,
        shadow_squash=0.08,
        orient_to_path=True,
        max_path_rotation=PI / 6,
        observer_point_3d=(0.0, 0.0, 4.0),
        target_scale_ratio=None,
        on_path_state=None,
    ):
        """
        Anima al cigarrín caminando a lo largo de una trayectoria 3D en el plano del suelo.
        
        Parámetros:
        -----------
        control_points_3d : list of (x, y, z) or (x, y)
            Puntos de control de la trayectoria Catmull-Rom en 3D. Para BD se
            recomienda usar puntos del plano suelo, es decir, con la forma
            (x, 0, z). La componente Y del mundo se ignora.
        steps : int
            Número de ciclos de caminar durante la animación.
        run_time : float
            Duración de la animación en segundos.
        bob_amplitude : float
            Amplitud del movimiento vertical (arriba-abajo) al caminar.
        shadow_squash : float
            Amplitud de la deformación de la sombra durante el movimiento.
        orient_to_path : bool
            Si True, el cuerpo gira hacia la dirección del movimiento.
        max_path_rotation : float
            Ángulo máximo de rotación del cuerpo (en radianes, típicamente PI/6).
        observer_point_3d : tuple[float, float, float]
            Punto de observación usado para calcular el cambio de escala por profundidad.
            En la caminata sobre el suelo, la componente Y del mundo se ignora.
        target_scale_ratio : float | None
            Tope opcional para la escala por profundidad.
        on_path_state : callable | None
            Callback interno opcional invocado como
            on_path_state(current_point_3d, current_scale, alpha).
        """
        normalized_points = self._normalize_control_points_3d(control_points_3d)
        path_lookup = self._build_ground_path_lookup(normalized_points)
        start_point_3d = normalized_points[0]
        start_projection = self._project_ground_path_point_to_scene(start_point_3d)
        observer_point_3d = self._as_point_3d(observer_point_3d)
        cycles = max(1, steps)

        self.character_group.save_state()
        self.shadow.save_state()

        def update_walk_path(_mob, alpha):
            self.character_group.restore()
            self.shadow.restore()

            progress = smooth(alpha)
            path_alpha = float(
                np.interp(
                    progress,
                    path_lookup["length_progress"],
                    path_lookup["sample_alphas"],
                )
            )
            phase = progress * cycles * TAU
            current_point_3d = self._evaluate_smooth_path_point(normalized_points, path_alpha)
            current_projection = self._project_ground_path_point_to_scene(current_point_3d)
            main_shift = current_projection - start_projection
            current_scale = self._compute_ground_depth_scale(
                current_point_3d=current_point_3d,
                start_point_3d=start_point_3d,
                observer_point_3d=observer_point_3d,
            )
            if target_scale_ratio is not None:
                current_scale = min(current_scale, target_scale_ratio)
            bob = UP * (bob_amplitude * current_scale) * np.sin(phase * 2)

            contact_shift = current_projection - self.get_ground_contact_point()
            self.character_group.shift(contact_shift)
            self._apply_walk_pose(phase)
            
            # Orientar el cuerpo hacia la dirección del movimiento
            if orient_to_path:
                tangent_alpha = min(path_alpha + path_lookup["alpha_step"], 1.0)
                if tangent_alpha <= path_alpha:
                    tangent_alpha = max(path_alpha - path_lookup["alpha_step"], 0.0)
                tangent_point_3d = self._evaluate_smooth_path_point(normalized_points, tangent_alpha)
                tangent_projection = self._project_ground_path_point_to_scene(tangent_point_3d)
                
                # Calculamos el vector de dirección en el plano de la escena (2D)
                tangent_xy = tangent_projection[:2] - current_projection[:2]
                tangent_norm = np.linalg.norm(tangent_xy)
                
                if tangent_norm > 1e-8:
                    # En vista lateral, la rotación se aplica sobre el eje Z
                    # Calculamos el ángulo del vector de dirección
                    path_angle = np.arctan2(tangent_xy[1], tangent_xy[0])
                    # El forward_direction es LEFT (-X), entonces normalizamos respecto a eso
                    # Rotación negativa para girar "hacia" el movimiento
                    body_rotation = np.clip(-0.35 * path_angle, -max_path_rotation, max_path_rotation)
                    self.character_group.rotate(
                        body_rotation,
                        about_point=self.centro_torax.get_center(),
                    )

            anchor_correction = current_projection - self.get_ground_contact_point()
            self.character_group.shift(anchor_correction)
            self.character_group.scale(
                current_scale,
                about_point=self.get_ground_contact_point(),
            )
            self.character_group.shift(current_projection - self.get_ground_contact_point())
            self.bob_group.shift(bob)
            
            self.project_shadow(
                anchor_x=self.centro_torax.get_center()[0],
                altitude=self.get_altitude_above_ground(),
                opacity_scale=1.0 - 0.14 * abs(np.sin(phase)),
                depth_z=current_point_3d[2],
                ground_point_3d=current_point_3d,
                reference_depth_z=start_point_3d[2],
            )
            self.shadow.stretch(
                1.0 - shadow_squash * abs(np.sin(phase)),
                0,
                about_point=self.shadow.get_center(),
            )
            if on_path_state is not None:
                on_path_state(current_point_3d, current_scale, alpha)

        return UpdateFromAlphaFunc(
            self,
            update_walk_path,
            run_time=run_time,
            rate_func=smooth,
        )
