from manim import ORIGIN, Scene

from stickers.cigarrin import CigarrinSticker


class ProbarCigarrin(Scene):
    """Escena de authoring para validar habilidades base de Cigarrin."""

    def construct(self):
        cigarrin = CigarrinSticker().scale(1.45).move_to(ORIGIN)

        self.add(cigarrin)
        self.wait(0.2)
        self.play(cigarrin.get_blink_animation(blinks=2, run_time=0.55))
        self.wait(0.2)
        self.play(cigarrin.get_wing_flap_animation(cycles=4, run_time=1.0))
        self.play(
            cigarrin.get_figure_eight_flight_animation(
                loops=1,
                run_time=3.0,
                width=1.5,
                height=0.9,
                tilt=-0.35,
                wing_cycles=14,
                amplitude=0.42,
            )
        )
        self.play(
            cigarrin.get_fly_motion_animation(
                run_time=1.8,
                wing_cycles=10,
                amplitude=0.5,
            )
        )
        self.wait(0.4)


# renderizar con:
# manim -pqh authoring/base/cigarrin.py ProbarCigarrin
