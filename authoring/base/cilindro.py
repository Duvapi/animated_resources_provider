from pathlib import Path
import sys

from manim import DOWN, FadeIn, LEFT, Scene, Tex, UP, smooth


def _resolve_repo_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "assets").exists() and (parent / "stickers").exists():
            return parent
    raise RuntimeError("No se pudo resolver la raiz del repo.")


REPO_ROOT = _resolve_repo_root()
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from stickers.cilindro import CilindroSticker, create_cilindro_static_v1


class CilindroProgrammatic(Scene):
    """Escena de autoría para validar el recurso cilindro programático."""

    def construct(self):
        titulo = Tex("Recurso cilindro parametrizable").scale(0.8).to_edge(UP)
        cilindro = CilindroSticker(
            radius=0.8,
            height=3.1,
            center=LEFT * 1.7 + DOWN * 0.15,
            scale=0.95,
            with_dimension_overlay=True,
        )

        self.play(FadeIn(cilindro), FadeIn(titulo))
        self.play(
            cilindro.animate_to_dimensions(radius=1.3, height=1.35),
            run_time=2.6,
            rate_func=smooth,
        )
        self.play(
            cilindro.animate_to_dimensions(radius=0.95, height=2.4),
            run_time=2.1,
            rate_func=smooth,
        )
        self.wait()


class CilindroSVG(Scene):
    """Escena de autoría para validar la carga del SVG estabilizado."""

    def construct(self):
        cilindro_svg = create_cilindro_static_v1(scale=0.65)
        self.play(FadeIn(cilindro_svg))
        self.wait(2)


# renderizar con:
# manim -pql authoring/base/cilindro.py CilindroProgrammatic
