import numpy as np
from manim import BLUE_D, DOWN, GRAY_B, LEFT, Line, ORIGIN, PI, RIGHT, Scene, UP, Dot, YELLOW_D

from stickers.cigarrin import CigarrinActor


class ProbarAterrizajeDetallado(Scene):
    """
    Escena para pulir la integración CB -> BD:
    - C: Punto de 'hover' (final de aproximación).
    - B: Punto de contacto en tierra (vista lateral).
    - D: Inicio del desplazamiento sobre el plano suelo.
    """

    def construct(self):
        # Parámetros de authoring para el empate CB -> BD.
        punto_c_3d = np.array([0.0, 0.0, -4.0])
        pos_c = ORIGIN + UP * 2.0
        suelo_y = 0.7
        horizonte_y = 1.2
        observador_3d = np.array([0.0, 1.8, 5.0])
        escala_llegada = 1.35
        descent_shift_x = -1.5
        side_scale_multiplier = 1.4
        max_path_rotation_bd = PI / 30
        offsets_locales_bd = [
            [0.55, -3.8],
            [1.05, -2.4],
            [1.55, 1.5],
            [4.0, 4.0],
        ]

        distancia_descenso = pos_c[1] - suelo_y
        heading_cb_bd_3d = np.array([descent_shift_x, 0.0, 0.0])

        suelo = Line(LEFT * 7.5, LEFT * 7.5 + np.array([15.0, 0.0, 0.0]))
        suelo.set_stroke(color=GRAY_B, width=3, opacity=0.7)
        suelo.shift(UP * suelo_y)

        cigarrin = CigarrinActor(view="front")
        cigarrin.move_to(pos_c)
        cigarrin.scale(escala_llegada)
        cigarrin.configure_ground_projection(
            ground_y=suelo_y,
            horizon_y=horizonte_y,
            observer_point_3d=observador_3d,
            depth_far=-6.5,
            depth_near=-2.5,
        )
        cigarrin.set_ground_depth_z(punto_c_3d[2])

        grilla_suelo = cigarrin.ground_plane.build_grid_mobject(
            x_range=(-7.5, 2.5),
            depth_range=(-8.0, 3.0),
            x_step=1.0,
            depth_step=1.0,
            line_opacity=0.18,
            outline_opacity=0.32,
            outline_color=BLUE_D,
        )

        self.add(grilla_suelo, suelo, cigarrin)
        self.wait(0.5)

        self.play(
            cigarrin.get_descent_animation(
                run_time=4.5,
                descent_shift=DOWN * distancia_descenso + RIGHT * descent_shift_x,
                wing_cycles=6,
                wing_amplitude=0.35,
                front_body_rotation=PI / 2,
                side_scale_multiplier=side_scale_multiplier,
                side_stroke_multiplier=0.9999,
            )
        )

        self.wait(0.2)
        self.play(cigarrin.get_blink_animation())

        estado_cb_bd = cigarrin.build_transition_state(
            ground_point_3d=cigarrin.get_ground_plane_point(depth_z=punto_c_3d[2]),
            tangent_3d=heading_cb_bd_3d,
            observer_point_3d=observador_3d,
            reference_point_3d=punto_c_3d,
            mode="cb_to_bd",
        )
        trayectoria_caminar_3d = cigarrin.build_ground_path_from_transition_state(
            estado_cb_bd,
            local_control_offsets=offsets_locales_bd,
        )

        marcador_b = Dot(
            estado_cb_bd["projection"]["projected_ground_point"],
            radius=0.055,
            color=BLUE_D,
        )
        vector_heading_cb_bd = estado_cb_bd["projection"]["heading_screen_vector"]
        norma_heading = np.linalg.norm(vector_heading_cb_bd[:2])
        escala_heading = 0.8 / max(norma_heading, 1e-8)
        guia_heading = Line(
            estado_cb_bd["projection"]["projected_ground_point"],
            estado_cb_bd["projection"]["projected_ground_point"]
            + vector_heading_cb_bd * escala_heading,
        ).set_stroke(color=BLUE_D, width=2.2, opacity=0.7)
        debug_path = cigarrin.ground_plane.build_path_mobject(
            control_points_3d=trayectoria_caminar_3d,
            path_color=YELLOW_D,
            path_width=3.0,
            path_opacity=0.85,
            control_point_radius=0.04,
            control_polygon_opacity=0.24,
        )

        self.add(marcador_b, guia_heading, debug_path)
        self.play(
            cigarrin.get_ground_path_walk_animation(
                control_points_3d=trayectoria_caminar_3d,
                steps=6,
                run_time=4.0,
                observer_point_3d=observador_3d,
                orient_to_path=True,
                max_path_rotation=max_path_rotation_bd,
            )
        )
        self.wait(2.0)


# renderizar con:
# manim -pqh authoring/base/cigarrin_aterrizaje_detallado.py ProbarAterrizajeDetallado
