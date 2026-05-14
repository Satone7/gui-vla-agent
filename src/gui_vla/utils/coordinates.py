"""
坐标转换工具模块

处理不同模型之间的坐标格式转换。
"""

from typing import Tuple, Dict, Any


class CoordinateConverter:
    """
    坐标转换器

    不同模型使用不同的坐标范围：
    - UI-TARS: [0, 1000]
    - ShowUI: [0, 1000]
    - CogAgent: [0, 1000]
    - SeeClick: [0, 1]（归一化）
    - OmniParser: [0, 1]（归一化）

    提供统一的转换接口。
    """

    # 各模型的坐标范围
    MODEL_RANGES = {
        "ui-tars": (0, 1000),
        "showui": (0, 1000),
        "cogagent": (0, 1000),
        "seeclick": (0, 1),
        "omniparser": (0, 1),
    }

    # 内部标准范围
    STANDARD_RANGE = (0, 1000)

    @classmethod
    def to_standard(cls, x: float, y: float, model_name: str) -> Tuple[int, int]:
        """
        从模型坐标转换为标准坐标 [0, 1000]

        Args:
            x: 模型横坐标
            y: 模型纵坐标
            model_name: 模型名称

        Returns:
            标准坐标 (x, y)
        """
        model_range = cls.MODEL_RANGES.get(model_name.lower(), cls.STANDARD_RANGE)
        min_val, max_val = model_range

        # 如果范围已经是 [0, 1000]，直接返回
        if max_val == 1000:
            return int(x), int(y)

        # 从 [0, 1] 转换到 [0, 1000]
        if max_val == 1:
            return int(x * 1000), int(y * 1000)

        # 一般情况：线性映射
        scale = 1000 / max_val
        return int(x * scale), int(y * scale)

    @classmethod
    def from_standard(cls, x: int, y: int, model_name: str) -> Tuple[float, float]:
        """
        从标准坐标转换为模型坐标

        Args:
            x: 标准横坐标
            y: 标准纵坐标
            model_name: 模型名称

        Returns:
            模型坐标 (x, y)
        """
        model_range = cls.MODEL_RANGES.get(model_name.lower(), cls.STANDARD_RANGE)
        min_val, max_val = model_range

        # 如果范围已经是 [0, 1000]，直接返回
        if max_val == 1000:
            return x, y

        # 从 [0, 1000] 转换到 [0, 1]
        if max_val == 1:
            return x / 1000, y / 1000

        # 一般情况
        scale = max_val / 1000
        return x * scale, y * scale

    @classmethod
    def to_pixel(
        cls,
        x: float,
        y: float,
        width: int,
        height: int,
        model_name: str = "ui-tars"
    ) -> Tuple[int, int]:
        """
        从模型坐标直接转换为像素坐标

        Args:
            x: 模型横坐标
            y: 模型纵坐标
            width: 屏幕宽度
            height: 屏幕高度
            model_name: 模型名称

        Returns:
            像素坐标 (x_pixel, y_pixel)
        """
        model_range = cls.MODEL_RANGES.get(model_name.lower(), cls.STANDARD_RANGE)
        max_val = model_range[1]

        x_pixel = int(x * width / max_val)
        y_pixel = int(y * height / max_val)

        return x_pixel, y_pixel

    @classmethod
    def from_pixel(
        cls,
        x_pixel: int,
        y_pixel: int,
        width: int,
        height: int,
        model_name: str = "ui-tars"
    ) -> Tuple[float, float]:
        """
        从像素坐标转换为模型坐标

        Args:
            x_pixel: 像素横坐标
            y_pixel: 像素纵坐标
            width: 屏幕宽度
            height: 屏幕高度
            model_name: 模型名称

        Returns:
            模型坐标 (x, y)
        """
        model_range = cls.MODEL_RANGES.get(model_name.lower(), cls.STANDARD_RANGE)
        max_val = model_range[1]

        x = x_pixel * max_val / width
        y = y_pixel * max_val / height

        return x, y

    @classmethod
    def bbox_to_center(cls, bbox: Tuple[int, int, int, int]) -> Tuple[int, int]:
        """
        从边界框计算中心点坐标

        Args:
            bbox: 边界框 (left, top, right, bottom)

        Returns:
            中心点坐标 (center_x, center_y)
        """
        left, top, right, bottom = bbox
        center_x = (left + right) // 2
        center_y = (top + bottom) // 2
        return center_x, center_y


def parse_coordinate_string(coord_str: str, model_name: str = "ui-tars") -> Tuple[int, int]:
    """
    解析坐标字符串

    支持多种格式：
    - "(100,200)"
    - "[100,200]"
    - "100,200"

    Args:
        coord_str: 坐标字符串
        model_name: 模型名称（用于确定坐标范围）

    Returns:
        标准坐标 (x, y)
    """
    import re

    # 提取数字
    numbers = re.findall(r"[\d.]+", coord_str)

    if len(numbers) >= 2:
        x, y = float(numbers[0]), float(numbers[1])
        return CoordinateConverter.to_standard(x, y, model_name)

    raise ValueError(f"无法解析坐标字符串: {coord_str}")


__all__ = ["CoordinateConverter", "parse_coordinate_string"]