from __future__ import annotations

import logging


class OBSController:
    def __init__(self, host: str, port: int, password: str, enabled: bool = False) -> None:
        self.host = host
        self.port = port
        self.password = password
        self.enabled = enabled
        self.logger = logging.getLogger(__name__)
        self.client = None

    def connect(self) -> bool:
        if not self.enabled:
            self.logger.info("OBS disabled in config, running in mock mode")
            return False
        try:
            from obsws_python import ReqClient

            self.client = ReqClient(host=self.host, port=self.port, password=self.password, timeout=3)
            self.logger.info("OBS connected: %s:%s", self.host, self.port)
            return True
        except Exception as exc:
            self.logger.warning("OBS connect failed, fallback to mock mode: %s", exc)
            self.client = None
            return False

    def switch_scene(self, scene_name: str) -> None:
        if self.client is None:
            self.logger.info("Mock OBS scene switch => %s", scene_name)
            return
        try:
            self.client.set_current_program_scene(scene_name)
            self.logger.info("OBS switched scene => %s", scene_name)
        except Exception as exc:
            self.logger.error("OBS scene switch failed: %s", exc)
