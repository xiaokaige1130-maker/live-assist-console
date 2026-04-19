from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from live_assist_console.models.script import ProductScript
from live_assist_console.services.risk_detector import RiskDetector, RiskResult
from live_assist_console.services.script_repository import ScriptRepository
from live_assist_console.services.tts_service import TTSService


@dataclass(slots=True)
class ScriptLineState:
    script: ProductScript | None = None
    index: int = 0

    @property
    def current_line(self) -> str:
        if self.script is None or not self.script.lines:
            return ""
        return self.script.lines[self.index]


class ScriptService:
    def __init__(self, repository: ScriptRepository, tts_service: TTSService, risk_detector: RiskDetector) -> None:
        self.repository = repository
        self.tts_service = tts_service
        self.risk_detector = risk_detector
        self.state = ScriptLineState()

    def all_scripts(self) -> list[ProductScript]:
        return self.repository.list_scripts()

    def select_script(self, product_id: str) -> ProductScript | None:
        for script in self.repository.list_scripts():
            if script.product_id == product_id:
                self.state = ScriptLineState(script=script, index=0)
                return script
        return None

    def next_line(self) -> str:
        if self.state.script and self.state.index < len(self.state.script.lines) - 1:
            self.state.index += 1
        return self.state.current_line

    def previous_line(self) -> str:
        if self.state.script and self.state.index > 0:
            self.state.index -= 1
        return self.state.current_line

    def scan_current_line(self) -> RiskResult:
        return self.risk_detector.scan(self.state.current_line)

    def synthesize_current_line(self) -> Path:
        return self.tts_service.synthesize(self.state.current_line)
