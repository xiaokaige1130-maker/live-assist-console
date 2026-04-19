from __future__ import annotations

import logging
from pathlib import Path
from typing import Protocol

from live_assist_console.models.config import TTSConfig
from live_assist_console.services.audio_cache import AudioCache


class TTSProvider(Protocol):
    provider_name: str

    def synthesize(self, text: str) -> Path:
        ...


class BaseTTSProvider:
    provider_name = "base"

    def __init__(self, config: TTSConfig, cache: AudioCache) -> None:
        self.config = config
        self.cache = cache
        self.logger = logging.getLogger(self.__class__.__name__)

    def synthesize(self, text: str) -> Path:
        raise NotImplementedError


class MockTTSProvider(BaseTTSProvider):
    provider_name = "mock"

    def synthesize(self, text: str) -> Path:
        self.logger.info("Mock synthesize: %s", text)
        return self.cache.ensure_mock_audio(text, self.config.voice)


class PiperTTSProvider(BaseTTSProvider):
    provider_name = "piper"

    def synthesize(self, text: str) -> Path:
        self.logger.warning("Piper adapter placeholder in MVP, fallback to mock audio")
        return self.cache.ensure_mock_audio(text, self.config.voice)


class XTTSTTSProvider(BaseTTSProvider):
    provider_name = "xtts"

    def synthesize(self, text: str) -> Path:
        self.logger.warning("XTTS adapter placeholder in MVP, fallback to mock audio")
        return self.cache.ensure_mock_audio(text, self.config.voice)


class CosyVoiceTTSProvider(BaseTTSProvider):
    provider_name = "cosyvoice"

    def synthesize(self, text: str) -> Path:
        self.logger.warning("CosyVoice adapter placeholder in MVP, fallback to mock audio")
        return self.cache.ensure_mock_audio(text, self.config.voice)


class TTSService:
    def __init__(self, config: TTSConfig, cache_dir: Path) -> None:
        cache = AudioCache(cache_dir=cache_dir, sample_rate=config.sample_rate)
        providers = {
            "mock": MockTTSProvider(config, cache),
            "piper": PiperTTSProvider(config, cache),
            "xtts": XTTSTTSProvider(config, cache),
            "cosyvoice": CosyVoiceTTSProvider(config, cache),
        }
        self.provider = providers.get(config.provider.lower(), providers["mock"])
        self.logger = logging.getLogger(__name__)

    def synthesize(self, text: str) -> Path:
        return self.provider.synthesize(text)
