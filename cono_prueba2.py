from pathlib import Path
import sys

from manim import *


def _resolve_repo_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "assets").exists() and (parent / "stickers").exists():
            return parent
    raise RuntimeError("No se pudo resolver la raiz del repo.")


REPO_ROOT = _resolve_repo_root()
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from stickers.svg_hierarchy_mobject import HierarchicalSVGMobject

class ProbarCono(Scene):
    def construct(self):
        def extremo_inferior(segmento):
            p1 = segmento.get_start()
            p2 = segmento.get_end()
            return p1 if p1[1] < p2[1] else p2

        def llenado_fisico(t):
            # Curva ease-in-out cubica: acelera al inicio y desacelera al final.
            if t < 0.5:
                return 4 * t**3
            return 1 - ((-2 * t + 2) ** 3) / 2

        cono = HierarchicalSVGMobject(str(REPO_ROOT / "assets" / "source" / "cono" / "cono_prueba1.svg"))
        cono.scale(2.5)
        cono.move_to(ORIGIN)

        contorno_cono = cono.get_by_id("contorno_cono")
        elipse = cono.get_by_id("elipse")
        l_izq = cono.get_by_id("l_izq")
        l_der = cono.get_by_id("l_der")

        liquido = cono.get_by_id("liquido")
        liq_super = cono.get_by_id("liq_super")
        liq_contorno = cono.get_by_id("liq_contorno")

        # Estilos del cono.
        elipse.set_stroke(width=3, color=WHITE)
        l_izq.set_stroke(color=WHITE, width=3).set_fill(opacity=0)
        l_der.set_stroke(color=WHITE, width=3).set_fill(opacity=0)

        # Estilos del liquido.
        liq_contorno.set_fill(color=BLUE_D, opacity=0.55)
        liq_contorno.set_stroke(color=BLUE_E, width=1.5, opacity=0.8)
        liq_super.set_fill(color=BLUE_E, opacity=0.7)
        liq_super.set_stroke(color=BLUE_A, width=1.3, opacity=0.9)

        # Mostramos primero el cono sin liquido.
        liquido.set_opacity(0)
        self.play(Create(contorno_cono), run_time=1.2)
        self.wait(0.2)

        # Efecto de llenado: comprimimos el liquido hacia el vertice y lo restauramos.
        # Al escalar en X/Y desde el vertice, liq_super se ensancha mientras sube
        # y se mantiene tocando l_izq y l_der.
        p_inf_izq = extremo_inferior(l_izq)
        p_inf_der = extremo_inferior(l_der)
        vertice = 0.5 * (p_inf_izq + p_inf_der)
        liquido.scale(1.5, about_point=vertice)
        liquido.save_state()
        liquido.scale(0.01, about_point=vertice)
        liquido.set_opacity(1.0).shift(0.1 * RIGHT)

        self.play(
            Restore(liquido),
            run_time=4.0,
            rate_func=llenado_fisico
        )

        self.wait(1.2)

# renderizar con:
# manim -pql cono_prueba2.py ProbarCono
