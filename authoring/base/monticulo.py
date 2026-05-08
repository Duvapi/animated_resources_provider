from manim import ORIGIN, Scene

from stickers.monticulo import FillingMound


class ProbarMonticulo(Scene):
    """Escena de authoring para validar el monticulo programatico."""

    def construct(self):
        monticulo = FillingMound().scale(2.5).move_to(ORIGIN)

        self.add(monticulo.grupo_monticulo, monticulo.label_h, monticulo.label_r)
        self.play(monticulo.get_filling_animation())
        self.wait(1.2)


# renderizar con:
# manim -pql authoring/base/monticulo.py ProbarMonticulo
