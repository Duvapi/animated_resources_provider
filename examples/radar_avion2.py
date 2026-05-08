from pathlib import Path
import sys

from manim import *
import numpy as np


def _resolve_repo_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "assets").exists() and (parent / "stickers").exists():
            return parent
    raise RuntimeError("No se pudo resolver la raiz del repo.")


REPO_ROOT = _resolve_repo_root()
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from stickers import StickerFactory

class RadarAvion2(Scene):
    def construct(self):
        suelo_y = -2
        radar_x = -5
        altura = 4
        x_tracker = ValueTracker(5)

        suelo = Line(LEFT * 7 + DOWN * 2, RIGHT * 7 + DOWN * 2)
        radar_sticker = StickerFactory.create(
            "radar.frames.v1",
            scale=0.5,
            autoplay=False,
        )
        radar_sticker.next_to(np.array([radar_x, suelo_y, 0]), UP, buff=0.1).shift(DOWN * 0.1)
        #radar_label = Text("Radar", font_size=28).next_to(radar_sticker, DOWN, buff=0.18)

        # Vertice del triangulo en el plato de la antena (aproximado por bbox del sticker).
        def punto_radar():
            return radar_sticker.get_center() + UP * (0.1 * radar_sticker.height)

        radar_punto = always_redraw(lambda: Dot(punto_radar(), color=RED, radius=0.05))

        # Cateto horizontal del triangulo a la altura del plato.
        def punto_base_triangulo():
            return np.array([radar_x + x_tracker.get_value(), punto_radar()[1], 0])

        def punto_avion():
            return np.array([radar_x + x_tracker.get_value(), suelo_y + altura, 0])

        avion = StickerFactory.create("plane.static.v1", scale=0.2, color=BLUE)
        avion.move_to(punto_avion())
        avion.add_updater(lambda mob: mob.move_to(punto_avion()))

        # Proyeccion en el suelo para referencia visual del movimiento.
        proyeccion = always_redraw(
            lambda: Dot(np.array([radar_x + x_tracker.get_value(), suelo_y, 0]), color=WHITE)
        )

        linea_vertical = always_redraw(
            lambda: DashedLine(punto_base_triangulo(), punto_avion(), color=GREEN)
        )

        linea_horizontal = always_redraw(
            lambda: Line(punto_radar(), punto_base_triangulo(), color=BLUE)
        )

        linea_hipotenusa = always_redraw(
            lambda: Line(punto_radar(), punto_avion(), color=YELLOW)
        )

        angulo_theta = always_redraw(
            lambda: Angle(
                Line(punto_radar(), punto_base_triangulo()),
                Line(punto_radar(), punto_avion()),
                radius=0.6,
                color=WHITE,
            )
        )

        angulo_recto = always_redraw(
            lambda: RightAngle(
                Line(punto_radar(), punto_base_triangulo()),
                Line(punto_base_triangulo(), punto_avion()),
                length=0.25,
                quadrant=(-1, 1)
            )
        )

        etiqueta_x = always_redraw(
            lambda: MathTex("x(t)", color=BLUE).scale(0.8).move_to(
                (punto_radar() + punto_base_triangulo()) / 2 + DOWN * 0.35
            )
        )

        etiqueta_h = always_redraw(
            lambda: MathTex("h", color=GREEN).scale(0.8).move_to(
                (punto_base_triangulo() + punto_avion()) / 2 + RIGHT * 0.45
            )
        )

        etiqueta_s = always_redraw(
            lambda: MathTex("s(t)", color=YELLOW).scale(0.8).move_to(
                (punto_radar() + punto_avion()) / 2 + UP * 0.35
            )
        )

        def posicion_theta():
            origen = punto_radar()
            destino = punto_avion()
            angulo = np.arctan2(destino[1] - origen[1], destino[0] - origen[0]) / 2
            return origen + np.array([np.cos(angulo), np.sin(angulo), 0]) * 0.95

        etiqueta_theta = always_redraw(
            lambda: MathTex(r"\theta", color=WHITE).scale(0.8).move_to(posicion_theta())
        )

        eq1 = MathTex(r"x^2+h^2=s^2").to_edge(RIGHT).shift(UP * 1.5+LEFT * 2.0)
        eq2 = MathTex(r"2x\frac{dx}{dt}+0=2s\frac{ds}{dt}").move_to(eq1)
        eq3 = MathTex(r"x\frac{dx}{dt}=s\frac{ds}{dt}").move_to(eq1)

        self.play(Create(suelo), FadeIn(radar_sticker), FadeIn(radar_punto))
        radar_sticker.start_loop()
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

        self.play(FadeIn(angulo_theta), Write(etiqueta_theta))
        self.wait()

        self.play(Write(etiqueta_x), Write(etiqueta_h), Write(etiqueta_s))
        self.wait()

        x_inicio = x_tracker.get_value()
        x_final = 1.8
        dx = (x_inicio - x_final) / 3

        # Tramo 1 del vuelo: aparece la ecuacion inicial.
        self.play(
            x_tracker.animate.set_value(x_inicio - dx),
            Write(eq1),
            run_time=6.0 / 3,
            rate_func=linear,
        )

        # Tramo 2 del vuelo: primera transformacion.
        self.play(
            x_tracker.animate.set_value(x_inicio - 2 * dx),
            TransformMatchingTex(
                eq1,
                eq2,
                replace_mobject_with_target_in_scene=True,
            ),
            run_time=6.0 / 3,
            rate_func=linear,
        )

        # Tramo 3 del vuelo: simplificacion final.
        self.play(
            x_tracker.animate.set_value(x_final),
            TransformMatchingTex(
                eq2,
                eq3,
                replace_mobject_with_target_in_scene=True,
            ),
            run_time=6.0 / 3,
            rate_func=linear,
        )
        self.wait()

# renderizar con:
# manim -pqm examples/radar_avion2.py RadarAvion2
