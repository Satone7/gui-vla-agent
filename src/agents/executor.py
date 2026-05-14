"""
动作执行器模块

将模型输出的动作指令转换为实际操作。
"""

import time
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class ActionExecutor:
    """
    动作执行器

    执行模型输出的动作指令。
    """

    def __init__(
        self,
        screen_width: int = 1920,
        screen_height: int = 1080,
        safety_mode: bool = True,
        action_delay: float = 0.1
    ):
        """
        初始化执行器

        Args:
            screen_width: 屏幕宽度
            screen_height: 屏幕高度
            safety_mode: 安全模式（限制敏感操作）
            action_delay: 动作间延迟
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.safety_mode = safety_mode
        self.action_delay = action_delay

        # 敏感操作列表（安全模式下需要确认）
        self.sensitive_actions = ["hotkey", "type"]

        # 执行统计
        self.execution_count = 0
        self.error_count = 0

    def execute(self, action: "Action") -> Dict[str, Any]:
        """执行动作（在 gui_agent.py 中实现）"""
        pass  # 实际实现见 gui_agent.py


class KeyboardExecutor:
    """
    键盘操作执行器

    处理所有键盘相关操作。
    """

    # 特殊按键映射
    SPECIAL_KEYS = {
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

    def type_text(self, text: str, interval: float = 0.05) -> bool:
        """
        输入文本

        Args:
            text: 文本内容
            interval: 字符间间隔

        Returns:
            是否成功
        """
        import pyautogui

        try:
            pyautogui.typewrite(text, interval=interval)
            return True
        except Exception as e:
            logger.error(f"文本输入失败: {e}")
            return False

    def press_key(self, key: str) -> bool:
        """按下单个按键"""
        import pyautogui

        key = self.SPECIAL_KEYS.get(key.lower(), key)
        try:
            pyautogui.press(key)
            return True
        except Exception as e:
            logger.error(f"按键失败: {e}")
            return False

    def hotkey(self, keys: list) -> bool:
        """执行组合键"""
        import pyautogui

        keys = [self.SPECIAL_KEYS.get(k.lower(), k) for k in keys]
        try:
            pyautogui.hotkey(*keys)
            return True
        except Exception as e:
            logger.error(f"组合键执行失败: {e}")
            return False


class MouseExecutor:
    """
    鼠标操作执行器

    处理所有鼠标相关操作。
    """

    def __init__(self, screen_width: int = 1920, screen_height: int = 1080):
        self.screen_width = screen_width
        self.screen_height = screen_height

    def click(self, x_norm: int, y_norm: int, button: str = "left") -> bool:
        """
        点击操作

        Args:
            x_norm: 归一化横坐标 [0, 1000]
            y_norm: 归一化纵坐标 [0, 1000]
            button: 鼠标按钮 (left/right/middle)

        Returns:
            是否成功
        """
        import pyautogui

        x = int(x_norm * self.screen_width / 1000)
        y = int(y_norm * self.screen_height / 1000)

        try:
            pyautogui.click(x, y, button=button)
            return True
        except Exception as e:
            logger.error(f"点击失败: {e}")
            return False

    def double_click(self, x_norm: int, y_norm: int) -> bool:
        """双击"""
        import pyautogui

        x = int(x_norm * self.screen_width / 1000)
        y = int(y_norm * self.screen_height / 1000)

        try:
            pyautogui.doubleClick(x, y)
            return True
        except:
            return False

    def drag(self, x1_norm: int, y1_norm: int, x2_norm: int, y2_norm: int, duration: float = 0.5) -> bool:
        """拖拽"""
        import pyautogui

        x1 = int(x1_norm * self.screen_width / 1000)
        y1 = int(y1_norm * self.screen_height / 1000)
        x2 = int(x2_norm * self.screen_width / 1000)
        y2 = int(y2_norm * self.screen_height / 1000)

        try:
            pyautogui.moveTo(x1, y1)
            pyautogui.dragTo(x2, y2, duration=duration)
            return True
        except:
            return False

    def scroll(self, x_norm: int, y_norm: int, direction: str, amount: int = 100) -> bool:
        """滚动"""
        import pyautogui

        x = int(x_norm * self.screen_width / 1000)
        y = int(y_norm * self.screen_height / 1000)

        scroll_amount = amount if direction == "down" else -amount

        try:
            pyautogui.scroll(scroll_amount, x, y)
            return True
        except:
            return False


__all__ = ["ActionExecutor", "KeyboardExecutor", "MouseExecutor"]