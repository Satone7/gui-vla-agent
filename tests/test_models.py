"""测试坐标转换工具"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui_vla.utils.coordinates import CoordinateConverter, parse_coordinate_string


class TestCoordinateConverter:
    """测试坐标转换器"""

    def test_to_standard_from_1000_range(self):
        """测试从 [0,1000] 转换为标准"""
        x, y = CoordinateConverter.to_standard(500, 500, "ui-tars")
        assert x == 500
        assert y == 500

    def test_to_standard_from_1_range(self):
        """测试从 [0,1] 转换为标准"""
        x, y = CoordinateConverter.to_standard(0.5, 0.5, "seeclick")
        assert x == 500
        assert y == 500

    def test_from_standard_to_1000_range(self):
        """测试从标准转换到 [0,1000]"""
        x, y = CoordinateConverter.from_standard(500, 500, "ui-tars")
        assert x == 500
        assert y == 500

    def test_from_standard_to_1_range(self):
        """测试从标准转换到 [0,1]"""
        x, y = CoordinateConverter.from_standard(500, 500, "seeclick")
        assert x == 0.5
        assert y == 0.5

    def test_to_pixel_from_1000(self):
        """测试从 [0,1000] 转像素"""
        x, y = CoordinateConverter.to_pixel(500, 500, 1920, 1080, "ui-tars")
        assert x == 960
        assert y == 540

    def test_to_pixel_from_1(self):
        """测试从 [0,1] 转像素"""
        x, y = CoordinateConverter.to_pixel(0.5, 0.5, 1920, 1080, "seeclick")
        assert x == 960
        assert y == 540

    def test_bbox_to_center(self):
        """测试边界框中心计算"""
        center = CoordinateConverter.bbox_to_center((100, 200, 300, 400))
        assert center == (200, 300)

    def test_model_ranges_defined(self):
        """测试模型范围定义"""
        assert CoordinateConverter.MODEL_RANGES["ui-tars"] == (0, 1000)
        assert CoordinateConverter.MODEL_RANGES["seeclick"] == (0, 1)


class TestParseCoordinateString:
    """测试坐标字符串解析"""

    def test_parse_parentheses_format(self):
        """测试圆括号格式"""
        x, y = parse_coordinate_string("(500,300)")
        assert x == 500
        assert y == 300

    def test_parse_brackets_format(self):
        """测试方括号格式"""
        x, y = parse_coordinate_string("[500,300]")
        assert x == 500
        assert y == 300

    def test_parse_simple_format(self):
        """测试简单格式"""
        x, y = parse_coordinate_string("500,300")
        assert x == 500
        assert y == 300

    def test_parse_with_model_name(self):
        """测试指定模型名称"""
        # SeeClick 使用 [0,1] 范围
        x, y = parse_coordinate_string("(0.5,0.3)", "seeclick")
        assert x == 500  # 转换到标准范围
        assert y == 300


if __name__ == "__main__":
    pytest.main([__file__, "-v"])