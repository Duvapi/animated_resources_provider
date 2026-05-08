import numpy as np
from manim import BLUE_D, DOWN, LEFT, ORIGIN, PI, RIGHT, Scene, UP, VGroup, VMobject, YELLOW_D, Dot, Line

from stickers.cigarrin import CigarrinActor


class ProbarAterrizajeCigarrin(Scene):
    """Escena integrada para validar la continuidad AC -> CB -> BD."""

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

    def construct(self):
        punto_a_3d = np.array([1.25, 1.45, -20.0])
        punto_p1_3d = np.array([2.8, 2.2, -15.5])
        punto_p2_3d = np.array([-0.15, 1.8, -12.0])
        punto_p3_3d = np.array([-0.15, 1.25, -10.0])
        punto_p4_3d = np.array([-0.4, 0.5, -5.0])
        punto_c_3d = np.array([0.0, 0.0, -4.0])
        trayectoria_ac_3d = [
            punto_a_3d,
            punto_p1_3d,
            punto_p2_3d,
            punto_p3_3d,
            punto_p4_3d,
            punto_c_3d,
        ]

        punto_a = ORIGIN + RIGHT * punto_a_3d[0] + UP * punto_a_3d[1]
        suelo_y = -1.5
        horizonte_y = 1.2
        observador_3d = np.array([0.0, 1.8, 5.0])
        distancia_descenso = punto_c_3d[1] - suelo_y
        suelo_inicio_bd_3d = np.array([-1.55, 0.0, punto_c_3d[2]])
        punto_d1_3d = suelo_inicio_bd_3d + np.array([-0.65, 0.0, -2.4])
        punto_d2_3d = suelo_inicio_bd_3d + np.array([-1.25, 0.0, -0.8])
        punto_d3_3d = suelo_inicio_bd_3d + np.array([-1.75, 0.0, 1.9])
        punto_d4_3d = suelo_inicio_bd_3d + np.array([-2.45, 0.0, 4.8])
        trayectoria_bd_3d = [
            suelo_inicio_bd_3d,
            punto_d1_3d,
            punto_d2_3d,
            punto_d3_3d,
            punto_d4_3d,
        ]

        cigarrin = CigarrinActor(view="front").scale(0.8).move_to(punto_a)
        cigarrin.configure_ground_projection(
            ground_y=suelo_y,
            horizon_y=horizonte_y,
            observer_point_3d=observador_3d,
            depth_far=punto_a_3d[2],
            depth_near=punto_c_3d[2],
        )
        suelo = Line(LEFT * 7.5, LEFT * 7.5 + np.array([15.0, 0.0, 0.0]))
        suelo.set_stroke(color=BLUE_D, width=2.5, opacity=0.32)
        suelo.shift(UP * suelo_y)
        grilla_suelo = cigarrin.ground_plane.build_grid_mobject(
            x_range=(-7.5, 3.0),
            depth_range=(-18.0, 2.5),
            x_step=1.0,
            depth_step=1.0,
            line_opacity=0.18,
            outline_opacity=0.32,
            outline_color=BLUE_D,
        )
        overlay_ac = self._build_visible_flight_path(trayectoria_ac_3d)
        overlay_bd = cigarrin.ground_plane.build_path_mobject(
            control_points_3d=trayectoria_bd_3d,
            path_color=YELLOW_D,
            path_width=3.0,
            path_opacity=0.82,
            control_point_radius=0.04,
            control_polygon_opacity=0.24,
        )

        self.add(grilla_suelo, suelo, overlay_ac, overlay_bd)
        self.add(cigarrin)
        self.wait(0.2)
        self.play(
            cigarrin.get_path_landing_animation(
                control_points_3d=trayectoria_ac_3d,
                descent_shift=DOWN * distancia_descenso + LEFT * 1.5,
                run_time_approach=10.0,
                run_time_descent=4.5,
                wing_cycles_approach=50,
                wing_cycles_descent=25,
                wing_amplitude_approach=0.8,
                wing_amplitude_descent=0.8,
                observer_point_3d=observador_3d,
                target_scale_ratio=1.68,
                bob_amplitude=0.12,
                sway_amplitude=0.1,
                orient_to_path=True,
                max_path_rotation=0.4,
                front_body_rotation=PI / 2,
                side_scale_multiplier=1.4,
                side_stroke_multiplier=0.999,
            )
        )
        self.remove(overlay_ac)

        self.wait(0.25)
        self.play(cigarrin.get_blink_animation(blinks=2, run_time=0.55))
        self.play(
            cigarrin.get_ground_path_walk_animation(
                control_points_3d=[
                    cigarrin.get_ground_plane_point(depth_z=trayectoria_bd_3d[0][2]),
                    *trayectoria_bd_3d[1:],
                ],
                steps=8,
                run_time=6.0,
                observer_point_3d=observador_3d,
                orient_to_path=True,
                max_path_rotation=PI / 10,
            )
        )
        self.wait(1.2)


# renderizar con:
# manim -pqh authoring/base/cigarrin_aterrizaje.py ProbarAterrizajeCigarrin
