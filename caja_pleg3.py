from manim import *
import numpy as np

class CajaDinamica(ThreeDScene):
    def construct(self):
        # ---------------------------------
        # Parámetros de la lámina original
        # ---------------------------------
        L = 8
        W = 5

        # x variable
        x_tracker = ValueTracker(0.6)

        # ---------------------------------
        # Cámara
        # ---------------------------------
        self.set_camera_orientation(phi=68 * DEGREES, theta=-45 * DEGREES)

        titulo = Tex("Caja formada al recortar cuadrados de lado $x$").to_edge(UP)
        self.add_fixed_in_frame_mobjects(titulo)
        self.play(Write(titulo))

        # ---------------------------------
        # Funciones auxiliares
        # ---------------------------------
        def x():
            return x_tracker.get_value()

        def largo_base():
            return L - 2 * x()

        def ancho_base():
            return W - 2 * x()

        # ---------------------------------
        # Base de la caja
        # ---------------------------------
        base = always_redraw(
            lambda: Polygon(
                [-largo_base()/2, -ancho_base()/2, 0],
                [ largo_base()/2, -ancho_base()/2, 0],
                [ largo_base()/2,  ancho_base()/2, 0],
                [-largo_base()/2,  ancho_base()/2, 0],
                color=BLUE,
                fill_opacity=0.45,
                stroke_width=2
            )
        )

        # ---------------------------------
        # Caras verticales
        # ---------------------------------
        frontal = always_redraw(
            lambda: Polygon(
                [-largo_base()/2, -ancho_base()/2, 0],
                [ largo_base()/2, -ancho_base()/2, 0],
                [ largo_base()/2, -ancho_base()/2, x()],
                [-largo_base()/2, -ancho_base()/2, x()],
                color=GREEN,
                fill_opacity=0.35,
                stroke_width=2
            )
        )

        trasera = always_redraw(
            lambda: Polygon(
                [-largo_base()/2, ancho_base()/2, 0],
                [ largo_base()/2, ancho_base()/2, 0],
                [ largo_base()/2, ancho_base()/2, x()],
                [-largo_base()/2, ancho_base()/2, x()],
                color=GREEN,
                fill_opacity=0.35,
                stroke_width=2
            )
        )

        izquierda = always_redraw(
            lambda: Polygon(
                [-largo_base()/2, -ancho_base()/2, 0],
                [-largo_base()/2,  ancho_base()/2, 0],
                [-largo_base()/2,  ancho_base()/2, x()],
                [-largo_base()/2, -ancho_base()/2, x()],
                color=ORANGE,
                fill_opacity=0.35,
                stroke_width=2
            )
        )

        derecha = always_redraw(
            lambda: Polygon(
                [largo_base()/2, -ancho_base()/2, 0],
                [largo_base()/2,  ancho_base()/2, 0],
                [largo_base()/2,  ancho_base()/2, x()],
                [largo_base()/2, -ancho_base()/2, x()],
                color=ORANGE,
                fill_opacity=0.35,
                stroke_width=2
            )
        )

        caja = VGroup(base, frontal, trasera, izquierda, derecha)

        # ---------------------------------
        # Etiquetas fijas en pantalla
        # ---------------------------------
        formula = always_redraw(
            lambda: MathTex(
                rf"V(x)=x(L-2x)(W-2x)"
            ).scale(0.9).to_corner(UR)
        )

        valor_x = always_redraw(
            lambda: DecimalNumber(
                x(),
                num_decimal_places=2
            ).scale(0.9)
        )

        label_x = MathTex("x=").scale(0.9)
        grupo_x = VGroup(label_x, valor_x)
        grupo_x.arrange(RIGHT, buff=0.15)
        grupo_x.to_corner(UL)

        # Truco: fijar en pantalla solo el contenedor;
        # luego actualizamos manualmente su posición con updater
        grupo_x.add_updater(lambda m: m.to_corner(UL))

        # ---------------------------------
        # Etiquetas cerca de la caja
        # ---------------------------------
        t_largo = always_redraw(
            lambda: MathTex("L-2x")
            .scale(0.8)
            .move_to([0, -ancho_base()/2 - 0.45, 0])
        )

        t_ancho = always_redraw(
            lambda: MathTex("W-2x")
            .scale(0.8)
            .rotate(90 * DEGREES, axis=OUT)
            .move_to([-largo_base()/2 - 0.45, 0, 0])
        )

        t_altura = always_redraw(
            lambda: MathTex("x")
            .scale(0.8)
            .rotate(90 * DEGREES, axis=RIGHT)
            .move_to([largo_base()/2 + 0.35, -ancho_base()/2, x()/2])
        )

        # ---------------------------------
        # Mostrar escena
        # ---------------------------------
        self.add(base)
        self.play(FadeIn(frontal), FadeIn(trasera), FadeIn(izquierda), FadeIn(derecha))
        self.wait()

        self.add_fixed_in_frame_mobjects(formula, grupo_x)
        self.play(Write(formula), Write(grupo_x))
        self.play(Write(t_largo), Write(t_ancho), Write(t_altura))
        self.wait()

        self.begin_ambient_camera_rotation(rate=0.08)

        # ---------------------------------
        # Variación de x
        # ---------------------------------
        self.play(x_tracker.animate.set_value(1.2), run_time=3, rate_func=there_and_back)
        self.wait()

        self.play(x_tracker.animate.set_value(1.8), run_time=3)
        self.wait()

        self.play(x_tracker.animate.set_value(0.4), run_time=3)
        self.wait()

        self.stop_ambient_camera_rotation()

# Renderizar con:
# manim -pql caja_pleg3.py CajaDinamica