from manim import ORIGIN, Scene

from stickers.monticulo2 import AnimatedMound


class ProbarMonticulo2(Scene):
    """Escena de authoring para validar el monticulo2 programatico."""

    def construct(self):
        monticulo = AnimatedMound().scale(2.2).move_to(ORIGIN)
        # ERROR: Sin refresh_geometry, los updaters usarán posiciones 
        # y escalas iniciales, rompiendo la animación.
        if hasattr(monticulo, "refresh_geometry"):
            monticulo.refresh_geometry()

        self.add(monticulo.static_group, monticulo.label_h, monticulo.label_r, monticulo.label_s)
        self.add(monticulo.animated_group)
        self.play(monticulo.get_growth_animation())
        self.wait(1.2)


# renderizar con:
# manim -pql authoring/base/monticulo2.py ProbarMonticulo2
