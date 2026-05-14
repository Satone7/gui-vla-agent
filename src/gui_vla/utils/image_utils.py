"""
图像处理工具模块

提供截图捕获和处理功能。
"""

from typing import Tuple, Optional, List
from pathlib import Path
import logging
import time

logger = logging.getLogger(__name__)


class ImageProcessor:
    """
    图像处理器

    提供截图捕获、缩放、格式转换等功能。
    """

    @staticmethod
    def capture_screenshot(
        output_path: Optional[str] = None,
        region: Optional[Tuple[int, int, int, int]] = None
    ) -> "PIL.Image.Image":
        """
        捕获屏幕截图

        Args:
            output_path: 保存路径（可选）
            region: 截取区域 (left, top, right, bottom)（可选）

        Returns:
            PIL Image 对象
        """
        from PIL import Image
        import pyautogui

        # 捕获截图
        if region:
            screenshot = pyautogui.screenshot(region=region)
        else:
            screenshot = pyautogui.screenshot()

        # 保存
        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            screenshot.save(output_path)
            logger.info(f"截图已保存: {output_path}")

        return screenshot

    @staticmethod
    def resize_for_model(
        image: "PIL.Image.Image",
        max_width: int = 1920,
        max_height: int = 1080,
        maintain_aspect: bool = True
    ) -> "PIL.Image.Image":
        """
        根据模型要求调整图像大小

        Args:
            image: PIL Image 对象
            max_width: 最大宽度
            max_height: 最大高度
            maintain_aspect: 是否保持纵横比

        Returns:
            调整后的图像
        """
        width, height = image.size

        if width <= max_width and height <= max_height:
            return image

        if maintain_aspect:
            # 计算缩放比例
            scale = min(max_width / width, max_height / height)
            new_width = int(width * scale)
            new_height = int(height * scale)
        else:
            new_width = max_width
            new_height = max_height

        resized = image.resize((new_width, new_height), Image.LANCZOS)
        return resized

    @staticmethod
    def encode_to_base64(image: "PIL.Image.Image") -> str:
        """
        将图像编码为 base64 字符串

        Args:
            image: PIL Image 对象

        Returns:
            base64 编码字符串
        """
        import base64
        from io import BytesIO

        buffer = BytesIO()
        image.save(buffer, format="PNG")
        encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")

        return encoded

    @staticmethod
    def decode_from_base64(base64_str: str) -> "PIL.Image.Image":
        """
        从 base64 字符串解码图像

        Args:
            base64_str: base64 编码字符串

        Returns:
            PIL Image 对象
        """
        import base64
        from io import BytesIO
        from PIL import Image

        decoded = base64.b64decode(base64_str)
        buffer = BytesIO(decoded)
        image = Image.open(buffer)

        return image

    @staticmethod
    def annotate_with_coordinates(
        image: "PIL.Image.Image",
        coordinates: List[Tuple[int, int]],
        labels: Optional[List[str]] = None
    ) -> "PIL.Image.Image":
        """
        在图像上标注坐标点

        Args:
            image: PIL Image 对象
            coordinates: 坐标点列表 [(x, y), ...]
            labels: 标签列表（可选）

        Returns:
            标注后的图像
        """
        from PIL import ImageDraw, ImageFont

        # 创建副本
        annotated = image.copy()
        draw = ImageDraw.Draw(annotated)

        # 默认字体
        try:
            font = ImageFont.truetype("arial.ttf", 12)
        except:
            font = ImageFont.load_default()

        width, height = image.size

        for i, (x, y) in enumerate(coordinates):
            # 从归一化坐标转换到像素坐标
            x_pixel = int(x * width / 1000)
            y_pixel = int(y * height / 1000)

            # 绘制圆点
            radius = 5
            draw.ellipse(
                [(x_pixel - radius, y_pixel - radius), (x_pixel + radius, y_pixel + radius)],
                fill="red",
                outline="black"
            )

            # 绘制标签
            if labels and i < len(labels):
                draw.text((x_pixel + radius + 2, y_pixel - radius), labels[i], fill="black", font=font)
            else:
                draw.text((x_pixel + radius + 2, y_pixel - radius), str(i), fill="black", font=font)

        return annotated

    @staticmethod
    def get_image_info(image: "PIL.Image.Image") -> dict:
        """
        获取图像基本信息
        """
        return {
            "width": image.width,
            "height": image.height,
            "mode": image.mode,
            "format": image.format if hasattr(image, "format") else "unknown",
        }


def capture_sequence(
    output_dir: str,
    interval: float = 1.0,
    count: int = 10,
    prefix: str = "screen"
) -> List[str]:
    """
    按时间间隔捕获一系列截图

    Args:
        output_dir: 输出目录
        interval: 时间间隔（秒）
        count: 截图数量
        prefix: 文件名前缀

    Returns:
        截图路径列表
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    paths = []
    for i in range(count):
        path = f"{output_dir}/{prefix}_{i:04d}.png"
        ImageProcessor.capture_screenshot(path)
        paths.append(path)
        time.sleep(interval)

    return paths


__all__ = ["ImageProcessor", "capture_sequence"]