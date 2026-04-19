from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class RiskResult:
    text: str
    blocked_words: list[str]

    @property
    def passed(self) -> bool:
        return not self.blocked_words


class RiskDetector:
    def __init__(self, blocked_words: list[str]) -> None:
        self.blocked_words = blocked_words

    def scan(self, text: str) -> RiskResult:
        found = [word for word in self.blocked_words if word and word in text]
        return RiskResult(text=text, blocked_words=found)
