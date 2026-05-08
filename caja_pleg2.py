from manim import *
import numpy as np

class CajaDoblado(ThreeDScene):
    def construct(self):
        # ----------------------------
        # Parámetros
        # ----------------------------
        L = 8
        W = 5
        x = 1

        # ----------------------------
        # Vista inicial 2D
        # ----------------------------
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES)

        titulo = Tex("Caja sin tapa a partir de una lámina rectangular").to_edge(UP)

        lamina = Rectangle(width=L, height=W, color=WHITE)

        self.play(Write(titulo))
        self.play(Create(lamina))
        self.wait()

        # ----------------------------
        # Cuadrados recortados
        # ----------------------------
        c1 = Square(side_length=x, color=RED).move_to(lamina.get_corner(UL) + [x/2, -x/2, 0])
        c2 = Square(side_length=x, color=RED).move_to(lamina.get_corner(UR) + [-x/2, -x/2, 0])
        c3 = Square(side_length=x, color=RED).move_to(lamina.get_corner(DL) + [x/2, x/2, 0])
        c4 = Square(side_length=x, color=RED).move_to(lamina.get_corner(DR) + [-x/2, x/2, 0])
        cortes = VGroup(c1, c2, c3, c4)

        self.play(LaggedStart(*[Create(c) for c in cortes], lag_ratio=0.15))
        self.wait()

        # ----------------------------
        # Líneas de doblez
        # ----------------------------
        v1 = DashedLine(
            [-L/2 + x, -W/2, 0],
            [-L/2 + x,  W/2, 0],
            color=YELLOW
        )
        v2 = DashedLine(
            [L/2 - x, -W/2, 0],
            [L/2 - x,  W/2, 0],
            color=YELLOW
        )
        h1 = DashedLine(
            [-L/2, W/2 - x, 0],
            [ L/2, W/2 - x, 0],
            color=YELLOW
        )
        h2 = DashedLine(
            [-L/2, -W/2 + x, 0],
            [ L/2, -W/2 + x, 0],
            color=YELLOW
        )
        dobleces = VGroup(v1, v2, h1, h2)

        self.play(LaggedStart(*[Create(d) for d in dobleces], lag_ratio=0.1))
        self.wait()

        # ----------------------------
        # Etiquetas
        # ----------------------------
        base2d = Rectangle(width=L - 2*x, height=W - 2*x, color=BLUE).move_to(ORIGIN)

        brace_largo = Brace(base2d, DOWN)
        label_largo = MathTex("L-2x").next_to(brace_largo, DOWN)

        brace_ancho = Brace(base2d, LEFT)
        label_ancho = MathTex("W-2x").next_to(brace_ancho, LEFT)

        brace_x = Brace(c1, UP)
        label_x = MathTex("x").next_to(brace_x, UP)

        self.play(Create(base2d))
        self.play(
            GrowFromCenter(brace_largo), Write(label_largo),
            GrowFromCenter(brace_ancho), Write(label_ancho),
            GrowFromCenter(brace_x), Write(label_x),
        )
        self.wait(2)

        # ----------------------------
        # Limpieza antes de 3D
        # ----------------------------
        elementos_2d = VGroup(
            lamina, cortes, dobleces, base2d,
            brace_largo, label_largo,
            brace_ancho, label_ancho,
            brace_x, label_x,
            titulo
        )

        self.play(FadeOut(elementos_2d))
        self.wait(0.5)

        # ----------------------------
        # Cámara 3D
        # ----------------------------
        self.move_camera(phi=70 * DEGREES, theta=-45 * DEGREES, run_time=2)

        largo = L - 2*x
        ancho = W - 2*x
        altura = x

        # ----------------------------
        # Base
        # ----------------------------
        base = Polygon(
            [-largo/2, -ancho/2, 0],
            [ largo/2, -ancho/2, 0],
            [ largo/2,  ancho/2, 0],
            [-largo/2,  ancho/2, 0],
            color=BLUE,
            fill_opacity=0.4,
            stroke_width=2
        )

        # ----------------------------
        # Caras inicialmente acostadas
        # ----------------------------
        frontal = Polygon(
            [-largo/2, -ancho/2 - altura, 0],
            [ largo/2, -ancho/2 - altura, 0],
            [ largo/2, -ancho/2, 0],
            [-largo/2, -ancho/2, 0],
            color=GREEN,
            fill_opacity=0.35,
            stroke_width=2
        )

        trasera = Polygon(
            [-largo/2, ancho/2, 0],
            [ largo/2, ancho/2, 0],
            [ largo/2, ancho/2 + altura, 0],
            [-largo/2, ancho/2 + altura, 0],
            color=GREEN,
            fill_opacity=0.35,
            stroke_width=2
        )

        izquierda = Polygon(
            [-largo/2 - altura, -ancho/2, 0],
            [-largo/2, -ancho/2, 0],
            [-largo/2,  ancho/2, 0],
            [-largo/2 - altura, ancho/2, 0],
            color=ORANGE,
            fill_opacity=0.35,
            stroke_width=2
        )

        derecha = Polygon(
            [largo/2, -ancho/2, 0],
            [largo/2 + altura, -ancho/2, 0],
            [largo/2 + altura,  ancho/2, 0],
            [largo/2,  ancho/2, 0],
            color=ORANGE,
            fill_opacity=0.35,
            stroke_width=2
        )

        # Líneas de doblez visibles en 3D
        eje_frontal = Line(
            [-largo/2, -ancho/2, 0],
            [ largo/2, -ancho/2, 0],
            color=YELLOW
        )
        eje_trasera = Line(
            [-largo/2, ancho/2, 0],
            [ largo/2, ancho/2, 0],
            color=YELLOW
        )
        eje_izquierda = Line(
            [-largo/2, -ancho/2, 0],
            [-largo/2,  ancho/2, 0],
            color=YELLOW
        )
        eje_derecha = Line(
            [largo/2, -ancho/2, 0],
            [largo/2,  ancho/2, 0],
            color=YELLOW
        )

        self.play(FadeIn(base))
        self.wait()

        self.play(
            FadeIn(frontal),
            FadeIn(trasera),
            FadeIn(izquierda),
            FadeIn(derecha),
            FadeIn(eje_frontal),
            FadeIn(eje_trasera),
            FadeIn(eje_izquierda),
            FadeIn(eje_derecha),
        )
        self.wait()

        # ----------------------------
        # Grupos para rotación
        # ----------------------------
        grupo_frontal = VGroup(frontal)
        grupo_trasera = VGroup(trasera)
        grupo_izquierda = VGroup(izquierda)
        grupo_derecha = VGroup(derecha)

        # ----------------------------
        # Doblado
        # ----------------------------
        self.begin_ambient_camera_rotation(rate=0.08)

        self.play(
            Rotate(
                grupo_frontal,
                angle=PI/2,
                axis=RIGHT,
                about_point=np.array([0, -ancho/2, 0])
            ),
            Rotate(
                grupo_trasera,
                angle=-PI/2,
                axis=RIGHT,
                about_point=np.array([0, ancho/2, 0])
            ),
            Rotate(
                grupo_izquierda,
                angle=-PI/2,
                axis=UP,
                about_point=np.array([-largo/2, 0, 0])
            ),
            Rotate(
                grupo_derecha,
                angle=PI/2,
                axis=UP,
                about_point=np.array([largo/2, 0, 0])
            ),
            run_time=3
        )
        self.wait(2)

        # ----------------------------
        # Etiquetas finales
        # ----------------------------
        t_altura = MathTex("x").scale(0.8)
        t_altura.rotate(90 * DEGREES, axis=RIGHT)
        t_altura.move_to([largo/2 + 0.35, -ancho/2, altura/2])

        t_largo = MathTex("L-2x").scale(0.8)
        t_largo.move_to([0, -ancho/2 - 0.45, 0])

        t_ancho = MathTex("W-2x").scale(0.8)
        t_ancho.rotate(90 * DEGREES, axis=OUT)
        t_ancho.move_to([-largo/2 - 0.45, 0, 0])

        self.play(Write(t_altura), Write(t_largo), Write(t_ancho))
        self.wait(3)

        self.stop_ambient_camera_rotation()

# Renderizar con:
# manim -pql caja_pleg2.py CajaDoblado