"""
后端抽象基类

定义屏幕截图和动作执行的统一接口，支持 PyAutoGUI、VNC 等不同后端。
"""

from abc import ABC, abstractmethod
from typing import Tuple


class ScreenCaptureBackend(ABC):
    """屏幕截图后端接口"""

    @abstractmethod
    def capture(self, output_path: str) -> str:
        """
        截取屏幕并保存到文件

        Args:
            output_path: 保存路径

        Returns:
            截图文件路径
        """
        ...

    @abstractmethod
    def get_screen_size(self) -> Tuple[int, int]:
        """
        获取屏幕分辨率

        Returns:
            (width, height) 像素
        """
        ...

    def connect(self) -> None:
        """建立连接（可选实现）"""
        pass

    def disconnect(self) -> None:
        """断开连接（可选实现）"""
        pass


class ActionExecutionBackend(ABC):
    """动作执行后端接口"""

    @abstractmethod
    def click(self, x: int, y: int, button: str = "left") -> None:
        """点击 (像素坐标)"""
        ...

    @abstractmethod
    def double_click(self, x: int, y: int) -> None:
        """双击"""
        ...

    @abstractmethod
    def right_click(self, x: int, y: int) -> None:
        """右键点击"""
        ...

    @abstractmethod
    def drag(self, x1: int, y1: int, x2: int, y2: int, duration: float = 0.5) -> None:
        """拖拽"""
        ...

    @abstractmethod
    def type_text(self, text: str) -> None:
        """输入文本"""
        ...

    @abstractmethod
    def hotkey(self, keys: list) -> None:
        """组合键"""
        ...

    @abstractmethod
    def scroll(self, x: int, y: int, direction: str, amount: int = 3) -> None:
        """滚动"""
        ...

    @abstractmethod
    def press(self, key: str) -> None:
        """按下单个按键"""
        ...

    def connect(self) -> None:
        """建立连接（可选实现）"""
        pass

    def disconnect(self) -> None:
        """断开连接（可选实现）"""
        pass
