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

class AnimarRadar3(Scene):
    def construct(self):
        radar = HierarchicalSVGMobject(str(REPO_ROOT / "assets" / "stickers" / "static" / "radar_1.svg"))
        radar.scale(3)
        radar.move_to(ORIGIN)

        # ------------------------------------------------
        # Inspección inicial
        # ------------------------------------------------
        # Si quieres ver cuántas partes principales hay:
        print("Cantidad de partes principales:", len(radar))
        for i, parte in enumerate(radar):
            print(f"indice {i}: {type(parte)}")

        # ------------------------------------------------
        # Seleccion por id del SVG (estable, sin indices)
        # ------------------------------------------------
        base = radar.get_by_id("base")
        plato = radar.get_by_id("plato")
        grupo_ondas = radar.get_by_id("ondas")
        onda1 = radar.get_by_id("onda1")
        onda2 = radar.get_by_id("onda2")
        onda3 = radar.get_by_id("onda3")

        # ------------------------------------------------
        # Colores para inspección visual
        # ------------------------------------------------
        base.set_color(GRAY).set_fill(opacity=1).set_stroke(opacity=1)
        plato.set_color(BLUE).set_fill(opacity=1).set_stroke(opacity=1)
        onda1.set_color(WHITE).set_fill(opacity=1).set_stroke(opacity=1)
        onda2.set_color(WHITE).set_fill(opacity=1).set_stroke(opacity=1)
        onda3.set_color(WHITE).set_fill(opacity=1).set_stroke(opacity=1)

        # ------------------------------------------------
        # Estado inicial
        # ------------------------------------------------
        grupo_ondas.set_opacity(0)

        self.play(FadeIn(base), FadeIn(plato))
        self.wait()

        # ------------------------------------------------
        # Pulsos de ondas
        # ------------------------------------------------
        def pulso(duracion):
            t_in = duracion * 0.35
            t_expand = duracion * 0.45
            t_out = duracion * 0.20
            self.play(
                AnimationGroup(
                    FadeIn(onda1, scale=0.8),
                    FadeIn(onda2, scale=0.8),
                    FadeIn(onda3, scale=0.8),
                    lag_ratio=0.2
                ),
                run_time=t_in
            )
            self.play(
                AnimationGroup(
                    onda1.animate.scale(1.08).set_opacity(1),
                    onda2.animate.scale(1.08).set_opacity(1),
                    onda3.animate.scale(1.08).set_opacity(1),
                    lag_ratio=0.1
                ),
                run_time=t_expand
            )
            self.play(FadeOut(grupo_ondas), run_time=t_out)

        def tren_pulsos(duracion_total, cantidad):
            if cantidad <= 0:
                return
            duracion_por_pulso = duracion_total / cantidad
            for _ in range(cantidad):
                pulso(duracion_por_pulso)

        # ------------------------------------------------
        # Oscilación del plato
        # ------------------------------------------------
        pivote = plato.get_center()
        antena = VGroup(plato, grupo_ondas)
        pulsos_por_rotacion = 2
        duracion_rot_corta = 0.35
        duracion_rot_larga = 0.55

        self.play(Rotate(antena, angle=PI/6, about_point=pivote), run_time=duracion_rot_larga)
        tren_pulsos(duracion_rot_corta, pulsos_por_rotacion)
        self.play(Rotate(antena, angle=-PI/6, about_point=pivote), run_time=duracion_rot_larga)
        tren_pulsos(duracion_rot_larga, pulsos_por_rotacion)
        self.play(Rotate(antena, angle=-PI/6, about_point=pivote), run_time=duracion_rot_larga)
        tren_pulsos(duracion_rot_corta, pulsos_por_rotacion)

        self.wait()

# para renderizar:
# manim -pql authoring/base/radar.py AnimarRadar3
