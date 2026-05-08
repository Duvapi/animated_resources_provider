import numpy as np
from manim import BLUE_D, DashedLine, Dot, Ellipse, LEFT, Line, ORIGIN, RIGHT, Scene, UP, VGroup, VMobject

from stickers.cigarrin import CigarrinActor


class ProbarAproximacionCigarrin(Scene):
    """Escena de authoring para ajustar solo la fase de aproximacion A -> B."""

    @staticmethod
    def _build_visible_flight_path(control_points_3d, sample_count=120):
        normalized_points = CigarrinActor._normalize_control_points_3d(control_points_3d)
        sample_alphas = np.linspace(0.0, 1.0, max(int(sample_count), 2))
        sampled_points = [
            CigarrinActor._project_point_to_scene(
                CigarrinActor._evaluate_smooth_path_point(normalized_points, alpha)
            )
            for alpha in sample_alphas
        ]
        path = VMobject()
        path.set_points_as_corners(sampled_points)
        path.set_stroke(color=BLUE_D, width=3.0, opacity=0.65)

        control_points = VGroup(
            *[
                Dot(CigarrinActor._project_point_to_scene(point), radius=0.04, color=BLUE_D)
                for point in normalized_points
            ]
        )
        control_polygon = VGroup(
            *[
                Line(
                    CigarrinActor._project_point_to_scene(start),
                    CigarrinActor._project_point_to_scene(end),
                ).set_stroke(color=BLUE_D, width=1.25, opacity=0.22)
                for start, end in zip(normalized_points, normalized_points[1:])
            ]
        )
        return VGroup(path, control_polygon, control_points)

    @staticmethod
    def _build_shadow_cone_debug(cigarrin):
        section_count = 5
        body_marker = Dot(radius=0.045, color=BLUE_D)
        shadow_marker = Dot(radius=0.04, color=BLUE_D)
        axis_line = DashedLine(ORIGIN, ORIGIN + RIGHT, dash_length=0.08)
        axis_line.set_stroke(color=BLUE_D, width=2.0, opacity=0.55)
        left_edge = Line(ORIGIN, ORIGIN + RIGHT).set_stroke(color=BLUE_D, width=1.6, opacity=0.5)
        right_edge = Line(ORIGIN, ORIGIN + RIGHT).set_stroke(color=BLUE_D, width=1.6, opacity=0.5)
        top_diameter = Line(ORIGIN, ORIGIN + RIGHT).set_stroke(color=BLUE_D, width=1.4, opacity=0.42)
        section_ellipses = VGroup(
            *[
                Ellipse(width=1.0, height=0.4).set_stroke(
                    color=BLUE_D,
                    width=1.15,
                    opacity=0.16 + 0.08 * idx,
                ).set_fill(opacity=0.0)
                for idx in range(section_count)
            ]
        )
        base_ellipse = Ellipse(width=1.0, height=0.4)
        base_ellipse.set_stroke(color=BLUE_D, width=1.7, opacity=0.68)
        base_ellipse.set_fill(opacity=0.0)

        cone_debug = VGroup(
            axis_line,
            left_edge,
            right_edge,
            top_diameter,
            section_ellipses,
            base_ellipse,
            body_marker,
            shadow_marker,
        )

        def update_cone_debug(mob):
            view = cigarrin.active_view
            if view.get_view_name() != "front":
                mob.set_opacity(0.0)
                return mob

            anchor_x = view.get_shadow_anchor_x()
            altitude = view.get_altitude_above_ground()
            depth_z = cigarrin.get_ground_depth_z()
            projection_state = view.compute_body_projection_state(
                anchor_x=anchor_x,
                altitude=altitude,
                depth_z=depth_z,
            )
            body_center = np.array(projection_state["projected_body_point"], dtype=float)
            cone_state = projection_state["cone"]
            shadow_state = projection_state["shadow"]
            shadow_center = np.array(shadow_state["projected_point"], dtype=float)

            body_half_width = max(0.22 * view.cuerpo.get_width(), 0.08) * float(cone_state["body_radius_scale"])
            shadow_half_width = body_half_width * float(cone_state["ground_radius_scale"])
            body_left = body_center + np.array([-body_half_width, 0.0, 0.0])
            body_right = body_center + np.array([body_half_width, 0.0, 0.0])
            shadow_left = shadow_center + np.array([-shadow_half_width, 0.0, 0.0])
            shadow_right = shadow_center + np.array([shadow_half_width, 0.0, 0.0])

            mob[0].put_start_and_end_on(body_center, shadow_center)
            mob[1].put_start_and_end_on(body_left, shadow_left)
            mob[2].put_start_and_end_on(body_right, shadow_right)
            mob[3].put_start_and_end_on(body_left, body_right)

            body_height = max(0.18 * view.shadow.get_height(), 0.05)
            shadow_width = max(view.shadow.get_width(), 0.18)
            shadow_height = max(view.shadow.get_height(), 0.08)
            for idx, section in enumerate(mob[4]):
                t = (idx + 1) / (len(mob[4]) + 1)
                section_center = (1.0 - t) * body_center + t * shadow_center
                section_width = 2.0 * ((1.0 - t) * body_half_width + t * shadow_half_width)
                section_height = (1.0 - t) * body_height + t * shadow_height
                ellipse = Ellipse(
                    width=max(section_width, 0.08),
                    height=max(section_height, 0.04),
                )
                ellipse.move_to(section_center)
                ellipse.set_stroke(
                    color=BLUE_D,
                    width=1.15,
                    opacity=0.16 + 0.08 * idx,
                )
                ellipse.set_fill(opacity=0.0)
                section.become(ellipse)

            ellipse = Ellipse(
                width=shadow_width,
                height=shadow_height,
            )
            ellipse.move_to(shadow_center)
            ellipse.set_stroke(color=BLUE_D, width=1.7, opacity=0.68)
            ellipse.set_fill(opacity=0.0)
            mob[5].become(ellipse)

            mob[6].move_to(body_center)
            mob[7].move_to(shadow_center)
            mob.set_opacity(1.0)
            return mob

        cone_debug.add_updater(update_cone_debug)
        return cone_debug

    def construct(self):
        punto_a_3d = np.array([1.25, 1.45, -20.0])
        punto_p1_3d = np.array([2.8, 2.2, -15.5])
        punto_p2_3d = np.array([-0.15, 1.8, -12.0])
        punto_p3_3d = np.array([-0.15, 1.25, -10.0])
        punto_p4_3d = np.array([-0.4, 0.5, -5.0])
        punto_b_3d = np.array([0.0, 0.0, -4.0])
        trayectoria_3d = [punto_a_3d, punto_p1_3d, punto_p2_3d, punto_p3_3d, punto_p4_3d, punto_b_3d]
        punto_a = ORIGIN + RIGHT * punto_a_3d[0] + UP * punto_a_3d[1]
        suelo_y = -1.5
        horizonte_y = 1.2
        observador_3d = np.array([0.0, 1.8, 5.0])

        cigarrin = CigarrinActor(view="front").scale(0.8).move_to(punto_a)
        cigarrin.configure_ground_projection(
            ground_y=suelo_y,
            horizon_y=horizonte_y,
            observer_point_3d=observador_3d,
            depth_far=punto_a_3d[2],
            depth_near=-1.0,
        )
        grilla_suelo = cigarrin.ground_plane.build_grid_mobject(
            x_range=(-8.0, 8.0),
            depth_range=(-15.0, 1.5),
            x_step=1.0,
            depth_step=1.0,
            line_opacity=0.22,
            outline_opacity=0.45,
            outline_color=BLUE_D,
        )
        suelo = Line(LEFT * 7.5, LEFT * 7.5 + np.array([15.0, 0.0, 0.0]))
        suelo.set_stroke(color=BLUE_D, width=2.5, opacity=0.32)
        suelo.shift(UP * suelo_y)
        overlay_ac = self._build_visible_flight_path(trayectoria_3d)
        cone_debug = self._build_shadow_cone_debug(cigarrin)

        self.add(grilla_suelo, suelo, overlay_ac, cigarrin, cone_debug)
        self.play(
            cigarrin.get_path_flight_animation(
                control_points_3d=trayectoria_3d,
                run_time=10.0,
                wing_cycles=50,
                wing_amplitude=0.8,
                observer_point_3d=observador_3d,
                target_scale_ratio=1.68,
                bob_amplitude=0.12,
                sway_amplitude=0.1,
                orient_to_path=True,
                max_path_rotation=0.4,
            )
        )
        self.wait(1.5)


# renderizar con: 
# manim -pqh authoring/base/cigarrin_aproximacion.py ProbarAproximacionCigarrin
