"""
VNC 后端

通过 VNC 协议连接远程桌面，支持截图和输入操作。
使用 vncdotool 库实现。
"""

import logging
import time
from typing import Tuple, Optional

from .base import ScreenCaptureBackend, ActionExecutionBackend

logger = logging.getLogger(__name__)


class VNCConnection:
    """VNC 连接管理，封装 vncdotool 客户端"""

    def __init__(self, host: str = "127.0.0.1", port: int = 5900, password: Optional[str] = None):
        self.host = host
        self.port = port
        self.password = password
        self.client = None

    def connect(self):
        """建立 VNC 连接"""
        from vncdotool import api
        server = f"{self.host}::{self.port}"
        self.client = api.connect(server, password=self.password)
        logger.info(f"VNC 已连接: {server}")

    def disconnect(self):
        """断开 VNC 连接"""
        if self.client:
            try:
                self.client.disconnect()
            except Exception:
                pass
            self.client = None

    def reconnect(self):
        """重连"""
        logger.info("VNC 重连中...")
        self.disconnect()
        time.sleep(1)
        self.connect()

    @property
    def connected(self) -> bool:
        return self.client is not None


class VNCScreenBackend(ScreenCaptureBackend):
    """VNC 屏幕截图后端"""

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 5900,
        password: Optional[str] = None,
    ):
        self._conn = VNCConnection(host, port, password)

    def connect(self) -> None:
        self._conn.connect()

    def disconnect(self) -> None:
        self._conn.disconnect()

    def capture(self, output_path: str) -> str:
        if not self._conn.connected:
            self._conn.connect()
        try:
            self._conn.client.captureScreen(output_path)
            return output_path
        except Exception as e:
            logger.warning(f"VNC 截图失败，尝试重连: {e}")
            self._conn.reconnect()
            self._conn.client.captureScreen(output_path)
            return output_path

    def get_screen_size(self) -> Tuple[int, int]:
        if not self._conn.connected:
            self._conn.connect()
        import tempfile, os
        from PIL import Image
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            tmppath = f.name
        try:
            self._conn.client.captureScreen(tmppath)
            img = Image.open(tmppath)
            return (img.width, img.height)
        except Exception:
            return (1920, 1080)
        finally:
            try:
                os.unlink(tmppath)
            except Exception:
                pass


class VNCActionBackend(ActionExecutionBackend):
    """VNC 动作执行后端"""

    # vncdotool 内部 KEYMAP 键名映射
    KEY_MAP = {
        "enter": "enter",
        "return": "enter",
        "tab": "tab",
        "escape": "esc",
        "backspace": "bsp",
        "delete": "del",
        "space": "space",
        "ctrl": "ctrl",
        "alt": "alt",
        "shift": "shift",
        "win": "super",
        "cmd": "super",
        "meta": "super",
        "windows": "super",
        "home": "home",
        "end": "end",
        "page_up": "pgup",
        "page_down": "pgdn",
        "arrow_up": "up",
        "arrow_down": "down",
        "arrow_left": "left",
        "arrow_right": "right",
    }

    def _key_name(self, key: str) -> str:
        """将逻辑键名转为 vncdotool 键名，单字符直接返回"""
        low = key.lower()
        if len(low) == 1:
            return low
        return self.KEY_MAP.get(low, low)

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 5900,
        password: Optional[str] = None,
    ):
        self._conn = VNCConnection(host, port, password)

    def connect(self) -> None:
        self._conn.connect()

    def disconnect(self) -> None:
        self._conn.disconnect()

    def _ensure_connected(self):
        if not self._conn.connected:
            self._conn.connect()

    def click(self, x: int, y: int, button: str = "left") -> None:
        self._ensure_connected()
        btn_map = {"left": 1, "middle": 2, "right": 3}
        btn = btn_map.get(button, 1)
        self._conn.client.mouseMove(x, y)
        time.sleep(0.05)
        self._conn.client.mousePress(btn)

    def double_click(self, x: int, y: int) -> None:
        self._ensure_connected()
        self._conn.client.mouseMove(x, y)
        self._conn.client.mousePress(1)
        time.sleep(0.1)
        self._conn.client.mousePress(1)

    def right_click(self, x: int, y: int) -> None:
        self.click(x, y, button="right")

    def drag(self, x1: int, y1: int, x2: int, y2: int, duration: float = 0.5) -> None:
        self._ensure_connected()
        self._conn.client.mouseMove(x1, y1)
        self._conn.client.mouseDown(1)
        # 分步移动模拟拖拽
        steps = max(int(duration / 0.05), 1)
        dx = (x2 - x1) / steps
        dy = (y2 - y1) / steps
        for i in range(1, steps + 1):
            self._conn.client.mouseMove(int(x1 + dx * i), int(y1 + dy * i))
            time.sleep(duration / steps)
        self._conn.client.mouseUp(1)

    def type_text(self, text: str) -> None:
        self._ensure_connected()
        for char in text:
            self._conn.client.keyPress(char)
            time.sleep(0.02)
        time.sleep(0.3)

    def hotkey(self, keys: list) -> None:
        self._ensure_connected()
        for key in keys[:-1]:
            self._conn.client.keyDown(self._key_name(key))
            time.sleep(0.05)
        # 按下最后一个键
        self._conn.client.keyPress(self._key_name(keys[-1]))
        time.sleep(0.05)
        # 释放修饰键（逆序）
        for key in reversed(keys[:-1]):
            self._conn.client.keyUp(self._key_name(key))

    def scroll(self, x: int, y: int, direction: str, amount: int = 3) -> None:
        self._ensure_connected()
        self._conn.client.mouseMove(x, y)
        # VNC 滚轮: button 4 = 上, button 5 = 下
        btn = 5 if direction == "down" else 4
        for _ in range(amount):
            self._conn.client.mousePress(btn)
            time.sleep(0.05)

    def press(self, key: str) -> None:
        self._ensure_connected()
        self._conn.client.keyPress(self._key_name(key))

    def wake_screen(self):
        """发送空格键唤醒锁屏/休眠的桌面"""
        self._ensure_connected()
        self.press("space")
        time.sleep(1)
