import numpy as np
from manim import DOWN, GRAY_B, LEFT, Line, ORIGIN, PI, Scene, UP

from stickers.cigarrin import CigarrinActor


class ProbarCaminataLateral(Scene):
    """
    Escena para probar y perfeccionar el segmento BD:
    - B: Punto de contacto en tierra (inicio de caminar).
    - D: Punto final tras el desplazamiento en el plano del suelo.
    
    Esta escena asume que el cigarrín ya está en vista lateral.
    """

    def construct(self):
        # Configurar el suelo y el observador.
        # Sube observer_y / horizon_y para una vista mas "desde arriba".
        # Sube observer_z para una perspectiva mas suave.
        suelo_y = -1.5
        horizonte_y = 0.8
        observador_3d = np.array([0.0, 1.5, 5.0])
        suelo = Line(LEFT * 7.5, LEFT * 7.5 + np.array([15.0, 0.0, 0.0]))
        suelo.set_stroke(color=GRAY_B, width=3, opacity=0.7)
        suelo.shift(UP * suelo_y)

        # Inicializar cigarrín en vista lateral, ya aterrizando
        cigarrin = CigarrinActor(view="side")
        cigarrin.move_to(ORIGIN + UP * suelo_y + LEFT * 2.0)
        cigarrin.configure_ground_projection(
            ground_y=suelo_y,
            horizon_y=horizonte_y,
            observer_point_3d=observador_3d,
            depth_far=-15.0,
            depth_near=-1.0,
        )
        cigarrin.set_ground_depth_z(0.0)

        grilla_suelo = cigarrin.ground_plane.build_grid_mobject(
            x_range=(-8.0, 8.0),
            depth_range=(-15.0, 1.5),
            x_step=1.0,
            depth_step=1.0,
            line_opacity=0.22,
            outline_opacity=0.45,
        )

        def reproducir_trayectoria(control_points_3d, **animation_kwargs):
            debug_path = cigarrin.ground_plane.build_path_mobject(
                control_points_3d=control_points_3d,
                path_width=2.0,
                path_opacity=0.8,
                control_point_radius=0.04,
                control_polygon_opacity=0.28,
            )
            self.add(debug_path)
            self.play(
                cigarrin.get_ground_path_walk_animation(
                    control_points_3d=control_points_3d,
                    observer_point_3d=observador_3d,
                    **animation_kwargs,
                )
            )
            self.remove(debug_path)

        self.add(grilla_suelo)
        self.add(suelo)
        self.add(cigarrin)
        self.wait(0.5)


        # ============================================================================
        # Prueba 2: Caminar en una trayectoria curva (zig-zag)
        # ============================================================================
        print("\n[2] Caminar en trayectoria curva con múltiples puntos de control...")
        punto_0_3d = cigarrin.get_ground_plane_point(depth_z=-1.0)

        punto_1_3d = punto_0_3d + np.array([8.0, 0.0, 0.0])  # Punto de inicio
        punto_2_3d = punto_0_3d + np.array([5.0, 0.0, -12.0])  # Curva hacia la derecha
        punto_3_3d = punto_0_3d + np.array([1.8, 0.0, -6.0])
        punto_4_3d = punto_0_3d + np.array([-2.0, 0.0, -0.2])
        punto_6_3d = punto_0_3d + np.array([-3.2, 0.0, 1.5])

        trayectoria_curva = [
            punto_1_3d,
            punto_2_3d,
            punto_3_3d,
            punto_4_3d,
            punto_6_3d,
        ]

        reproducir_trayectoria(
            trayectoria_curva,
            steps=20,
            run_time=15.0,
            orient_to_path=True,      # Gira suavemente en las curvas
            max_path_rotation=PI / 20,  # Rotación máxima de 30°
        )
        self.wait(0.5)

        # ============================================================================
        # Prueba 3: Parpadear y luego caminar en círculo (más avanzado)
        # ============================================================================
        print("\n[3] Parpadear y caminar en trayectoria circular...")
        self.play(cigarrin.get_blink_animation(blinks=1, run_time=0.4))
        self.wait(0.3)


# Para renderizar:
# manim -pqh authoring/base/cigarrin_lateral_walk.py ProbarCaminataLateral
