from __future__ import annotations

from pathlib import Path
import hashlib
import logging
import wave


class AudioCache:
    def __init__(self, cache_dir: Path, sample_rate: int = 22050) -> None:
        self.cache_dir = cache_dir
        self.sample_rate = sample_rate
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)

    def get_path(self, text: str, voice: str) -> Path:
        digest = hashlib.sha1(f"{voice}:{text}".encode("utf-8")).hexdigest()
        return self.cache_dir / f"{digest}.wav"

    def ensure_mock_audio(self, text: str, voice: str) -> Path:
        target = self.get_path(text, voice)
        if target.exists():
            return target
        duration_seconds = max(1, min(len(text) // 8, 6))
        nframes = duration_seconds * self.sample_rate
        with wave.open(str(target), "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(b"\x00\x00" * nframes)
        self.logger.info("Created mock audio cache: %s", target)
        return target
