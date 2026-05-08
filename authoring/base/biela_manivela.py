from manim import GRAY_A, LEFT, UP, Text, Scene, linear

from stickers.biela_manivela import BielaManivelaMechanism


class BielaManivela(Scene):
    """Escena de autoría para validar el componente biela-manivela."""

    def construct(self):
        self.camera.background_color = "#101418"

        mecanismo = BielaManivelaMechanism().scale(1.5).move_to(LEFT * 2)
        mecanismo.refresh_geometry()

        titulo = Text("Sistema biela-manivela", font_size=34, color=GRAY_A).to_edge(UP)

        self.add(mecanismo, titulo)
        self.play(mecanismo.get_rotation_animation(revs=2, run_time=6), rate_func=linear)
        self.wait()


# Renderizar con:
# manim -pql authoring/base/biela_manivela.py BielaManivela
