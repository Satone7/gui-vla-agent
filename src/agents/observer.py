"""
界面观察器模块

监控屏幕状态，捕获截图并分析界面变化。
"""

import time
import logging
from typing import Dict, Any, Optional, List, Callable
from pathlib import Path
from PIL import Image

logger = logging.getLogger(__name__)


class ScreenObserver:
    """
    屏幕观察器

    持续监控屏幕状态，支持：
    - 定时截图
    - 变化检测
    - 界面分析
    """

    def __init__(
        self,
        screenshot_dir: str = "data/demo",
        capture_interval: float = 1.0,
        detect_changes: bool = True
    ):
        """
        初始化观察器

        Args:
            screenshot_dir: 截图保存目录
            capture_interval: 捕获间隔（秒）
            detect_changes: 是否检测变化
        """
        self.screenshot_dir = Path(screenshot_dir)
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        self.capture_interval = capture_interval
        self.detect_changes = detect_changes

        # 状态跟踪
        self.last_screenshot: Optional[Image.Image] = None
        self.screenshot_count = 0
        self.is_monitoring = False
        self.on_change_detected: Optional[Callable] = None

    def capture(self, output_path: Optional[str] = None) -> str:
        """
        捕获当前屏幕截图

        Args:
            output_path: 保存路径（可选）

        Returns:
            截图文件路径
        """
        import pyautogui

        if not output_path:
            output_path = str(self.screenshot_dir / f"screen_{self.screenshot_count:04d}.png")
            self.screenshot_count += 1

        screenshot = pyautogui.screenshot()
        screenshot.save(output_path)

        self.last_screenshot = screenshot
        logger.debug(f"截图已保存: {output_path}")

        return output_path

    def capture_region(self, region: tuple, output_path: Optional[str] = None) -> str:
        """
        捕获指定区域截图

        Args:
            region: 区域 (left, top, width, height)
            output_path: 保存路径

        Returns:
            截图文件路径
        """
        import pyautogui

        if not output_path:
            output_path = str(self.screenshot_dir / f"region_{self.screenshot_count:04d}.png")
            self.screenshot_count += 1

        screenshot = pyautogui.screenshot(region=region)
        screenshot.save(output_path)

        return output_path

    def detect_screen_change(self, threshold: float = 0.05) -> bool:
        """
        检测屏幕是否发生变化

        Args:
            threshold: 变化阈值（像素比例）

        Returns:
            是否检测到变化
        """
        import pyautogui
        import numpy as np

        current = pyautogui.screenshot()

        if self.last_screenshot is None:
            self.last_screenshot = current
            return True

        # 比较两张截图
        try:
            current_array = np.array(current)
            last_array = np.array(self.last_screenshot)

            # 计算差异像素比例
            diff = np.abs(current_array - last_array)
            changed_pixels = np.sum(diff > 10)  # 差异超过 10 的像素
            total_pixels = current_array.shape[0] * current_array.shape[1] * current_array.shape[2]
            change_ratio = changed_pixels / total_pixels

            if change_ratio > threshold:
                self.last_screenshot = current
                return True

        except Exception as e:
            logger.error(f"变化检测失败: {e}")

        return False

    def get_screen_info(self) -> Dict[str, Any]:
        """
        获取屏幕信息

        Returns:
            屏幕信息字典
        """
        import pyautogui

        return {
            "resolution": pyautogui.size(),
            "mouse_position": pyautogui.position(),
            "screenshot_count": self.screenshot_count,
        }

    def start_monitoring(self, callback: Optional[Callable] = None):
        """
        开始持续监控

        Args:
            callback: 变化检测回调函数
        """
        self.is_monitoring = True
        self.on_change_detected = callback

        logger.info("开始屏幕监控")

    def stop_monitoring(self):
        """停止监控"""
        self.is_monitoring = False
        logger.info("停止屏幕监控")

    def monitor_loop(self):
        """监控循环"""
        while self.is_monitoring:
            self.capture()

            if self.detect_changes and self.detect_screen_change():
                if self.on_change_detected:
                    self.on_change_detected(self.last_screenshot)

            time.sleep(self.capture_interval)


class UIElementDetector:
    """
    UI 元素检测器

    使用 OmniParser 或其他方法检测界面元素。
    """

    def __init__(self, use_omniparser: bool = False):
        """
        初始化检测器

        Args:
            use_omniparser: 是否使用 OmniParser
        """
        self.use_omniparser = use_omniparser
        self.omniparser = None

        if use_omniparser:
            self._load_omniparser()

    def _load_omniparser(self):
        """加载 OmniParser 模型"""
        # TODO: 实现 OmniParser 加载
        logger.info("OmniParser 模型加载中...")

    def detect_elements(self, image: Image.Image) -> List[Dict[str, Any]]:
        """
        检测界面元素

        Args:
            image: 屏幕截图

        Returns:
            元素列表
        """
        if self.use_omniparser:
            return self._detect_with_omniparser(image)
        else:
            return self._detect_with_cv(image)

    def _detect_with_omniparser(self, image: Image.Image) -> List[Dict[str, Any]]:
        """使用 OmniParser 检测"""
        # TODO: 实现
        return []

    def _detect_with_cv(self, image: Image.Image) -> List[Dict[str, Any]]:
        """使用传统 CV 方法检测"""
        import cv2
        import numpy as np

        # 转换为 OpenCV 格式
        cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # 简单的边缘检测
        edges = cv2.Canny(cv_image, 50, 150)

        # 查找轮廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        elements = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            if w > 20 and h > 20:  # 过滤小元素
                elements.append({
                    "bbox": (x, y, x + w, y + h),
                    "width": w,
                    "height": h,
                    "area": w * h,
                })

        return elements


__all__ = ["ScreenObserver", "UIElementDetector"]