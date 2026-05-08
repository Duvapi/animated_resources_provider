from manim import *
from stickers.biela_manivela import create_biela_manivela_programmatic

class BielaManivelaScene(Scene):
    def construct(self):
        sticker = create_biela_manivela_programmatic()
        self.add(sticker)
        self.play(sticker.get_rotation_animation(revs=2, run_time=6), rate_func=linear)

# renderizar con:
# manim -pql prueba_biela_manivela.py BielaManivelaScene