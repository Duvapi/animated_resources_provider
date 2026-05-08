import numpy as np
from manim import BLUE_D, DOWN, Dot, LEFT, Line, ORIGIN, PI, RIGHT, Scene, UP, VGroup, VMobject, YELLOW_D

from stickers.cigarrin import CigarrinActor


class ProbarIntegracionAcCbBd(Scene):
    """
    Escena de authoring para integrar:
    - AC: aproximacion en vuelo.
    - CB: descenso y transformación front -> side.
    - BD: caminata sobre trayectoria en el plano del suelo.
    """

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
        # AC: base de cigarrin_aproximacion.py enriquecida con el look de
        # cigarrin_aterrizaje.py.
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

        # CB -> BD: mismos parámetros base de cigarrin_cb_bd.py
        suelo_y = -1.5
        horizonte_y = 1.2
        observador_3d = np.array([0.0, 1.8, 5.0])
        escala_inicial = 0.8
        target_scale_ratio_ac = 1.68
        descent_shift_x = -1.5
        punto_b0_3d = np.array([descent_shift_x, 0.0, punto_c_3d[2]])
        side_scale_multiplier = 1.4
        max_path_rotation_bd = PI / 20
        longitud_tangente_inicial_bd = 0.8
        offsets_bd_desde_b = [
            np.array([-1.2, 0.0, -2.8]),
            np.array([-2.1, 0.0, -1.2]),
            np.array([-3.4, 0.0, 0.6]),
            np.array([-4.3, 0.0, 1.5]),
        ]

        punto_a = ORIGIN + RIGHT * punto_a_3d[0] + UP * punto_a_3d[1]
        distancia_descenso = punto_c_3d[1] - suelo_y
        heading_cb_bd_3d = np.array([descent_shift_x, 0.0, 0.0])

        cigarrin = CigarrinActor(view="front").scale(escala_inicial).move_to(punto_a)
        cigarrin.configure_ground_projection(
            ground_y=suelo_y,
            horizon_y=horizonte_y,
            observer_point_3d=observador_3d,
            depth_far=punto_a_3d[2],
            depth_near=-1.0,
        )
        cigarrin.set_ground_depth_z(punto_a_3d[2])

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
        overlay_ac = self._build_visible_flight_path(trayectoria_ac_3d)

        self.add(grilla_suelo, suelo, overlay_ac, cigarrin)
        self.play(
            cigarrin.get_path_flight_animation(
                control_points_3d=trayectoria_ac_3d,
                run_time=10.0,
                wing_cycles=50,
                wing_amplitude=0.8,
                observer_point_3d=observador_3d,
                target_scale_ratio=target_scale_ratio_ac,
                bob_amplitude=0.12,
                sway_amplitude=0.1,
                orient_to_path=True,
                max_path_rotation=0.4,
            )
        )
        self.remove(overlay_ac)

        self.play(
            cigarrin.get_descent_animation(
                run_time=4.5,
                descent_shift=DOWN * distancia_descenso + RIGHT * descent_shift_x,
                wing_cycles=25,
                wing_amplitude=0.8,
                front_body_rotation=PI / 2,
                side_scale_multiplier=side_scale_multiplier,
                side_stroke_multiplier=0.9999,
                final_heading_3d=heading_cb_bd_3d,
                final_ground_point_3d=punto_b0_3d,
                observer_point_3d=observador_3d,
                reference_point_3d=punto_c_3d,
                transition_mode="ac_cb_bd",
            )
        )

        estado_cb_bd = cigarrin.get_last_transition_state()
        punto_b0_3d = np.array(estado_cb_bd["geometry"]["ground_point_3d"], dtype=float)
        heading_bd_3d = np.array(estado_cb_bd["geometry"]["heading_ground_3d"], dtype=float)
        punto_b1_3d = punto_b0_3d + longitud_tangente_inicial_bd * heading_bd_3d
        trayectoria_bd_3d = [
            punto_b0_3d,
            punto_b1_3d,
            *[punto_b0_3d + offset for offset in offsets_bd_desde_b],
        ]
        overlay_bd = cigarrin.ground_plane.build_path_mobject(
            control_points_3d=trayectoria_bd_3d,
            path_color=YELLOW_D,
            path_width=3.0,
            path_opacity=0.85,
            control_point_radius=0.04,
            control_polygon_opacity=0.24,
        )

        marcador_b = Dot(
            estado_cb_bd["projection"]["projected_ground_point"],
            radius=0.055,
            color=BLUE_D,
        )
        vector_heading = estado_cb_bd["projection"]["heading_screen_vector"]
        vector_norm = np.linalg.norm(vector_heading[:2])
        vector_scale = 0.8 / max(vector_norm, 1e-8)
        guia_heading = Line(
            estado_cb_bd["projection"]["projected_ground_point"],
            estado_cb_bd["projection"]["projected_ground_point"] + vector_heading * vector_scale,
        ).set_stroke(color=BLUE_D, width=2.2, opacity=0.72)
        marcador_heading = Dot(
            estado_cb_bd["projection"]["projected_ground_point"] + vector_heading * vector_scale,
            radius=0.04,
            color=BLUE_D,
        )

        self.add(overlay_bd, marcador_b, guia_heading, marcador_heading)
        self.play(cigarrin.get_blink_animation(blinks=2, run_time=0.55))
        self.play(
            cigarrin.get_ground_path_walk_animation(
                control_points_3d=trayectoria_bd_3d,
                steps=8,
                run_time=6.0,
                transition_state=estado_cb_bd,
                orient_to_path=True,
                max_path_rotation=max_path_rotation_bd,
            )
        )
        self.wait(1.5)


# renderizar con:
# manim -pqh authoring/base/cigarrin_ac_cb_bd.py ProbarIntegracionAcCbBd
