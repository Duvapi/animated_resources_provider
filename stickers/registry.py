from stickers.avion import create_avion_static_v1
from stickers.biela_manivela import create_biela_manivela_programmatic
from stickers.cilindro import (
    create_cilindro_programmatic_v1,
    create_cilindro_static_v1,
)
from stickers.cono import (
    create_cono_frames_v1,
    create_cono_programmatic,
)
from stickers.cigarrin import create_cigarrin_programmatic
from stickers.monticulo import create_monticulo_programmatic
from stickers.monticulo2 import create_monticulo2_programmatic
from stickers.plane import create_plane_static_v1
from stickers.radar import (
    create_radar_frames_v1,
    create_radar_programmatic_v1,
    create_radar_static_v1,
)
from stickers.radar_avion import create_radar_avion_programmatic


class StickerFactory:
    _CANONICAL_REGISTRY = {
        "avion.static.v1": create_avion_static_v1,
        "biela_manivela.programmatic.v1": create_biela_manivela_programmatic,
        "cigarrin.programmatic.v1": create_cigarrin_programmatic,
        "cilindro.programmatic.v1": create_cilindro_programmatic_v1,
        "cilindro.static.v1": create_cilindro_static_v1,
        "cono.frames.v1": create_cono_frames_v1,
        "cono.programmatic.v1": create_cono_programmatic,
        "monticulo.programmatic.v1": create_monticulo_programmatic,
        "monticulo2.programmatic.v1": create_monticulo2_programmatic,
        "plane.static.v1": create_plane_static_v1,
        "radar.static.v1": create_radar_static_v1,
        "radar.programmatic.v1": create_radar_programmatic_v1,
        "radar.frames.v1": create_radar_frames_v1,
        "radar_avion.programmatic.v1": create_radar_avion_programmatic,
    }

    @classmethod
    def validate_registry(cls):
        canonical_ids = set(cls._CANONICAL_REGISTRY)

        non_callable = sorted(
            canonical_id
            for canonical_id, factory in cls._CANONICAL_REGISTRY.items()
            if not callable(factory)
        )
        if non_callable:
            raise ValueError(
                f"Registry invalido: factories no invocables en ids {non_callable}"
            )

        return True

    @classmethod
    def resolve_id(cls, sticker_id: str) -> str:
        if sticker_id in cls._CANONICAL_REGISTRY:
            return sticker_id
        canonical = ", ".join(cls.available())
        raise ValueError(
            f"Sticker '{sticker_id}' no registrado. "
            f"Canonicos: [{canonical}]"
        )

    @classmethod
    def create(cls, sticker_id: str, **kwargs):
        canonical_id = cls.resolve_id(sticker_id)
        return cls._CANONICAL_REGISTRY[canonical_id](**kwargs)

    @classmethod
    def available(cls):
        return sorted(cls._CANONICAL_REGISTRY.keys())
