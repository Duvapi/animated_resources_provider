from pathlib import Path
import sys
import re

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

class EscenaNeon(Scene):
    def construct(self):
        # 1. Cargar el SVG preservando jerarquia e IDs
        objeto_base = HierarchicalSVGMobject(str(REPO_ROOT / "assets" / "source" / "plane" / "plane.svg"))

        # 2. Paleta neon mas saturada (evita el look gris/difuso)
        paleta_neon = [
            ManimColor("#00E5FF"),  # cyan
            ManimColor("#00FF8A"),  # verde neon
            ManimColor("#D4FF00"),  # lima
            ManimColor("#FFB300"),  # ambar
            ManimColor("#FF4D6D"),  # coral
            ManimColor("#B388FF"),  # violeta
        ]

        # 3. Seleccionar capas por IDs p0..pN del SVG (fallback: submobjects)
        ids_capas = sorted(
            (element_id for element_id in objeto_base.list_ids() if re.fullmatch(r"p\d+", element_id)),
            key=lambda element_id: int(element_id[1:])
        )
        capas = [objeto_base.get_by_id(element_id) for element_id in ids_capas]
        if not capas:
            capas = list(objeto_base)
        # Mantener pocas capas evita perder la silueta por exceso de halo.
        capas = capas[:min(4, len(capas))]

        # 4. Funcion para aplicar estilo neon a N capas
        def aplicar_estilo_neon(capas_svg):
            n = len(capas_svg)
            if n == 0:
                return []
            colores_capas = color_gradient(paleta_neon, n)
            opacidades_base = []

            for i, capa in enumerate(capas_svg):
                t = 0 if n == 1 else i / (n - 1)
                color_capa = colores_capas[i]

                # Grosor contenido para conservar forma.
                grosor = 1.4 + 4.4 * t
                opacidad = 1.0 - 0.45 * t
                # Sin relleno: evita difusion del cuerpo del avion.
                capa.set_fill(color=color_capa, opacity=0.0)
                capa.set_stroke(color=color_capa, width=grosor, opacity=opacidad)
                opacidades_base.append(opacidad)

                # Capa interna como nucleo brillante
                if i == 0:
                    capa.set_fill(opacity=0.0)
                    capa.set_stroke(color=WHITE, width=1.35, opacity=1.0)
                    opacidades_base[-1] = 1.0

            return opacidades_base

        # Aplicamos el estilo al grupo de capas
        opacidades_base = aplicar_estilo_neon(capas)

        # 5. Animación de "Encendido" (Parpadeo tipo neon)
        # Animamos las capas con un pequeño retraso para simular energía
        self.play(FadeIn(VGroup(*capas), run_time=0.95, rate_func=smooth))

        # 6. Efecto de brillo pulsante
        # Pulso sutil en capas internas para no deformar la silueta.
        if len(capas) == 1:
            indices_pulso = [0]
        else:
            indices_pulso = [0, 1]

        for _ in range(3):
            self.play(
                *[
                    capas[i].animate.set_stroke(opacity=min(1.0, opacidades_base[i] + 0.08))
                    for i in indices_pulso
                ],
                run_time=0.18,
                rate_func=rate_functions.ease_out_sine
            )
            self.play(
                *[
                    capas[i].animate.set_stroke(opacity=opacidades_base[i])
                    for i in indices_pulso
                ],
                run_time=0.30,
                rate_func=rate_functions.ease_in_out_sine
            )

        self.wait()

# ejecutar con:
# manim -pql plane.py EscenaNeon
