from manim import Create, ORIGIN, Scene

from stickers.cono import FillingCone


class ProbarCono(Scene):
    """Escena de authoring para validar el cono programático."""

    def construct(self):
        cono = FillingCone().scale(2.5).move_to(ORIGIN)
        if hasattr(cono, "refresh_geometry"):
            cono.refresh_geometry()

        self.play(Create(cono.contorno), run_time=1.2)
        self.wait(0.2)

        self.add(cono.grupo_llenado, cono.label_h, cono.label_r)
        self.play(cono.get_filling_animation())
        self.wait(1.2)


# renderizar con:
# manim -pql authoring/base/cono_prueba1.py ProbarCono
