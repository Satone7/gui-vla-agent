"""
后端模块

提供屏幕截图和动作执行的可插拔后端支持。
"""

from typing import Tuple
from .base import ScreenCaptureBackend, ActionExecutionBackend
from .pyautogui_backend import PyAutoGUIScreenBackend, PyAutoGUIActionBackend


def create_backends(
    backend_type: str = "local",
    **kwargs,
) -> Tuple[ScreenCaptureBackend, ActionExecutionBackend]:
    """
    工厂函数：根据类型创建后端对

    Args:
        backend_type: "local" (PyAutoGUI) 或 "vnc"
        **kwargs: VNC 后端参数 (host, port, password 等)

    Returns:
        (ScreenCaptureBackend, ActionExecutionBackend)
    """
    if backend_type == "local":
        return PyAutoGUIScreenBackend(), PyAutoGUIActionBackend()
    elif backend_type == "vnc":
        from .vnc_backend import VNCScreenBackend, VNCActionBackend
        host = kwargs.get("host", "127.0.0.1")
        port = kwargs.get("port", 5900)
        password = kwargs.get("password")
        return (
            VNCScreenBackend(host=host, port=port, password=password),
            VNCActionBackend(host=host, port=port, password=password),
        )
    else:
        raise ValueError(f"Unknown backend type: {backend_type}")


__all__ = [
    "ScreenCaptureBackend",
    "ActionExecutionBackend",
    "PyAutoGUIScreenBackend",
    "PyAutoGUIActionBackend",
    "create_backends",
]
