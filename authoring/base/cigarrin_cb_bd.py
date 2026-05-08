import numpy as np
from manim import BLUE_D, DOWN, GRAY_B, LEFT, Line, ORIGIN, PI, RIGHT, Scene, UP, Dot, YELLOW_D

from stickers.cigarrin import CigarrinActor


class ProbarIntegracionCbBd(Scene):
    """
    Escena de authoring para integrar:
    - CB: descenso y transformación front -> side.
    - BD: caminata sobre trayectoria en el plano del suelo.
    """

    def construct(self):
        # Parámetros de authoring.
        punto_c_3d = np.array([0.0, 0.0, -4.0])
        pos_c = ORIGIN + UP * 2.0
        suelo_y = -1.5
        horizonte_y = 0.8
        observador_3d = np.array([0.0, 1.5, 5.0])
        escala_llegada = 1.35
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

        distancia_descenso = pos_c[1] - suelo_y
        heading_cb_bd_3d = np.array([descent_shift_x, 0.0, 0.0])

        cigarrin = CigarrinActor(view="front")
        cigarrin.move_to(pos_c)
        cigarrin.scale(escala_llegada)
        cigarrin.configure_ground_projection(
            ground_y=suelo_y,
            horizon_y=horizonte_y,
            observer_point_3d=observador_3d,
            depth_far=-15.0,
            depth_near=-1.0,
        )
        cigarrin.set_ground_depth_z(punto_c_3d[2])

        grilla_suelo = cigarrin.ground_plane.build_grid_mobject(
            x_range=(-8.0, 8.0),
            depth_range=(-15.0, 1.5),
            x_step=1.0,
            depth_step=1.0,
            line_opacity=0.22,
            outline_opacity=0.45,
            outline_color=BLUE_D,
        )

        self.add(grilla_suelo, cigarrin)
        self.wait(0.4)

        self.play(
            cigarrin.get_descent_animation(
                run_time=4.5,
                descent_shift=DOWN * distancia_descenso + RIGHT * descent_shift_x,
                wing_cycles=6,
                wing_amplitude=0.35,
                front_body_rotation=PI / 2,
                side_scale_multiplier=side_scale_multiplier,
                side_stroke_multiplier=0.9999,
                final_heading_3d=heading_cb_bd_3d,
                final_ground_point_3d=punto_b0_3d,
                observer_point_3d=observador_3d,
                reference_point_3d=punto_c_3d,
                transition_mode="cb_to_bd",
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
        debug_path = cigarrin.ground_plane.build_path_mobject(
            control_points_3d=trayectoria_bd_3d,
            path_color=YELLOW_D,
            path_width=3.0,
            path_opacity=0.85,
            control_point_radius=0.04,
            control_polygon_opacity=0.24,
        )

        self.add(marcador_b, guia_heading, debug_path)
        self.wait(0.2)
        self.play(cigarrin.get_blink_animation(blinks=1, run_time=0.35))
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
# manim -pqh authoring/base/cigarrin_cb_bd.py ProbarIntegracionCbBd
