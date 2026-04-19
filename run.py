import ctypes
import os
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from live_assist_console.main import main


def _show_windows_error(message: str, title: str = "Live Assist Console 启动失败") -> None:
    if os.name != "nt":
        return
    try:
        ctypes.windll.user32.MessageBoxW(None, message, title, 0x10)
    except Exception:
        pass


if __name__ == "__main__":
    try:
        os.chdir(ROOT)
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as exc:
        details = "\n".join(
            [
                f"错误: {exc}",
                f"项目目录: {ROOT}",
                "详细堆栈已输出到当前进程标准错误。",
                "如使用双击启动，请改用 start_windows.bat 查看完整日志。",
            ]
        )
        traceback.print_exc()
        _show_windows_error(details)
        raise
