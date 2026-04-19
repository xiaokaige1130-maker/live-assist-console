from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from live_assist_console.adapters.obs_controller import OBSController
from live_assist_console.models.config import AppConfig
from live_assist_console.services.risk_detector import RiskDetector
from live_assist_console.services.script_repository import ScriptRepository
from live_assist_console.services.script_service import ScriptService
from live_assist_console.services.tts_service import TTSService
from live_assist_console.ui.main_window import MainWindow
from live_assist_console.utils.logger import setup_logging
from live_assist_console.utils.paths import AUDIO_CACHE_DIR, CONFIG_DIR, DATA_DIR, LOG_DIR


def build_app(config_path: Path) -> MainWindow:
    AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    config = AppConfig.load(config_path)
    setup_logging(config.logging.file, config.logging.level)
    repository = ScriptRepository(DATA_DIR / "scripts")
    tts_service = TTSService(config.tts, AUDIO_CACHE_DIR)
    risk_detector = RiskDetector(config.risk_control.blocked_words)
    script_service = ScriptService(repository, tts_service, risk_detector)
    obs_controller = OBSController(
        host=config.obs.host,
        port=config.obs.port,
        password=config.obs.password,
        enabled=config.obs.enabled,
    )
    obs_controller.connect()
    return MainWindow(config=config, script_service=script_service, obs_controller=obs_controller)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Live Assist Console MVP")
    parser.add_argument(
        "--config",
        default=str(CONFIG_DIR / "demo_config.json"),
        help="Path to config JSON",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config_path = Path(args.config).expanduser()
    if not config_path.is_absolute():
        config_path = (Path.cwd() / config_path).resolve()
    app = QApplication(sys.argv)
    window = build_app(config_path)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
