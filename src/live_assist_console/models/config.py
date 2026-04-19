from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import json


@dataclass(slots=True)
class OBSConfig:
    host: str = "127.0.0.1"
    port: int = 4455
    password: str = ""
    enabled: bool = False
    default_scene: str = "商品讲解"


@dataclass(slots=True)
class TTSConfig:
    provider: str = "mock"
    output_dir: str = "cache/audio"
    voice: str = "zh-CN-demo"
    sample_rate: int = 22050


@dataclass(slots=True)
class RiskControlConfig:
    blocked_words: list[str] = field(default_factory=list)
    strict_mode: bool = False


@dataclass(slots=True)
class LoggingConfig:
    level: str = "INFO"
    file: str = "logs/app.log"


@dataclass(slots=True)
class AppConfig:
    obs: OBSConfig = field(default_factory=OBSConfig)
    tts: TTSConfig = field(default_factory=TTSConfig)
    hotkeys: dict[str, str] = field(default_factory=dict)
    risk_control: RiskControlConfig = field(default_factory=RiskControlConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)

    @classmethod
    def load(cls, path: str | Path) -> "AppConfig":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(
            obs=OBSConfig(**raw.get("obs", {})),
            tts=TTSConfig(**raw.get("tts", {})),
            hotkeys=raw.get("hotkeys", {}),
            risk_control=RiskControlConfig(**raw.get("risk_control", {})),
            logging=LoggingConfig(**raw.get("logging", {})),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "obs": self.obs.__dict__,
            "tts": self.tts.__dict__,
            "hotkeys": self.hotkeys,
            "risk_control": self.risk_control.__dict__,
            "logging": self.logging.__dict__,
        }
