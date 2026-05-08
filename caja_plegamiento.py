from manim import *
import numpy as np

class CajaOptimizacion(ThreeDScene):
    def construct(self):
        # ----------------------------
        # Parámetros
        # ----------------------------
        L = 8      # largo de la lámina
        W = 5      # ancho de la lámina
        x = 1      # lado del cuadrado que se recorta

        # Escena 2D inicial
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES)

        # ----------------------------
        # Lámina original
        # ----------------------------
        lamina = Rectangle(width=L, height=W, color=WHITE)
        titulo = Tex("Construcción de una caja sin tapa").to_edge(UP)

        self.play(Write(titulo))
        self.play(Create(lamina))
        self.wait()

        # ----------------------------
        # Cuadrados a recortar
        # ----------------------------
        c1 = Square(side_length=x, color=RED).move_to(lamina.get_corner(UL) + np.array([x/2, -x/2, 0]))
        c2 = Square(side_length=x, color=RED).move_to(lamina.get_corner(UR) + np.array([-x/2, -x/2, 0]))
        c3 = Square(side_length=x, color=RED).move_to(lamina.get_corner(DL) + np.array([x/2, x/2, 0]))
        c4 = Square(side_length=x, color=RED).move_to(lamina.get_corner(DR) + np.array([-x/2, x/2, 0]))

        cortes = VGroup(c1, c2, c3, c4)

        self.play(LaggedStart(*[Create(c) for c in cortes], lag_ratio=0.15))
        self.wait()

        # ----------------------------
        # Líneas de doblez
        # ----------------------------
        v1 = DashedLine(
            start=np.array([-L/2 + x, -W/2, 0]),
            end=np.array([-L/2 + x,  W/2, 0]),
            color=YELLOW
        )
        v2 = DashedLine(
            start=np.array([L/2 - x, -W/2, 0]),
            end=np.array([L/2 - x,  W/2, 0]),
            color=YELLOW
        )
        h1 = DashedLine(
            start=np.array([-L/2, W/2 - x, 0]),
            end=np.array([ L/2, W/2 - x, 0]),
            color=YELLOW
        )
        h2 = DashedLine(
            start=np.array([-L/2, -W/2 + x, 0]),
            end=np.array([ L/2, -W/2 + x, 0]),
            color=YELLOW
        )

        dobleces = VGroup(v1, v2, h1, h2)

        self.play(LaggedStart(*[Create(d) for d in dobleces], lag_ratio=0.1))
        self.wait()

        # ----------------------------
        # Región central (base)
        # ----------------------------
        base2d = Rectangle(width=L - 2*x, height=W - 2*x, color=BLUE)
        base2d.move_to(ORIGIN)

        self.play(Create(base2d))
        self.wait()

        # ----------------------------
        # Etiquetas de dimensiones
        # ----------------------------
        brace_base_h = Brace(base2d, DOWN)
        label_base_h = MathTex("L-2x").next_to(brace_base_h, DOWN)

        brace_base_v = Brace(base2d, LEFT)
        label_base_v = MathTex("W-2x").next_to(brace_base_v, LEFT)

        brace_x = Brace(c1, UP)
        label_x = MathTex("x").next_to(brace_x, UP)

        self.play(
            GrowFromCenter(brace_base_h), Write(label_base_h),
            GrowFromCenter(brace_base_v), Write(label_base_v),
            GrowFromCenter(brace_x), Write(label_x),
        )
        self.wait(2)

        # ----------------------------
        # Desvanecer adornos 2D
        # ----------------------------
        elementos_2d = VGroup(
            lamina, cortes, dobleces,
            brace_base_h, label_base_h,
            brace_base_v, label_base_v,
            brace_x, label_x,
            base2d
        )

        self.play(FadeOut(titulo))
        self.wait(0.5)

        # ----------------------------
        # Transición a 3D
        # ----------------------------
        self.play(FadeOut(elementos_2d))
        self.move_camera(phi=65 * DEGREES, theta=-45 * DEGREES, run_time=2)
        self.begin_ambient_camera_rotation(rate=0.12)

        # ----------------------------
        # Caja 3D
        # ----------------------------
        largo_base = L - 2*x
        ancho_base = W - 2*x
        altura = x

        # Base
        base = Polygon(
            [-largo_base/2, -ancho_base/2, 0],
            [ largo_base/2, -ancho_base/2, 0],
            [ largo_base/2,  ancho_base/2, 0],
            [-largo_base/2,  ancho_base/2, 0],
            color=BLUE,
            fill_opacity=0.4
        )

        # Pared frontal
        pared_frontal = Polygon(
            [-largo_base/2, -ancho_base/2, 0],
            [ largo_base/2, -ancho_base/2, 0],
            [ largo_base/2, -ancho_base/2, altura],
            [-largo_base/2, -ancho_base/2, altura],
            color=GREEN,
            fill_opacity=0.35
        )

        # Pared trasera
        pared_trasera = Polygon(
            [-largo_base/2, ancho_base/2, 0],
            [ largo_base/2, ancho_base/2, 0],
            [ largo_base/2, ancho_base/2, altura],
            [-largo_base/2, ancho_base/2, altura],
            color=GREEN,
            fill_opacity=0.35
        )

        # Pared izquierda
        pared_izquierda = Polygon(
            [-largo_base/2, -ancho_base/2, 0],
            [-largo_base/2,  ancho_base/2, 0],
            [-largo_base/2,  ancho_base/2, altura],
            [-largo_base/2, -ancho_base/2, altura],
            color=ORANGE,
            fill_opacity=0.35
        )

        # Pared derecha
        pared_derecha = Polygon(
            [largo_base/2, -ancho_base/2, 0],
            [largo_base/2,  ancho_base/2, 0],
            [largo_base/2,  ancho_base/2, altura],
            [largo_base/2, -ancho_base/2, altura],
            color=ORANGE,
            fill_opacity=0.35
        )

        caja = VGroup(base, pared_frontal, pared_trasera, pared_izquierda, pared_derecha)

        self.play(FadeIn(base))
        self.wait()

        self.play(
            LaggedStart(
                FadeIn(pared_frontal),
                FadeIn(pared_trasera),
                FadeIn(pared_izquierda),
                FadeIn(pared_derecha),
                lag_ratio=0.15
            )
        )
        self.wait()

        # ----------------------------
        # Etiquetas 3D
        # ----------------------------
        texto_altura = MathTex("x").scale(0.8)
        texto_altura.rotate(90 * DEGREES, axis=RIGHT)
        texto_altura.move_to([largo_base/2 + 0.4, -ancho_base/2, altura/2])

        texto_largo = MathTex("L-2x").scale(0.8)
        texto_largo.move_to([0, -ancho_base/2 - 0.5, 0])

        texto_ancho = MathTex("W-2x").scale(0.8)
        texto_ancho.rotate(90 * DEGREES, axis=OUT)
        texto_ancho.move_to([-largo_base/2 - 0.5, 0, 0])

        self.play(Write(texto_altura), Write(texto_largo), Write(texto_ancho))
        self.wait(3)

        self.stop_ambient_camera_rotation()

# renderizar con:
# manim -pql caja_plegamiento.py CajaOptimizacion