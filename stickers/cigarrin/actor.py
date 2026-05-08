import numpy as np
from manim import DOWN, LEFT, PI, RIGHT, Succession, TAU, UP, UpdateFromAlphaFunc, VGroup, config, linear, smooth

from stickers.cigarrin.front_view import CigarrinFrontView
from stickers.cigarrin.side_view import CigarrinSideView
from stickers.cigarrin.space_3d import Space3D


class CigarrinActor(VGroup):
    """Facade that swaps between Cigarrin SVG views while keeping one API."""

    VIEW_REGISTRY = {
        "front": CigarrinFrontView,
        "side": CigarrinSideView,
    }

    def __init__(self, view="front", **kwargs):
        super().__init__()
        self._view_kwargs = dict(kwargs)
        self._ground_projection_config = {}
        self._current_ground_depth_z = 0.0
        self._last_transition_state = None
        self.space_3d = Space3D()
        self.active_view = self._build_view(view, **kwargs)
        self.add(self.active_view)

    def _build_view(self, view: str, **kwargs):
        if view not in self.VIEW_REGISTRY:
            available = ", ".join(sorted(self.VIEW_REGISTRY))
            raise ValueError(f"Vista '{view}' no soportada. Disponibles: [{available}]")
        built_view = self.VIEW_REGISTRY[view](**kwargs)
        if self._ground_projection_config and hasattr(built_view, "configure_ground_projection"):
            built_view.configure_ground_projection(**self._ground_projection_config)
        return built_view

    @property
    def view_name(self) -> str:
        return self.active_view.get_view_name()

    def supports_ability(self, ability: str) -> bool:
        return self.active_view.supports_ability(ability)

    def _align_view_to(self, view, reference_view, stroke_multiplier=1.0, anchor_name="centro_torax"):
        # Usamos el largo del cuerpo como referencia de escala (Alto en front, Ancho en side)
        ref_len = reference_view.cuerpo.get_height() if reference_view.get_view_name() == "front" else reference_view.cuerpo.get_width()
        new_len = view.cuerpo.get_height() if view.get_view_name() == "front" else view.cuerpo.get_width()

        if ref_len > 1e-6 and new_len > 1e-6:
            scale_factor = ref_len / new_len
            view.scale(scale_factor)
            
            # Si el diseño lateral tiene líneas más gruesas que el frontal en origen,
            # lo compensamos para mantener la "definición" visual (resolución).
            if abs(stroke_multiplier - 1.0) > 1e-4:
                for part in view.get_family():
                    if hasattr(part, "set_stroke"):
                        part.set_stroke(width=part.get_stroke_width() * stroke_multiplier)

        # Alineación dinámica basada en cualquier punto de referencia del SVG (cabeza, torax, etc)
        ref_anchor = getattr(reference_view, anchor_name).get_center()
        view_anchor = getattr(view, anchor_name).get_center()
        view.shift(ref_anchor - view_anchor)
        
        return view

    @staticmethod
    def _scale_view_about_anchor(view, scale_factor: float, about_point=None):
        if abs(scale_factor - 1.0) <= 1e-8:
            return view
        if about_point is None:
            about_point = view.get_primary_anchor() if hasattr(view, "get_primary_anchor") else view.get_center()
            
        # Detectamos si es una escala vectorial (non-uniform). Manim suele
        # ignorar el stroke_width en escalas vectoriales, lo cual hace que las
        # líneas luzcan "gruesas" durante el squash/stretch.
        is_vector = isinstance(scale_factor, (np.ndarray, list, tuple))
        view.scale(scale_factor, about_point=about_point)
        
        if is_vector:
            s_factor = np.mean(np.array(scale_factor)[:2])
            for sm in view.get_family():
                if hasattr(sm, "set_stroke"):
                    sm.set_stroke(width=sm.get_stroke_width() * s_factor)

        return view

    @staticmethod
    def _compute_side_scale_ratio(front_view, side_view, side_scale_multiplier):
        # La alineación base por largo de cuerpo ya se gestiona en _align_view_to.
        # Aquí solo devolvemos el factor de ajuste estético solicitado.
        return side_scale_multiplier

    @staticmethod
    def _ramp(alpha, start, end):
        if alpha <= start:
            return 0.0
        if alpha >= end:
            return 1.0
        return (alpha - start) / max(end - start, 1e-6)

    @staticmethod
    def _compute_transition_shadow_weights(body_fade):
        body_fade = float(np.clip(body_fade, 0.0, 1.0))
        return {
            "front": 1.0 - body_fade,
            "side": body_fade,
        }

    @staticmethod
    def _compute_transition_shadow_ground_point(
        start_ground_point_3d,
        target_ground_point_3d,
        altitude,
        reference_altitude,
    ):
        start_ground_point_3d = np.array(start_ground_point_3d, dtype=float)
        if target_ground_point_3d is None:
            return start_ground_point_3d
        target_ground_point_3d = np.array(target_ground_point_3d, dtype=float)
        altitude_ratio = np.clip(
            altitude / max(reference_altitude, 1e-6),
            0.0,
            1.0,
        )
        # A mayor cercania al suelo, mas debe converger la proyeccion al punto
        # final de apoyo sobre el plano.
        approach_weight = smooth(1.0 - altitude_ratio)
        return (1.0 - approach_weight) * start_ground_point_3d + approach_weight * target_ground_point_3d

    @staticmethod
    def _compute_distance_based_scale(
        current_point_3d,
        start_point_3d,
        observer_point_3d,
        minimum_depth=1e-3,
    ):
        return Space3D(observer_point_3d).distance_scale_factor(
            current_point_3d=current_point_3d,
            reference_point_3d=start_point_3d,
            minimum_depth=minimum_depth,
        )

    @staticmethod
    def _compute_frame_fit_scale(mobject, about_point, frame_margin=0.35):
        frame_left = -config.frame_width / 2 + frame_margin
        frame_right = config.frame_width / 2 - frame_margin
        frame_bottom = -config.frame_height / 2 + frame_margin
        frame_top = config.frame_height / 2 - frame_margin

        anchor_x = float(about_point[0])
        anchor_y = float(about_point[1])

        left_extent = max(anchor_x - mobject.get_left()[0], 0.0)
        right_extent = max(mobject.get_right()[0] - anchor_x, 0.0)
        down_extent = max(anchor_y - mobject.get_bottom()[1], 0.0)
        up_extent = max(mobject.get_top()[1] - anchor_y, 0.0)

        available_left = anchor_x - frame_left
        available_right = frame_right - anchor_x
        available_down = anchor_y - frame_bottom
        available_up = frame_top - anchor_y

        candidate_scales = []
        if left_extent > 1e-8:
            candidate_scales.append(available_left / left_extent)
        if right_extent > 1e-8:
            candidate_scales.append(available_right / right_extent)
        if down_extent > 1e-8:
            candidate_scales.append(available_down / down_extent)
        if up_extent > 1e-8:
            candidate_scales.append(available_up / up_extent)

        if not candidate_scales:
            return 1.0
        return max(min(candidate_scales), 0.05)

    @staticmethod
    def _as_point_3d(point):
        return Space3D.as_point_3d(point, planar_axes="xy")

    @classmethod
    def _normalize_control_points_3d(cls, control_points_3d):
        return Space3D.normalize_control_points_3d(control_points_3d, planar_axes="xy")

    @staticmethod
    def _project_point_to_scene(point_3d):
        return Space3D.project_point_to_view_plane(point_3d)

    @staticmethod
    def _catmull_rom_point(p0, p1, p2, p3, t):
        return Space3D.catmull_rom_point(p0, p1, p2, p3, t)

    @classmethod
    def _evaluate_smooth_path_point(cls, control_points_3d, alpha):
        return Space3D.evaluate_smooth_path_point(control_points_3d, alpha, planar_axes="xy")

    def set_view(self, view: str, **kwargs):
        if view == self.view_name:
            return self.active_view

        new_view = self._build_view(view, **(kwargs or self._view_kwargs))
        self._align_view_to(new_view, self.active_view)

        self.remove(self.active_view)
        self.active_view = new_view
        self.add(self.active_view)
        return self.active_view

    def set_ground_y(self, ground_y: float):
        self._ground_projection_config["ground_y"] = float(ground_y)
        if hasattr(self.active_view, "set_ground_y"):
            self.active_view.set_ground_y(ground_y)
        return self

    def configure_ground_projection(
        self,
        ground_y=None,
        horizon_y=None,
        observer_point_3d=None,
        depth_near=None,
        depth_far=None,
        shadow_width_gain=None,
        shadow_height_loss=None,
        min_shadow_height_scale=None,
        shadow_opacity_falloff=None,
        min_shadow_opacity_factor=None,
        max_altitude_ratio=None,
    ):
        if ground_y is not None:
            self._ground_projection_config["ground_y"] = float(ground_y)
        if horizon_y is not None:
            self._ground_projection_config["horizon_y"] = float(horizon_y)
        if observer_point_3d is not None:
            self._ground_projection_config["observer_point_3d"] = np.array(observer_point_3d, dtype=float)
        if depth_near is not None:
            self._ground_projection_config["depth_near"] = float(depth_near)
        if depth_far is not None:
            self._ground_projection_config["depth_far"] = float(depth_far)
        if shadow_width_gain is not None:
            self._ground_projection_config["shadow_width_gain"] = float(shadow_width_gain)
        if shadow_height_loss is not None:
            self._ground_projection_config["shadow_height_loss"] = float(shadow_height_loss)
        if min_shadow_height_scale is not None:
            self._ground_projection_config["min_shadow_height_scale"] = float(min_shadow_height_scale)
        if shadow_opacity_falloff is not None:
            self._ground_projection_config["shadow_opacity_falloff"] = float(shadow_opacity_falloff)
        if min_shadow_opacity_factor is not None:
            self._ground_projection_config["min_shadow_opacity_factor"] = float(min_shadow_opacity_factor)
        if max_altitude_ratio is not None:
            self._ground_projection_config["max_altitude_ratio"] = float(max_altitude_ratio)
        if hasattr(self.active_view, "configure_ground_projection"):
            self.active_view.configure_ground_projection(**self._ground_projection_config)
        return self

    def set_ground_depth_z(self, depth_z: float):
        self._current_ground_depth_z = float(depth_z)
        return self

    def get_ground_depth_z(self) -> float:
        return float(self._current_ground_depth_z)

    def set_last_transition_state(self, transition_state):
        self._last_transition_state = transition_state
        return self

    def get_last_transition_state(self):
        return self._last_transition_state

    def get_ground_plane_point(self, x=None, depth_z=None):
        if x is None:
            x = self.active_view.get_ground_contact_point()[0]
        if depth_z is None:
            depth_z = self.get_ground_depth_z()
        return np.array([float(x), 0.0, float(depth_z)])

    def compute_front_to_side_ground_offset(
        self,
        front_view=None,
        side_view=None,
        side_scale_multiplier=1.0,
        side_stroke_multiplier=1.0,
    ):
        if front_view is None:
            front_view = self.active_view
        if front_view.get_view_name() != "front":
            raise ValueError("compute_front_to_side_ground_offset() requiere una vista frontal como referencia.")

        owns_temp_side_view = side_view is None
        if side_view is None:
            side_probe = CigarrinSideView()
            side_scale_ratio = self._compute_side_scale_ratio(
                front_view,
                side_probe,
                side_scale_multiplier,
            )
            side_view = self._prepare_side_landing_view(
                front_view,
                scale_target_ratio=side_scale_ratio,
                wing_amplitude=0.22,
                stroke_multiplier=side_stroke_multiplier,
            )

        offset = side_view.get_ground_contact_point() - front_view.get_primary_anchor()
        if owns_temp_side_view:
            side_view.clear_updaters()
        return np.array(offset, dtype=float)

    @staticmethod
    def _normalize_ground_heading(tangent_3d=None, fallback=None):
        fallback_heading = np.array([-1.0, 0.0, 0.0]) if fallback is None else np.array(fallback, dtype=float)
        if tangent_3d is None:
            tangent_3d = fallback_heading
        tangent_3d = np.array(tangent_3d, dtype=float).reshape(-1)
        if tangent_3d.size == 2:
            tangent_3d = np.array([tangent_3d[0], 0.0, tangent_3d[1]])
        elif tangent_3d.size != 3:
            raise ValueError("tangent_3d debe tener 2 o 3 componentes.")
        heading = np.array([tangent_3d[0], 0.0, tangent_3d[2]], dtype=float)
        heading_norm = np.linalg.norm(heading[[0, 2]])
        if heading_norm <= 1e-8:
            fallback_norm = np.linalg.norm(fallback_heading[[0, 2]])
            return fallback_heading / max(fallback_norm, 1e-8)
        return heading / heading_norm

    def build_transition_state(
        self,
        point_3d=None,
        ground_point_3d=None,
        tangent_3d=None,
        observer_point_3d=None,
        reference_point_3d=None,
        body_rotation=None,
        phase=None,
        mode=None,
        opacity_scale=1.0,
    ):
        active_view = self.active_view
        fallback_heading = getattr(active_view, "forward_direction", np.array([-1.0, 0.0, 0.0]))

        if ground_point_3d is None:
            ground_point_3d = self.get_ground_plane_point()
        else:
            ground_point_3d = self._as_point_3d(ground_point_3d)

        if point_3d is None:
            point_3d = ground_point_3d.copy()
        else:
            point_3d = self._as_point_3d(point_3d)

        observer_point_3d = (
            active_view.ground_plane.get_observer_point_3d()
            if observer_point_3d is None
            else self._as_point_3d(observer_point_3d)
        )
        reference_point_3d = None if reference_point_3d is None else self._as_point_3d(reference_point_3d)
        heading_ground_3d = self._normalize_ground_heading(
            tangent_3d=tangent_3d,
            fallback=fallback_heading,
        )
        lateral_ground_3d = np.array([heading_ground_3d[2], 0.0, -heading_ground_3d[0]])
        projected_point = self._project_point_to_scene(point_3d)
        projected_ground_point = active_view.ground_plane.project_ground_point(ground_point_3d)
        heading_screen_point = active_view.ground_plane.project_ground_point(
            ground_point_3d + heading_ground_3d
        )
        scale_ratio = 1.0
        if reference_point_3d is not None:
            scale_ratio = self._compute_distance_based_scale(
                current_point_3d=point_3d,
                start_point_3d=reference_point_3d,
                observer_point_3d=observer_point_3d,
            )

        if phase is None and hasattr(active_view, "wing_phase_tracker"):
            phase = float(active_view.wing_phase_tracker.get_value())
        elif phase is not None:
            phase = float(phase)

        altitude = float(max(point_3d[1] - ground_point_3d[1], active_view.get_altitude_above_ground(), 0.0))
        body_projection_state = active_view.compute_body_projection_state(
            body_axis_point_3d=point_3d,
            anchor_x=active_view.get_shadow_anchor_x(),
            altitude=altitude,
            depth_z=ground_point_3d[2],
            opacity_scale=opacity_scale,
            reference_depth_z=None if reference_point_3d is None else reference_point_3d[2],
        )
        shadow_projection = body_projection_state["shadow"]

        transition_state = {
            "mode": mode,
            "geometry": {
                "point_3d": point_3d.copy(),
                "ground_point_3d": ground_point_3d.copy(),
                "tangent_3d": None if tangent_3d is None else self._as_point_3d(tangent_3d),
                "heading_ground_3d": heading_ground_3d.copy(),
                "lateral_ground_3d": lateral_ground_3d.copy(),
                "depth_z": float(point_3d[2]),
            },
            "projection": {
                "observer_point_3d": observer_point_3d.copy(),
                "projected_point": projected_point.copy(),
                "projected_ground_point": projected_ground_point.copy(),
                "ground_contact_point": active_view.get_ground_contact_point().copy(),
                "primary_anchor_point": active_view.get_primary_anchor().copy(),
                "heading_screen_vector": (heading_screen_point - projected_ground_point).copy(),
                "scale_ratio": float(scale_ratio),
                "body_perspective_scale": float(body_projection_state["body_perspective_scale"]),
                "projected_body_point": np.array(body_projection_state["projected_body_point"], dtype=float).copy(),
                "shadow_projected_point": shadow_projection["projected_point"].copy(),
                "shadow_scale": np.array(shadow_projection["scale"], dtype=float).copy(),
                "shadow_opacity_factor": float(shadow_projection["opacity_factor"]),
            },
            "animation": {
                "view_name": self.view_name,
                "phase": phase,
                "altitude": altitude,
                "body_rotation": None if body_rotation is None else float(body_rotation),
            },
        }
        self._last_transition_state = transition_state
        return transition_state

    def build_ground_path_from_transition_state(
        self,
        transition_state,
        local_control_offsets,
        include_start=True,
    ):
        if transition_state is None:
            raise ValueError("transition_state no puede ser None.")
        if local_control_offsets is None or len(local_control_offsets) == 0:
            raise ValueError("Se requiere al menos un offset local para construir la trayectoria.")

        geometry_state = transition_state["geometry"]
        start_point = np.array(geometry_state["ground_point_3d"], dtype=float)
        heading = self._normalize_ground_heading(
            geometry_state.get("heading_ground_3d"),
            fallback=np.array([-1.0, 0.0, 0.0]),
        )
        lateral = np.array(geometry_state["lateral_ground_3d"], dtype=float)

        path_points = [start_point.copy()] if include_start else []
        for offset in local_control_offsets:
            offset = np.array(offset, dtype=float).reshape(-1)
            if offset.size == 2:
                forward_distance, lateral_distance = offset
            elif offset.size == 3:
                forward_distance, _, lateral_distance = offset
            else:
                raise ValueError("Cada offset local debe tener 2 o 3 componentes.")
            path_points.append(
                start_point
                + heading * float(forward_distance)
                + lateral * float(lateral_distance)
            )
        return path_points

    def _prepare_side_landing_view(
        self,
        front_view,
        scale_target_ratio,
        wing_amplitude,
        stroke_multiplier=1.0,
    ):
        side_view = self._align_view_to(
            self._build_view("side", **self._view_kwargs),
            front_view,
            stroke_multiplier=stroke_multiplier,
        )
        if hasattr(front_view, "get_ground_y"):
            side_view.set_ground_y(front_view.get_ground_y())
        self._scale_view_about_anchor(side_view, scale_target_ratio)
        side_view.shift(
            front_view.centro_cabeza.get_center() - side_view.centro_cabeza.get_center()
        )
        side_view.set_opacity(0.0)
        if hasattr(side_view, "wing_amplitude"):
            side_view.wing_amplitude = wing_amplitude
        return side_view

    def get_path_flight_animation(
        self,
        control_points_3d,
        run_time=2.0,
        wing_cycles=5,
        wing_amplitude=0.4,
        observer_point_3d=(0.0, 0.0, 4.0),
        target_scale_ratio=None,
        sway_amplitude=0.0,
        bob_amplitude=0.0,
        orient_to_path=False,
        max_path_rotation=PI / 6,
        fit_scale_to_frame=True,
        frame_margin=0.35,
    ):
        if self.view_name != "front":
            raise ValueError("get_path_flight_animation() requiere que CigarrinActor este en vista 'front'.")

        normalized_points = self._normalize_control_points_3d(control_points_3d)
        start_point_3d = normalized_points[0]
        start_projection = self._project_point_to_scene(start_point_3d)
        observer_point_3d = self._as_point_3d(observer_point_3d)

        front_view = self.active_view
        front_view.save_state()
        start_phase = front_view.wing_phase_tracker.get_value()
        front_view.wing_amplitude = wing_amplitude

        def update_path_flight(_mob, alpha):
            front_view.restore()

            progress = smooth(alpha)
            current_point_3d = self._evaluate_smooth_path_point(normalized_points, progress)
            tangent_alpha = min(progress + 1e-3, 1.0)
            tangent_point_3d = self._evaluate_smooth_path_point(normalized_points, tangent_alpha)
            current_projection = self._project_point_to_scene(current_point_3d)
            main_shift = current_projection - start_projection
            current_scale = self._compute_distance_based_scale(
                current_point_3d=current_point_3d,
                start_point_3d=start_point_3d,
                observer_point_3d=observer_point_3d,
            )
            if target_scale_ratio is not None:
                current_scale = min(current_scale, target_scale_ratio)

            front_anchor = front_view.get_primary_anchor()
            sway = RIGHT * sway_amplitude * np.sin(np.pi * progress)
            bob = UP * bob_amplitude * np.sin(np.pi * progress)

            front_view.wing_phase_tracker.set_value(start_phase + alpha * wing_cycles * TAU)
            front_view.character_group.shift(main_shift + sway + bob)
            if orient_to_path:
                tangent_xy = tangent_point_3d[:2] - current_point_3d[:2]
                tangent_norm = np.linalg.norm(tangent_xy)
                if tangent_norm > 1e-8:
                    path_angle = np.arctan2(tangent_xy[1], tangent_xy[0])
                    body_rotation = np.clip(-0.35 * path_angle, -max_path_rotation, max_path_rotation)
                    front_view.character_group.rotate(
                        body_rotation,
                        about_point=front_view.centro_torax.get_center(),
                    )
            if fit_scale_to_frame:
                max_frame_scale = self._compute_frame_fit_scale(
                    front_view.character_group,
                    about_point=front_anchor,
                    frame_margin=frame_margin,
                )
                current_scale = min(current_scale, max_frame_scale)
            self._scale_view_about_anchor(
                front_view.character_group,
                current_scale,
                about_point=front_anchor,
            )
            front_view.project_shadow(
                anchor_x=front_view.centro_torax.get_center()[0],
                altitude=front_view.get_altitude_above_ground(),
                opacity_scale=1.0 - 0.18 * progress,
                depth_z=current_point_3d[2],
                reference_depth_z=start_point_3d[2],
            )
            self._current_ground_depth_z = float(current_point_3d[2])

        return UpdateFromAlphaFunc(
            self,
            update_path_flight,
            run_time=run_time,
            rate_func=smooth,
        )

    def get_approach_animation(
        self,
        run_time=1.8,
        approach_shift=LEFT * 1.45 + DOWN * 0.8,
        start_point_3d=None,
        end_point_3d=None,
        observer_point_3d=(0.0, 0.0, 4.0),
        wing_cycles=4,
        wing_amplitude=0.4,
        target_scale_ratio=1.35,
        bob_amplitude=0.12,
        sway_amplitude=0.1,
        fit_scale_to_frame=True,
        frame_margin=0.35,
    ):
        if self.view_name != "front":
            raise ValueError("get_approach_animation() requiere que CigarrinActor este en vista 'front'.")

        if start_point_3d is not None and end_point_3d is not None:
            return self.get_path_flight_animation(
                control_points_3d=[start_point_3d, end_point_3d],
                run_time=run_time,
                wing_cycles=wing_cycles,
                wing_amplitude=wing_amplitude,
                observer_point_3d=observer_point_3d,
                target_scale_ratio=target_scale_ratio,
                sway_amplitude=sway_amplitude,
                bob_amplitude=bob_amplitude,
                fit_scale_to_frame=fit_scale_to_frame,
                frame_margin=frame_margin,
            )

        front_view = self.active_view
        front_view.save_state()
        start_phase = front_view.wing_phase_tracker.get_value()
        front_view.wing_amplitude = wing_amplitude

        # Ya sabemos que start_point_3d o end_point_3d son None aquí 
        # debido al return temprano anterior.
        observer_point_3d = self._as_point_3d(observer_point_3d)
        travel_vector_3d = np.array(approach_shift, dtype=float)
        visible_shift = np.array(approach_shift, dtype=float)

        total_travel = np.linalg.norm(travel_vector_3d)

        def update_approach(_mob, alpha):
            front_view.restore()

            progress = smooth(alpha)
            front_anchor = front_view.get_primary_anchor()
            main_shift = visible_shift * progress
            
            travel_ratio = (
                np.linalg.norm(travel_vector_3d * progress) / max(total_travel, 1e-6)
                if total_travel > 1e-8
                else 0.0
            )
            current_scale = 1.0 + (target_scale_ratio - 1.0) * travel_ratio
            
            sway = RIGHT * sway_amplitude * np.sin(np.pi * progress)
            bob = UP * bob_amplitude * np.sin(np.pi * progress)

            front_view.wing_phase_tracker.set_value(start_phase + alpha * wing_cycles * TAU)
            front_view.character_group.shift(main_shift + sway + bob)
            self._scale_view_about_anchor(
                front_view.character_group,
                current_scale,
                about_point=front_anchor,
            )
            front_view.project_shadow(
                anchor_x=front_view.centro_torax.get_center()[0],
                altitude=front_view.get_altitude_above_ground(),
                opacity_scale=1.0 - 0.18 * progress,
            )

        return UpdateFromAlphaFunc(
            self,
            update_approach,
            run_time=run_time,
            rate_func=smooth,
        )

    def get_descent_animation(
        self,
        run_time=2.2,
        descent_shift=DOWN * 1.5 + LEFT * 0.5,
        wing_cycles=6,
        wing_amplitude=0.32,
        front_body_rotation=PI / 2,
        side_scale_multiplier=1.0,
        side_stroke_multiplier=1.0,
        bounce_amplitude=0.08,
        final_heading_3d=None,
        final_ground_point_3d=None,
        observer_point_3d=None,
        reference_point_3d=None,
        transition_mode="cb_to_bd",
    ):
        if self.view_name != "front":
            raise ValueError("get_descent_animation() requiere que CigarrinActor este en vista 'front'.")

        front_view = self.active_view
        side_probe = CigarrinSideView()
        side_scale_ratio = self._compute_side_scale_ratio(
            front_view,
            side_probe,
            side_scale_multiplier,
        )
        side_view = self._prepare_side_landing_view(
            front_view,
            scale_target_ratio=side_scale_ratio,
            wing_amplitude=0.22,
            stroke_multiplier=side_stroke_multiplier,
        )
        front_to_side_ground_offset = self.compute_front_to_side_ground_offset(
            front_view=front_view,
            side_view=side_view,
            side_scale_multiplier=side_scale_multiplier,
            side_stroke_multiplier=side_stroke_multiplier,
        )
        self.add(side_view)

        front_view.save_state()
        side_view.save_state()
        start_phase = front_view.wing_phase_tracker.get_value()
        front_view.wing_amplitude = wing_amplitude
        state = {"finalized": False}
        final_ground_point_3d = (
            None if final_ground_point_3d is None else self._as_point_3d(final_ground_point_3d)
        )

        block_ground_correction = np.zeros(3)
        if final_ground_point_3d is not None:
            front_view.restore()
            side_view.restore()
            front_view.character_group.shift(descent_shift)
            front_view.character_group.rotate(
                front_body_rotation,
                about_point=front_view.centro_torax.get_center(),
            )
            front_head_center = front_view.centro_cabeza.get_center()
            side_view.character_group.shift(descent_shift)
            head_alignment_delta = front_head_center - side_view.centro_cabeza.get_center()
            side_view.character_group.shift(head_alignment_delta)
            nominal_ground_contact = side_view.get_ground_contact_point().copy()
            desired_ground_contact = side_view.ground_plane.project_ground_point(final_ground_point_3d)
            block_ground_correction = desired_ground_contact - nominal_ground_contact
            front_view.restore()
            side_view.restore()

        def apply_front_visibility(wing_fade, head_fade, body_fade):
            front_view.alas.set_opacity(1.0 - wing_fade)
            front_view.cabeza.set_opacity(1.0 - head_fade)
            front_view.cuerpo.set_opacity(1.0 - body_fade)
            front_view.patas.set_opacity(1.0 - body_fade)
            front_view.antenas.set_opacity(1.0 - body_fade)
            front_view.brazos.set_opacity(1.0 - body_fade)
            if hasattr(front_view, "_apply_eye_visibility"):
                front_view._apply_eye_visibility(1.0 - head_fade)

        def apply_side_visibility(wing_fade, head_fade, body_fade):
            side_view.alas.set_opacity(wing_fade)
            side_view.cabeza.set_opacity(head_fade)
            side_view.cuerpo.set_opacity(body_fade)
            side_view.programmatic_legs.set_opacity(body_fade)
            side_view.antenas.set_opacity(body_fade)
            side_view.articulaciones.set_opacity(body_fade)
            side_view.reference_group.set_opacity(0.0)

        def update_descent(_mob, alpha):
            front_view.restore()
            side_view.restore()

            progress = smooth(alpha)
            travel = descent_shift * progress
            front_view.wing_phase_tracker.set_value(start_phase + alpha * wing_cycles * TAU)
            if hasattr(side_view, "wing_phase_tracker"):
                side_view.wing_phase_tracker.set_value(start_phase + alpha * wing_cycles * TAU)

            # Rampas de transición más suaves y solapadas
            wing_fade = self._ramp(alpha, 0.15, 0.65)
            head_fade = self._ramp(alpha, 0.30, 0.75)
            body_fade = self._ramp(alpha, 0.60, 0.92)
            impact_progress = self._ramp(alpha, 0.88, 1.0)

            front_view.character_group.shift(travel)
            front_view.character_group.rotate(
                front_body_rotation * progress,
                about_point=front_view.centro_torax.get_center(),
            )

            front_head_center = front_view.centro_cabeza.get_center()
            side_view.character_group.shift(travel)
            head_alignment_delta = front_head_center - side_view.centro_cabeza.get_center()
            side_view.character_group.shift(head_alignment_delta)
            block_shift = block_ground_correction * progress
            front_view.character_group.shift(block_shift)
            side_view.character_group.shift(block_shift)

            shadow_weights = self._compute_transition_shadow_weights(body_fade)
            shadow_depth_z = (
                final_ground_point_3d[2]
                if final_ground_point_3d is not None
                else (0.0 if reference_point_3d is None else reference_point_3d[2])
            )

            if final_ground_point_3d is not None:
                front_shadow_ground_point_3d = self._compute_transition_shadow_ground_point(
                    start_ground_point_3d=np.array(
                        [front_view.get_shadow_anchor_x(), 0.0, shadow_depth_z]
                    ),
                    target_ground_point_3d=final_ground_point_3d,
                    altitude=front_view.get_altitude_above_ground(),
                    reference_altitude=front_view._shadow_reference_altitude,
                )
                side_shadow_ground_point_3d = self._compute_transition_shadow_ground_point(
                    start_ground_point_3d=np.array(
                        [side_view.get_shadow_anchor_x(), 0.0, shadow_depth_z]
                    ),
                    target_ground_point_3d=final_ground_point_3d,
                    altitude=side_view.get_altitude_above_ground(),
                    reference_altitude=side_view._shadow_reference_altitude,
                )
                front_view.project_shadow(
                    altitude=front_view.get_altitude_above_ground(),
                    opacity_scale=shadow_weights["front"],
                    depth_z=shadow_depth_z,
                    ground_point_3d=front_shadow_ground_point_3d,
                    reference_depth_z=None if reference_point_3d is None else reference_point_3d[2],
                )
                side_view.project_shadow(
                    altitude=side_view.get_altitude_above_ground(),
                    opacity_scale=shadow_weights["side"],
                    depth_z=shadow_depth_z,
                    ground_point_3d=side_shadow_ground_point_3d,
                    reference_depth_z=None if reference_point_3d is None else reference_point_3d[2],
                )
            else:
                shadow_x = front_view.centro_torax.get_center()[0] + (
                    side_view.centro_torax.get_center()[0] - front_view.centro_torax.get_center()[0]
                ) * body_fade
                front_view.project_shadow(
                    anchor_x=shadow_x,
                    altitude=front_view.get_altitude_above_ground(),
                    opacity_scale=shadow_weights["front"],
                )
                side_view.project_shadow(
                    anchor_x=shadow_x,
                    altitude=side_view.get_altitude_above_ground(),
                    opacity_scale=shadow_weights["side"],
                )

            apply_front_visibility(wing_fade, head_fade, body_fade)
            apply_side_visibility(wing_fade, head_fade, body_fade)

            # Efecto de impacto (Squash and Stretch)
            if impact_progress > 0:
                # Usamos una curva de seno para que el rebote sea natural
                bounce_factor = np.sin(impact_progress * PI)
                squash = 1.0 - bounce_amplitude * bounce_factor
                stretch = 1.0 + bounce_amplitude * 0.5 * bounce_factor
                side_view.character_group.scale(
                    np.array([stretch, squash, 1.0]),
                    about_point=side_view.character_group.get_bottom()
                )

            if alpha >= 1.0 - 1e-6 and not state["finalized"]:
                if final_ground_point_3d is not None:
                    target_ground_contact_point = side_view.ground_plane.project_ground_point(
                        final_ground_point_3d
                    )
                else:
                    target_ground_contact_point = front_view.get_primary_anchor() + front_to_side_ground_offset
                ground_contact_delta = target_ground_contact_point - side_view.get_ground_contact_point()
                side_view.character_group.shift(ground_contact_delta)
                side_view.shadow.shift(ground_contact_delta)

                # Sincronización limpia de posición: el Actor absorbe el lugar de aterrizaje
                # para que el Sticker sea lógicamente "el punto en el suelo".
                visual_pos = side_view.get_primary_anchor()
                parent_anchor = self.get_primary_anchor()
                shift_delta = visual_pos - parent_anchor

                # Movemos al padre al destino visual
                self.shift(shift_delta)
                
                # Compensamos en el hijo para que no se mueva visualmente 
                # y su offset local sea 0 respecto al nuevo centro del padre.
                side_view.character_group.shift(-shift_delta)
                side_view.shadow.shift(-shift_delta)

                self.remove(front_view)
                self.active_view = side_view
                side_view.alas.set_opacity(1.0)
                side_view.cabeza.set_opacity(1.0)
                side_view.cuerpo.set_opacity(1.0)
                side_view.programmatic_legs.set_opacity(1.0)
                side_view.antenas.set_opacity(1.0)
                side_view.articulaciones.set_opacity(1.0)
                side_view.shadow.set_opacity(side_view._shadow_base_opacity)
                side_view.reference_group.set_opacity(0.0)
                transition_ground_point_3d = (
                    self.get_ground_plane_point(x=target_ground_contact_point[0])
                    if final_ground_point_3d is None
                    else final_ground_point_3d.copy()
                )
                side_view.project_shadow(
                    anchor_x=side_view.centro_torax.get_center()[0],
                    altitude=side_view.get_altitude_above_ground(),
                    opacity_scale=1.0,
                    depth_z=transition_ground_point_3d[2],
                    ground_point_3d=transition_ground_point_3d,
                    reference_depth_z=None if reference_point_3d is None else reference_point_3d[2],
                )

                # Guardamos este estado limpio para futuras animaciones (caminar, parpadear)
                side_view.save_state()
                self.set_last_transition_state(
                    self.build_transition_state(
                        ground_point_3d=transition_ground_point_3d,
                        tangent_3d=final_heading_3d,
                        observer_point_3d=observer_point_3d,
                        reference_point_3d=reference_point_3d,
                        mode=transition_mode,
                    )
                )
                state["finalized"] = True

        return UpdateFromAlphaFunc(
            self,
            update_descent,
            run_time=run_time,
            rate_func=smooth,
        )

    def get_path_landing_animation(
        self,
        control_points_3d,
        descent_shift,
        run_time_approach=10.0,
        run_time_descent=4.5,
        observer_point_3d=(0.0, 0.0, 4.0),
        wing_cycles_approach=18,
        wing_cycles_descent=10,
        wing_amplitude_approach=0.52,
        wing_amplitude_descent=0.38,
        target_scale_ratio=1.68,
        bob_amplitude=0.12,
        sway_amplitude=0.1,
        orient_to_path=True,
        max_path_rotation=0.4,
        front_body_rotation=PI / 2,
        side_scale_multiplier=1.4,
        side_stroke_multiplier=0.9999,
        bounce_amplitude=0.08,
        fit_scale_to_frame=True,
        frame_margin=0.35,
    ):
        if self.view_name != "front":
            raise ValueError("get_path_landing_animation() requiere que CigarrinActor este en vista 'front'.")

        normalized_points = self._normalize_control_points_3d(control_points_3d)
        start_point_3d = normalized_points[0]
        end_point_3d = normalized_points[-1]
        start_projection = self._project_point_to_scene(start_point_3d)
        observer_point_3d = self._as_point_3d(observer_point_3d)

        front_view = self.active_view
        front_view.save_state()
        start_phase = front_view.wing_phase_tracker.get_value()

        def apply_path_state(path_progress, phase_value, wing_amplitude):
            front_view.restore()

            eased_progress = smooth(path_progress)
            current_point_3d = self._evaluate_smooth_path_point(normalized_points, eased_progress)
            tangent_alpha = min(eased_progress + 1e-3, 1.0)
            tangent_point_3d = self._evaluate_smooth_path_point(normalized_points, tangent_alpha)
            current_projection = self._project_point_to_scene(current_point_3d)
            main_shift = current_projection - start_projection
            current_scale = self._compute_distance_based_scale(
                current_point_3d=current_point_3d,
                start_point_3d=start_point_3d,
                observer_point_3d=observer_point_3d,
            )
            if target_scale_ratio is not None:
                current_scale = min(current_scale, target_scale_ratio)

            front_anchor = front_view.get_primary_anchor()
            sway = RIGHT * sway_amplitude * np.sin(np.pi * eased_progress)
            bob = UP * bob_amplitude * np.sin(np.pi * eased_progress)

            front_view.wing_amplitude = wing_amplitude
            front_view.wing_phase_tracker.set_value(phase_value)
            front_view.character_group.shift(main_shift + sway + bob)
            if orient_to_path:
                tangent_xy = tangent_point_3d[:2] - current_point_3d[:2]
                tangent_norm = np.linalg.norm(tangent_xy)
                if tangent_norm > 1e-8:
                    path_angle = np.arctan2(tangent_xy[1], tangent_xy[0])
                    body_rotation = np.clip(-0.35 * path_angle, -max_path_rotation, max_path_rotation)
                    front_view.character_group.rotate(
                        body_rotation,
                        about_point=front_view.centro_torax.get_center(),
                    )
            if fit_scale_to_frame:
                max_frame_scale = self._compute_frame_fit_scale(
                    front_view.character_group,
                    about_point=front_anchor,
                    frame_margin=frame_margin,
                )
                current_scale = min(current_scale, max_frame_scale)
            self._scale_view_about_anchor(
                front_view.character_group,
                current_scale,
                about_point=front_anchor,
            )
            front_view.project_shadow(
                anchor_x=front_view.centro_torax.get_center()[0],
                altitude=front_view.get_altitude_above_ground(),
                opacity_scale=1.0 - 0.18 * eased_progress,
                depth_z=current_point_3d[2],
                reference_depth_z=start_point_3d[2],
            )
            self._current_ground_depth_z = float(current_point_3d[2])
            return current_point_3d, current_scale

        # Precompute the exact state at C and prepare the lateral view from that pose.
        front_view.restore()
        _, c_scale = apply_path_state(
            path_progress=1.0,
            phase_value=start_phase + wing_cycles_approach * TAU,
            wing_amplitude=wing_amplitude_approach,
        )
        side_probe = CigarrinSideView()
        side_scale_ratio = self._compute_side_scale_ratio(
            front_view,
            side_probe,
            side_scale_multiplier,
        )
        side_view = self._prepare_side_landing_view(
            front_view,
            scale_target_ratio=side_scale_ratio,
            wing_amplitude=max(0.22, wing_amplitude_descent * 0.6),
            stroke_multiplier=side_stroke_multiplier,
        )
        self.add(side_view)
        side_view.save_state()
        front_view.restore()

        total_run_time = run_time_approach + run_time_descent
        split_alpha = run_time_approach / max(total_run_time, 1e-6)
        state = {"finalized": False}

        def apply_front_visibility(wing_fade, head_fade, body_fade):
            front_view.alas.set_opacity(1.0 - wing_fade)
            front_view.cabeza.set_opacity(1.0 - head_fade)
            front_view.cuerpo.set_opacity(1.0 - body_fade)
            front_view.patas.set_opacity(1.0 - body_fade)
            front_view.antenas.set_opacity(1.0 - body_fade)
            front_view.brazos.set_opacity(1.0 - body_fade)
            if hasattr(front_view, "_apply_eye_visibility"):
                front_view._apply_eye_visibility(1.0 - head_fade)

        def apply_side_visibility(wing_fade, head_fade, body_fade):
            side_view.alas.set_opacity(wing_fade)
            side_view.cabeza.set_opacity(head_fade)
            side_view.cuerpo.set_opacity(body_fade)
            side_view.programmatic_legs.set_opacity(body_fade)
            side_view.antenas.set_opacity(body_fade)
            side_view.articulaciones.set_opacity(body_fade)
            side_view.reference_group.set_opacity(0.0)

        def update_landing(_mob, alpha):
            if alpha <= split_alpha:
                path_progress = alpha / max(split_alpha, 1e-6)
                phase_value = start_phase + path_progress * wing_cycles_approach * TAU
                apply_path_state(path_progress, phase_value, wing_amplitude_approach)
                side_view.restore()
                side_view.set_opacity(0.0)
                side_view.reference_group.set_opacity(0.0)
                return

            descent_progress = (alpha - split_alpha) / max(1.0 - split_alpha, 1e-6)
            phase_value = (
                start_phase
                + wing_cycles_approach * TAU
                + descent_progress * wing_cycles_descent * TAU
            )

            apply_path_state(1.0, phase_value, wing_amplitude_descent)
            side_view.restore()
            if hasattr(side_view, "wing_phase_tracker"):
                side_view.wing_phase_tracker.set_value(phase_value)
                side_view.wing_amplitude = max(0.22, wing_amplitude_descent * 0.6)

            progress = smooth(descent_progress)
            travel = descent_shift * progress
            wing_fade = self._ramp(descent_progress, 0.15, 0.65)
            head_fade = self._ramp(descent_progress, 0.30, 0.75)
            body_fade = self._ramp(descent_progress, 0.60, 0.92)
            impact_progress = self._ramp(descent_progress, 0.88, 1.0)

            front_view.character_group.shift(travel)
            front_view.character_group.rotate(
                front_body_rotation * progress,
                about_point=front_view.centro_torax.get_center(),
            )

            front_head_center = front_view.centro_cabeza.get_center()
            side_view.character_group.shift(travel)
            head_alignment_delta = front_head_center - side_view.centro_cabeza.get_center()
            side_view.character_group.shift(head_alignment_delta)

            shadow_weights = self._compute_transition_shadow_weights(body_fade)
            front_shadow_ground_point_3d = self._compute_transition_shadow_ground_point(
                start_ground_point_3d=np.array(
                    [front_view.get_shadow_anchor_x(), 0.0, end_point_3d[2]]
                ),
                target_ground_point_3d=end_point_3d,
                altitude=front_view.get_altitude_above_ground(),
                reference_altitude=front_view._shadow_reference_altitude,
            )
            side_shadow_ground_point_3d = self._compute_transition_shadow_ground_point(
                start_ground_point_3d=np.array(
                    [side_view.get_shadow_anchor_x(), 0.0, end_point_3d[2]]
                ),
                target_ground_point_3d=end_point_3d,
                altitude=side_view.get_altitude_above_ground(),
                reference_altitude=side_view._shadow_reference_altitude,
            )

            front_view.project_shadow(
                altitude=front_view.get_altitude_above_ground(),
                opacity_scale=shadow_weights["front"],
                depth_z=end_point_3d[2],
                ground_point_3d=front_shadow_ground_point_3d,
                reference_depth_z=start_point_3d[2],
            )
            side_view.project_shadow(
                altitude=side_view.get_altitude_above_ground(),
                opacity_scale=shadow_weights["side"],
                depth_z=end_point_3d[2],
                ground_point_3d=side_shadow_ground_point_3d,
                reference_depth_z=start_point_3d[2],
            )

            apply_front_visibility(wing_fade, head_fade, body_fade)
            apply_side_visibility(wing_fade, head_fade, body_fade)

            if impact_progress > 0:
                bounce_factor = np.sin(impact_progress * PI)
                squash = 1.0 - bounce_amplitude * bounce_factor
                stretch = 1.0 + bounce_amplitude * 0.5 * bounce_factor
                side_view.character_group.scale(
                    np.array([stretch, squash, 1.0]),
                    about_point=side_view.character_group.get_bottom(),
                )

            if alpha >= 1.0 - 1e-6 and not state["finalized"]:
                # Sincronización completa de Escala y Posición 3D
                visual_pos = side_view.get_primary_anchor()
                
                # 1. El padre absorbe la escala de profundidad del trayecto
                self.scale(c_scale, about_point=self.get_primary_anchor())
                # El hijo compensa la escala del padre para no duplicar el tamaño visual
                side_view.scale(1/c_scale, about_point=self.get_primary_anchor())

                # 2. El padre absorbe la posición final
                shift_delta = visual_pos - self.get_primary_anchor()
                self.shift(shift_delta)
                # El hijo compensa para quedar en offset local 0
                side_view.character_group.shift(-shift_delta)
                side_view.shadow.shift(-shift_delta)
                
                # 3. Guardar estado base para que el 'walk' empiece desde aquí
                side_view.save_state()

                self.remove(front_view)
                self.active_view = side_view
                side_view.alas.set_opacity(1.0)
                side_view.cabeza.set_opacity(1.0)
                side_view.cuerpo.set_opacity(1.0)
                side_view.programmatic_legs.set_opacity(1.0)
                side_view.antenas.set_opacity(1.0)
                side_view.articulaciones.set_opacity(1.0)
                side_view.shadow.set_opacity(side_view._shadow_base_opacity)
                side_view.reference_group.set_opacity(0.0)
                self._current_ground_depth_z = float(end_point_3d[2])
                state["finalized"] = True

        return UpdateFromAlphaFunc(
            self,
            update_landing,
            run_time=total_run_time,
            rate_func=linear,
        )

    def get_landing_animation(
        self,
        run_time=3.8,
        landing_shift=DOWN * 2.3 + LEFT * 1.95,
        wing_cycles=10,
        wing_amplitude=0.4,
        approach_fraction=0.46,
        hover_height=1.45,
        approach_sway=0.1,
        bob_amplitude=0.12,
        front_body_rotation=PI / 2,
        side_scale_multiplier=1.0,
        side_stroke_multiplier=1.0,
        fit_scale_to_frame=True,
        frame_margin=0.35,
    ):
        if self.view_name != "front":
            raise ValueError("get_landing_animation() requiere que CigarrinActor este en vista 'front'.")

        approach_run_time = run_time * approach_fraction
        descent_run_time = run_time - approach_run_time
        hover_shift = landing_shift + UP * hover_height
        descent_shift = landing_shift - hover_shift
        approach_cycles = max(1, int(round(wing_cycles * approach_fraction)))
        descent_cycles = max(1, wing_cycles - approach_cycles)
        approach_scale_ratio = 1.0 + 0.55 * side_scale_multiplier

        return Succession(
            self.get_approach_animation(
                run_time=approach_run_time,
                approach_shift=hover_shift,
                wing_cycles=approach_cycles,
                wing_amplitude=wing_amplitude,
                target_scale_ratio=approach_scale_ratio,
                bob_amplitude=bob_amplitude,
                sway_amplitude=approach_sway,
                fit_scale_to_frame=fit_scale_to_frame,
                frame_margin=frame_margin,
            ),
            self.get_descent_animation(
                run_time=descent_run_time,
                descent_shift=descent_shift,
                wing_cycles=descent_cycles,
                wing_amplitude=max(0.22, wing_amplitude * 0.8),
                front_body_rotation=front_body_rotation,
                side_scale_multiplier=side_scale_multiplier,
                side_stroke_multiplier=side_stroke_multiplier,
            ),
        )

    def get_ground_path_walk_animation(
        self,
        control_points_3d,
        steps=3,
        run_time=2.8,
        bob_amplitude=0.08,
        shadow_squash=0.08,
        orient_to_path=True,
        max_path_rotation=PI / 6,
        observer_point_3d=None,
        target_scale_ratio=None,
        transition_state=None,
        local_control_offsets=None,
    ):
        """
        Anima al cigarrín caminando a lo largo de una trayectoria 3D en el plano del suelo.
        
        Requiere que CigarrinActor esté en vista 'side' (generalmente después del aterrizaje).
        Esto corresponde al segmento BD (desplazamiento en el plano tras aterrizar).
        
        Parámetros:
        -----------
        control_points_3d : list of (x, y, z) or (x, y)
            Puntos de control para una curva Catmull-Rom suave. Para BD se
            recomienda usar puntos del plano suelo con la forma (x, 0, z).
            La componente Y del mundo se ignora por compatibilidad.
        steps : int
            Número de ciclos de caminar durante la trayectoria (afecta frecuencia de patas).
        run_time : float
            Duración total de la animación en segundos.
        bob_amplitude : float
            Amplitud del movimiento vertical (arriba-abajo) durante el caminar.
        shadow_squash : float
            Amplitud de la deformación vertical de la sombra durante el ciclo de caminar.
        orient_to_path : bool
            Si True, el cuerpo del cigarrín se rota automáticamente hacia la dirección 
            del movimiento, creando un efecto más natural.
        max_path_rotation : float
            Ángulo máximo de rotación del cuerpo en radianes (default: π/6 ≈ 30°).
        observer_point_3d : tuple[float, float, float]
            Punto de observación para calcular la escala por profundidad durante la caminata.
            Como BD vive en el plano del suelo, la componente Y se aplana internamente.
        target_scale_ratio : float | None
            Tope opcional para la escala por profundidad.
            
        Retorna:
        --------
        UpdateFromAlphaFunc
            Animación que puede usarse con self.play().
            
        Ejemplo:
        --------
            cigarrin = CigarrinActor(view="side")
            trayectoria = [
                np.array([0.0, 0.0, 0.0]),
                np.array([-1.0, 0.0, 2.0]),
                np.array([-2.0, 0.0, 4.0]),
            ]
            self.play(cigarrin.get_ground_path_walk_animation(
                control_points_3d=trayectoria,
                steps=4,
                run_time=3.0,
            ))
        """
        if self.view_name != "side":
            raise ValueError(
                f"get_ground_path_walk_animation() requiere que CigarrinActor esté en vista 'side'. "
                f"Actual: '{self.view_name}'. Usa set_view('side') o espera a que get_descent_animation() termine."
            )

        resolved_transition_state = (
            self.get_last_transition_state() if transition_state is None else transition_state
        )
        if local_control_offsets is not None:
            if resolved_transition_state is None:
                raise ValueError(
                    "local_control_offsets requiere un transition_state explícito o uno guardado previamente."
                )
            resolved_control_points_3d = self.build_ground_path_from_transition_state(
                resolved_transition_state,
                local_control_offsets=local_control_offsets,
            )
        else:
            resolved_control_points_3d = list(control_points_3d)
            if resolved_transition_state is not None:
                normalized_points = self._normalize_control_points_3d(resolved_control_points_3d)
                normalized_points[0] = np.array(
                    resolved_transition_state["geometry"]["ground_point_3d"],
                    dtype=float,
                )
                resolved_control_points_3d = normalized_points

        if observer_point_3d is None:
            if resolved_transition_state is not None:
                observer_point_3d = resolved_transition_state["projection"]["observer_point_3d"]
            else:
                observer_point_3d = (0.0, 0.0, 4.0)

        return self.active_view.get_walk_path_animation(
            control_points_3d=resolved_control_points_3d,
            steps=steps,
            run_time=run_time,
            bob_amplitude=bob_amplitude,
            shadow_squash=shadow_squash,
            orient_to_path=orient_to_path,
            max_path_rotation=max_path_rotation,
            observer_point_3d=observer_point_3d,
            target_scale_ratio=target_scale_ratio,
            on_path_state=lambda current_point_3d, current_scale, _alpha: (
                self.set_ground_depth_z(current_point_3d[2]),
                self.set_last_transition_state(
                    self.build_transition_state(
                        ground_point_3d=current_point_3d,
                        point_3d=current_point_3d,
                        observer_point_3d=observer_point_3d,
                        reference_point_3d=resolved_control_points_3d[0],
                        mode="bd",
                    )
                ),
            ),
        )

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        active_view = self.__dict__.get("active_view")
        if active_view is None:
            raise AttributeError(name)
        return getattr(active_view, name)
 
