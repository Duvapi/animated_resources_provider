from __future__ import annotations

import math

from manim import *

from stickers.cilindro import CilindroSticker, create_cilindro_static_v1


class CilindroVolumenConstante(Scene):
    """
    Demo consumidora: el recurso visual cilindro vive en stickers/cilindro
    y la semántica matemática h(r) se define aquí.

    Relación:
        V = pi r^2 h
        h(r) = V / (pi r^2)

    Uso sugerido:
        manim -pql cilindro_h_de_r_manim.py CilindroVolumenConstante
    """

    def construct(self):
        K = 2.0
        r_tracker = ValueTracker(0.75)

        def h_of_r(r: float) -> float:
            return K / (r**2)

        title = Tex("Volumen constante en un cilindro").scale(0.8).to_edge(UP)
        formula = MathTex(
            r"V=\pi r^2h",
            r"\qquad",
            r"h(r)=\frac{V}{\pi r^2}",
        ).scale(0.75).next_to(title, DOWN, buff=0.25)

        valores = always_redraw(
            lambda: VGroup(
                MathTex(
                    "r=",
                    f"{r_tracker.get_value():.2f}",
                    r"\qquad",
                    "h=",
                    f"{h_of_r(r_tracker.get_value()):.2f}",
                ).scale(0.65),
                MathTex(
                    r"\pi r^2 h =",
                    f"{math.pi * r_tracker.get_value()**2 * h_of_r(r_tracker.get_value()):.2f}",
                ).scale(0.65),
            )
            .arrange(DOWN, aligned_edge=LEFT, buff=0.18)
            .to_corner(UR)
            .shift(DOWN * 1.05 + LEFT * 0.25)
        )

        cilindro = CilindroSticker(
            radius=r_tracker.get_value(),
            height=h_of_r(r_tracker.get_value()),
            center=LEFT * 1.7 + DOWN * 0.25,
            scale=0.95,
            with_dimension_overlay=True,
        )
        cilindro.add_updater(
            lambda mob: mob.set_dimensions(
                radius=r_tracker.get_value(),
                height=h_of_r(r_tracker.get_value()),
            )
        )

        axes = Axes(
            x_range=[0.6, 1.6, 0.2],
            y_range=[0, 5, 1],
            x_length=4.1,
            y_length=2.7,
            tips=False,
            axis_config={"include_numbers": False, "stroke_width": 2},
        ).to_corner(DR).shift(LEFT * 0.25 + UP * 0.15)

        curve = axes.plot(lambda x: h_of_r(x), x_range=[0.65, 1.55], stroke_width=4)
        dot_curve = always_redraw(
            lambda: Dot(
                axes.c2p(r_tracker.get_value(), h_of_r(r_tracker.get_value())),
                radius=0.06,
                color=YELLOW,
            )
        )

        axes_labels = VGroup(
            MathTex("r").scale(0.55).next_to(axes.x_axis, RIGHT, buff=0.1),
            MathTex("h(r)").scale(0.55).next_to(axes.y_axis, UP, buff=0.1),
            MathTex(r"h(r)=\frac{2}{r^2}").scale(0.62).next_to(axes, UP, buff=0.15),
        )

        nota = Tex("Al aumentar $r$, la altura baja para conservar el volumen.").scale(
            0.55
        )
        nota.next_to(axes, DOWN, buff=0.2)

        self.play(Write(title), Write(formula))
        self.play(FadeIn(cilindro), FadeIn(valores))
        self.play(
            Create(axes),
            Create(curve),
            FadeIn(dot_curve),
            FadeIn(axes_labels),
            FadeIn(nota),
        )

        self.play(r_tracker.animate.set_value(1.45), run_time=4, rate_func=smooth)
        self.play(r_tracker.animate.set_value(1.0), run_time=2.5, rate_func=smooth)

        optimo = MathTex(r"\text{caso óptimo: } h=2r").scale(0.8)
        optimo.next_to(formula, DOWN, buff=0.35)
        self.play(Write(optimo))

        self.wait(1.5)


class MostrarSVGOriginal(Scene):
    """
    Escena opcional: muestra el SVG estabilizado del recurso cilindro.

    Uso:
        manim -pql cilindro_h_de_r_manim.py MostrarSVGOriginal
    """

    def construct(self):
        cilindro_svg = create_cilindro_static_v1(scale=0.65)
        self.play(FadeIn(cilindro_svg))
        self.wait(2)
