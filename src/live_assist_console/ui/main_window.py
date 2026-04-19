from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from live_assist_console.adapters.obs_controller import OBSController
from live_assist_console.models.config import AppConfig
from live_assist_console.models.script import ProductScript
from live_assist_console.services.audio_player import play_audio
from live_assist_console.services.risk_detector import RiskResult
from live_assist_console.services.script_service import ScriptService
from live_assist_console.ui.prompter_window import PrompterWindow


class MainWindow(QMainWindow):
    def __init__(self, config: AppConfig, script_service: ScriptService, obs_controller: OBSController) -> None:
        super().__init__()
        self.config = config
        self.script_service = script_service
        self.obs_controller = obs_controller
        self.prompter = PrompterWindow()
        self.logger = logging.getLogger(__name__)
        self.current_script: ProductScript | None = None
        self._setup_ui()
        self._setup_hotkeys()
        self.load_scripts()

    def _setup_ui(self) -> None:
        self.setWindowTitle("Live Assist Console MVP")
        self.resize(1200, 720)

        central = QWidget()
        root = QHBoxLayout(central)

        self.script_list = QListWidget()
        self.script_list.itemSelectionChanged.connect(self.on_script_selected)
        root.addWidget(self.script_list, 1)

        right_panel = QVBoxLayout()
        self.current_line_label = QLabel("当前讲解")
        self.current_line_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        right_panel.addWidget(self.current_line_label)

        self.line_text = QTextEdit()
        self.line_text.setReadOnly(True)
        right_panel.addWidget(self.line_text, 3)

        self.risk_label = QLabel("风控检测：未开始")
        right_panel.addWidget(self.risk_label)

        button_row = QHBoxLayout()
        self.prev_button = QPushButton("上一句")
        self.prev_button.clicked.connect(self.on_previous_line)
        button_row.addWidget(self.prev_button)

        self.next_button = QPushButton("下一句")
        self.next_button.clicked.connect(self.on_next_line)
        button_row.addWidget(self.next_button)

        self.play_button = QPushButton("生成并播放")
        self.play_button.clicked.connect(self.on_play_line)
        button_row.addWidget(self.play_button)

        self.scene_button = QPushButton("切换 OBS 场景")
        self.scene_button.clicked.connect(self.on_switch_scene)
        button_row.addWidget(self.scene_button)

        self.prompter_button = QPushButton("显示提词器")
        self.prompter_button.clicked.connect(self.on_toggle_prompter)
        button_row.addWidget(self.prompter_button)

        right_panel.addLayout(button_row)
        root.addLayout(right_panel, 3)

        self.setCentralWidget(central)

        menu = self.menuBar().addMenu("文件")
        show_prompter_action = QAction("显示提词器", self)
        show_prompter_action.triggered.connect(self.on_toggle_prompter)
        menu.addAction(show_prompter_action)

    def _setup_hotkeys(self) -> None:
        self.shortcuts = [
            QShortcut(QKeySequence(self.config.hotkeys.get("next_line", "Ctrl+Alt+Down")), self, activated=self.on_next_line),
            QShortcut(QKeySequence(self.config.hotkeys.get("prev_line", "Ctrl+Alt+Up")), self, activated=self.on_previous_line),
            QShortcut(QKeySequence(self.config.hotkeys.get("play_line", "Ctrl+Alt+P")), self, activated=self.on_play_line),
            QShortcut(QKeySequence(self.config.hotkeys.get("switch_scene", "Ctrl+Alt+S")), self, activated=self.on_switch_scene),
        ]

    def load_scripts(self) -> None:
        self.script_list.clear()
        for script in self.script_service.all_scripts():
            item = QListWidgetItem(f"{script.name} [{script.category}]")
            item.setData(Qt.UserRole, script.product_id)
            self.script_list.addItem(item)
        if self.script_list.count() > 0:
            self.script_list.setCurrentRow(0)

    def on_script_selected(self) -> None:
        item = self.script_list.currentItem()
        if item is None:
            return
        product_id = item.data(Qt.UserRole)
        script = self.script_service.select_script(product_id)
        self.current_script = script
        if script is None:
            return
        self.logger.info("Selected script => %s", script.name)
        self.refresh_current_line()

    def refresh_current_line(self) -> None:
        line = self.script_service.state.current_line
        self.line_text.setPlainText(line)
        self.prompter.update_text(line)
        self.current_line_label.setText(
            f"当前讲解：{self.current_script.name if self.current_script else '-'} 第 {self.script_service.state.index + 1} 句"
        )
        self.update_risk_status(self.script_service.scan_current_line())

    def update_risk_status(self, result: RiskResult) -> None:
        if result.passed:
            self.risk_label.setText("风控检测：通过")
            self.risk_label.setStyleSheet("color: green;")
        else:
            self.risk_label.setText(f"风控检测：命中 {', '.join(result.blocked_words)}")
            self.risk_label.setStyleSheet("color: red;")

    def on_previous_line(self) -> None:
        self.script_service.previous_line()
        self.refresh_current_line()

    def on_next_line(self) -> None:
        self.script_service.next_line()
        self.refresh_current_line()

    def on_play_line(self) -> None:
        line = self.script_service.state.current_line
        if not line:
            QMessageBox.information(self, "提示", "当前没有可播放文案")
            return
        result = self.script_service.scan_current_line()
        self.update_risk_status(result)
        if self.config.risk_control.strict_mode and not result.passed:
            QMessageBox.warning(self, "风控提醒", "当前文案命中风控词，严格模式下禁止播放")
            return
        audio_path = self.script_service.synthesize_current_line()
        play_audio(audio_path)
        self.statusBar().showMessage(f"已生成音频：{audio_path}", 5000)
        self.logger.info("Generated TTS => %s", audio_path)

    def on_switch_scene(self) -> None:
        if self.current_script is None:
            scene_name = self.config.obs.default_scene
        else:
            scene_name = self.current_script.default_scene
        self.obs_controller.switch_scene(scene_name)
        self.statusBar().showMessage(f"已切换场景：{scene_name}", 3000)

    def on_toggle_prompter(self) -> None:
        if self.prompter.isVisible():
            self.prompter.hide()
            self.prompter_button.setText("显示提词器")
        else:
            self.prompter.show()
            self.prompter.raise_()
            self.prompter.activateWindow()
            self.prompter_button.setText("隐藏提词器")

