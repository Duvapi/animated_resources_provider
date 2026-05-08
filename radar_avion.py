from manim import *
import numpy as np
from stickers import StickerFactory

class RadarAvion(Scene):
    def construct(self):
        suelo_y = -2
        radar_x = -5
        radar_origen = np.array([radar_x, suelo_y, 0])
        altura = 3
        x_tracker = ValueTracker(4)

        suelo = Line(LEFT * 7 + DOWN * 2, RIGHT * 7 + DOWN * 2)
        radar_punto = Dot(radar_origen, color=RED, radius=0.05)
        radar_sticker = StickerFactory.create(
            "radar.programmatic.v1",
            scale=0.5,
            base_color=GRAY,
            plato_color=BLUE,
            ondas_color=YELLOW,
            ondas_opacity=0.8,
        )
        radar_sticker.next_to(radar_punto, UP)
        #radar_label = Text("Radar", font_size=28).next_to(radar_sticker, DOWN, buff=0.18)

        def punto_base():
            return np.array([radar_x + x_tracker.get_value(), suelo_y, 0])

        def punto_avion():
            return np.array([radar_x + x_tracker.get_value(), suelo_y + altura, 0])

        avion = StickerFactory.create("avion.static.v1", scale=0.2, color=BLUE)
        avion.move_to(punto_avion())
        avion.add_updater(lambda mob: mob.move_to(punto_avion()))

        proyeccion = always_redraw(lambda: Dot(punto_base(), color=WHITE))

        linea_vertical = always_redraw(
            lambda: DashedLine(punto_base(), punto_avion(), color=GREEN)
        )

        linea_horizontal = always_redraw(
            lambda: Line(radar_origen, punto_base(), color=BLUE)
        )

        linea_hipotenusa = always_redraw(
            lambda: Line(radar_origen, punto_avion(), color=YELLOW)
        )

        angulo_recto = always_redraw(
            lambda: RightAngle(
                Line(radar_origen, punto_base()),
                Line(punto_base(), punto_avion()),
                length=0.25,
                quadrant=(-1, 1)
            )
        )

        etiqueta_x = always_redraw(
            lambda: MathTex("x(t)", color=BLUE).scale(0.8).move_to(
                (radar_origen + punto_base()) / 2 + DOWN * 0.4
            )
        )

        etiqueta_h = always_redraw(
            lambda: MathTex("h", color=GREEN).scale(0.8).move_to(
                (punto_base() + punto_avion()) / 2 + RIGHT * 0.5
            )
        )

        etiqueta_s = always_redraw(
            lambda: MathTex("s(t)", color=YELLOW).scale(0.8).move_to(
                (radar_origen + punto_avion()) / 2 + UP * 0.4
            )
        )

        eq1 = MathTex(r"x^2+h^2=s^2").to_edge(RIGHT).shift(UP * 1.5)
        eq2 = MathTex(r"2x\frac{dx}{dt}+0=2s\frac{ds}{dt}").move_to(eq1)
        eq3 = MathTex(r"x\frac{dx}{dt}=s\frac{ds}{dt}").move_to(eq1)

        self.play(Create(suelo), FadeIn(radar_sticker), FadeIn(radar_punto))
        self.wait()

        self.play(FadeIn(avion))
        self.wait()

        self.play(
            Create(linea_vertical),
            Create(linea_horizontal),
            Create(linea_hipotenusa),
            FadeIn(proyeccion)
        )
        self.wait()

        self.play(FadeIn(angulo_recto))
        self.wait()

        self.play(Write(etiqueta_x), Write(etiqueta_h), Write(etiqueta_s))
        self.wait()

        self.play(Write(eq1))
        self.wait()

        self.play(radar_sticker.oscillation_cycle())
        self.wait()

        radar_tracking = radar_sticker.pulse_train(pulses=2, gap=0.15)
        self.play(
            AnimationGroup(
                x_tracker.animate.set_value(1.8),
                radar_tracking,
                lag_ratio=0,
            ),
            run_time=radar_tracking.get_run_time(),
            rate_func=linear,
        )
        self.wait()

        self.play(TransformMatchingTex(eq1, eq2))
        self.wait()

        self.play(TransformMatchingTex(eq2, eq3))
        self.wait()

# renderizar con:
# manim -pql radar_avion.py RadarAvion
