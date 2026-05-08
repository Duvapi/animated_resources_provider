from manim import ORIGIN, Scene

from stickers.cigarrin import CigarrinActor


class ProbarCigarrinLateral(Scene):
    """Escena de authoring para validar la vista lateral de Cigarrin."""

    def construct(self):
        cigarrin = CigarrinActor(view="side").scale(1.1).move_to(ORIGIN)

        self.add(cigarrin)
        self.wait(0.2)
        self.play(cigarrin.get_blink_animation(blinks=1, run_time=0.5))
        self.wait(0.15)
        self.play(cigarrin.get_wing_flap_animation(cycles=4, run_time=1.0, amplitude=0.2))
        self.wait(0.1)
        self.play(
            cigarrin.get_walk_animation(
                steps=4,
                run_time=3.0,
                distance=3.2,
            )
        )
        self.wait(0.4)


# renderizar con:
# manim -pqh authoring/base/cigarrin_lateral.py ProbarCigarrinLateral
