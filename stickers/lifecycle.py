class LoopableStickerMixin:
    """Minimal lifecycle contract for reusable animated stickers."""

    _playing: bool = False

    @property
    def is_playing(self) -> bool:
        return bool(getattr(self, "_playing", False))

    def _set_playing(self, playing: bool):
        self._playing = bool(playing)
        return self

    def start_loop(self, *args, **kwargs):
        return self._set_playing(True)

    def pause(self):
        return self._set_playing(False)

    def reset(self):
        return self
