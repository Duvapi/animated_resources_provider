from stickers.cigarrin.actor import CigarrinActor


CigarrinSticker = CigarrinActor


def create_cigarrin_programmatic(view="front", **kwargs):
    """Factory para el recurso cigarrin.programmatic.v1."""
    return CigarrinActor(view=view, **kwargs)
