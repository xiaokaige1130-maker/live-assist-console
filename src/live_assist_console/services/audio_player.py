from __future__ import annotations

import logging
import sys
from pathlib import Path


def play_audio(audio_path: Path) -> None:
    logger = logging.getLogger(__name__)
    try:
        from playsound3 import playsound

        playsound(str(audio_path), block=False)
        logger.info("Playing audio via playsound3: %s", audio_path)
    except Exception as exc:
        logger.warning("Audio playback fallback only, file=%s, reason=%s", audio_path, exc)
        if sys.platform.startswith("win"):
            try:
                import winsound

                winsound.PlaySound(str(audio_path), winsound.SND_FILENAME | winsound.SND_ASYNC)
                logger.info("Playing audio via winsound: %s", audio_path)
            except Exception as inner_exc:
                logger.error("winsound playback failed: %s", inner_exc)
