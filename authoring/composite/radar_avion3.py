from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Create,
    FadeIn,
    Line,
    Scene,
    VGroup,
    Write,
    linear,
)

from stickers.radar_avion import RadarPlaneDiagram


class RadarAvion3(Scene):
    """Escena de validación del recurso compuesto radar-avión."""

    def construct(self):
        suelo_y = -2
        suelo = Line(LEFT * 7 + suelo_y * UP, RIGHT * 7 + suelo_y * UP)
        diagrama = RadarPlaneDiagram().shift(LEFT * 5 + DOWN * 1.5)

        self.add(suelo)
        self.play(FadeIn(diagrama.radar), FadeIn(diagrama.radar_punto_fijo))
        diagrama.radar.start_loop()
        self.wait()

        self.play(FadeIn(diagrama.avion))
        self.play(Create(VGroup(diagrama.linea_h, diagrama.linea_v, diagrama.linea_s)))
        self.play(FadeIn(diagrama.angulo_recto), FadeIn(diagrama.angulo_theta))
        self.play(
            Write(
                VGroup(
                    diagrama.etiqueta_x,
                    diagrama.etiqueta_h,
                    diagrama.etiqueta_s,
                    diagrama.etiqueta_theta,
                )
            )
        )
        self.play(diagrama.get_movement_animation(1.8, run_time=6, rate_func=linear))
        self.wait()


# renderizar con:
# manim -pqm authoring/composite/radar_avion3.py RadarAvion3
