from stickers.asset_animated_sticker import AnimatedFramesSticker
from stickers.radar.paths import RADAR_MANIFEST


def create_radar_frames_v1(scale=None, autoplay=False):
    return AnimatedFramesSticker(RADAR_MANIFEST, scale=scale, autoplay=autoplay)
