"""
PyAutoGUI 后端

本地桌面截图和动作执行，从 gui_agent.py 中抽取的逻辑。
"""

import logging
from typing import Tuple

from .base import ScreenCaptureBackend, ActionExecutionBackend

logger = logging.getLogger(__name__)


class PyAutoGUIScreenBackend(ScreenCaptureBackend):
    """PyAutoGUI 屏幕截图后端"""

    def capture(self, output_path: str) -> str:
        import pyautogui
        screenshot = pyautogui.screenshot()
        screenshot.save(output_path)
        return output_path

    def get_screen_size(self) -> Tuple[int, int]:
        import pyautogui
        size = pyautogui.size()
        return (size.width, size.height)


class PyAutoGUIActionBackend(ActionExecutionBackend):
    """PyAutoGUI 动作执行后端"""

    # VNC/pyautogui 按键名映射
    KEY_MAP = {
        "enter": "enter",
        "tab": "tab",
        "escape": "escape",
        "backspace": "backspace",
        "delete": "delete",
        "space": "space",
        "ctrl": "ctrl",
        "alt": "alt",
        "shift": "shift",
        "win": "win",
        "cmd": "command",
        "home": "home",
        "end": "end",
        "page_up": "pageup",
        "page_down": "pagedown",
        "arrow_up": "up",
        "arrow_down": "down",
        "arrow_left": "left",
        "arrow_right": "right",
    }

    def click(self, x: int, y: int, button: str = "left") -> None:
        import pyautogui
        pyautogui.click(x, y, button=button)

    def double_click(self, x: int, y: int) -> None:
        import pyautogui
        pyautogui.doubleClick(x, y)

    def right_click(self, x: int, y: int) -> None:
        import pyautogui
        pyautogui.rightClick(x, y)

    def drag(self, x1: int, y1: int, x2: int, y2: int, duration: float = 0.5) -> None:
        import pyautogui
        pyautogui.moveTo(x1, y1)
        pyautogui.dragTo(x2, y2, duration=duration)

    def type_text(self, text: str) -> None:
        import pyautogui
        pyautogui.typewrite(text)

    def hotkey(self, keys: list) -> None:
        import pyautogui
        mapped = [self.KEY_MAP.get(k.lower(), k) for k in keys]
        pyautogui.hotkey(*mapped)

    def scroll(self, x: int, y: int, direction: str, amount: int = 3) -> None:
        import pyautogui
        scroll_amount = 100 * amount if direction == "down" else -100 * amount
        pyautogui.scroll(scroll_amount, x, y)

    def press(self, key: str) -> None:
        import pyautogui
        key = self.KEY_MAP.get(key.lower(), key)
        pyautogui.press(key)
