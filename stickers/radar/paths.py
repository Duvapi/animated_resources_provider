from pathlib import Path


ASSETS_DIR = Path(__file__).resolve().parents[2] / "assets"
STICKERS_STATIC_DIR = ASSETS_DIR / "stickers" / "static"
RADAR_ASSET_DIR = ASSETS_DIR / "stickers" / "animated" / "radar_1"
RADAR_MANIFEST = RADAR_ASSET_DIR / "manifest.json"


def resolve_radar_path() -> Path:
    candidates = [
        STICKERS_STATIC_DIR / "radar_1.svg",
        ASSETS_DIR / "source" / "radar" / "radar_prueba.svg",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(
        "No se encontro radar_1.svg ni radar_prueba.svg en los assets."
    )
