"""测试动作空间模块"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui_vla.action_space import Action, ActionType, Coordinate, ActionSpace


class TestCoordinate:
    """测试坐标类"""

    def test_create_coordinate(self):
        """测试创建坐标"""
        coord = Coordinate(500, 500)
        assert coord.x == 500
        assert coord.y == 500

    def test_coordinate_range_validation(self):
        """测试坐标范围验证"""
        # 正常范围
        coord = Coordinate(1000, 1000)
        assert coord.x == 1000

        # 超出范围应该报错
        with pytest.raises(ValueError):
            Coordinate(1001, 500)

        with pytest.raises(ValueError):
            Coordinate(500, -1)

    def test_to_pixel(self):
        """测试转换为像素坐标"""
        coord = Coordinate(500, 500)

        # 在 1920x1080 分辨率下
        x, y = coord.to_pixel(1920, 1080)
        assert x == 960  # 500 * 1920 / 1000
        assert y == 540  # 500 * 1080 / 1000

    def test_from_pixel(self):
        """测试从像素坐标创建"""
        coord = Coordinate.from_pixel(960, 540, 1920, 1080)
        assert coord.x == 500
        assert coord.y == 500

    def test_to_string(self):
        """测试字符串表示"""
        coord = Coordinate(100, 200)
        assert coord.to_string() == "(100,200)"


class TestAction:
    """测试动作类"""

    def test_create_click_action(self):
        """测试创建点击动作"""
        action = Action(
            action_type=ActionType.CLICK,
            coordinates=[Coordinate(500, 300)]
        )
        assert action.action_type == ActionType.CLICK
        assert len(action.coordinates) == 1

    def test_create_type_action(self):
        """测试创建文本输入动作"""
        action = Action(
            action_type=ActionType.TYPE,
            text="Hello"
        )
        assert action.action_type == ActionType.TYPE
        assert action.text == "Hello"

    def test_create_hotkey_action(self):
        """测试创建组合键动作"""
        action = Action(
            action_type=ActionType.HOTKEY,
            keys=["ctrl", "c"]
        )
        assert action.action_type == ActionType.HOTKEY
        assert action.keys == ["ctrl", "c"]

    def test_to_ui_tars_format_click(self):
        """测试 UI-TARS 格式转换 - 点击"""
        action = Action(
            action_type=ActionType.CLICK,
            coordinates=[Coordinate(100, 200)]
        )
        result = action.to_ui_tars_format()
        assert result == "click(start_box='(100,200)')"

    def test_to_ui_tars_format_type(self):
        """测试 UI-TARS 格式转换 - 输入"""
        action = Action(
            action_type=ActionType.TYPE,
            text="test"
        )
        result = action.to_ui_tars_format()
        assert result == "type(text='test')"

    def test_to_ui_tars_format_hotkey(self):
        """测试 UI-TARS 格式转换 - 组合键"""
        action = Action(
            action_type=ActionType.HOTKEY,
            keys=["ctrl", "c"]
        )
        result = action.to_ui_tars_format()
        assert "key1='ctrl'" in result
        assert "key2='c'" in result

    def test_to_dict(self):
        """测试字典转换"""
        action = Action(
            action_type=ActionType.CLICK,
            coordinates=[Coordinate(500, 500)],
            element_info="搜索按钮"
        )
        result = action.to_dict()
        assert result["action_type"] == "click"
        assert len(result["coordinates"]) == 1
        assert result["element_info"] == "搜索按钮"


class TestActionSpace:
    """测试动作空间类"""

    def test_create_click_factory(self):
        """测试工厂方法创建点击"""
        action = ActionSpace.create_click(500, 300, "按钮")
        assert action.action_type == ActionType.CLICK
        assert action.coordinates[0].x == 500
        assert action.element_info == "按钮"

    def test_create_drag_factory(self):
        """测试工厂方法创建拖拽"""
        action = ActionSpace.create_drag(100, 200, 500, 600)
        assert action.action_type == ActionType.DRAG
        assert len(action.coordinates) == 2

    def test_create_hotkey_factory(self):
        """测试工厂方法创建组合键"""
        action = ActionSpace.create_hotkey(["ctrl", "v"])
        assert action.action_type == ActionType.HOTKEY
        assert action.keys == ["ctrl", "v"]

    def test_parse_click_string(self):
        """测试解析点击字符串"""
        action = ActionSpace.parse_from_string("click(start_box='(100,200)')")
        assert action.action_type == ActionType.CLICK
        assert action.coordinates[0].x == 100
        assert action.coordinates[0].y == 200

    def test_parse_type_string(self):
        """测试解析输入字符串"""
        action = ActionSpace.parse_from_string("type(text='hello')")
        assert action.action_type == ActionType.TYPE
        assert action.text == "hello"

    def test_parse_wait_string(self):
        """测试解析等待字符串"""
        action = ActionSpace.parse_from_string("wait(seconds=2)")
        assert action.action_type == ActionType.WAIT
        assert action.wait_seconds == 2.0

    def test_desktop_actions_list(self):
        """测试桌面端动作列表"""
        assert ActionType.CLICK in ActionSpace.DESKTOP_ACTIONS
        assert ActionType.HOTKEY in ActionSpace.DESKTOP_ACTIONS
        assert ActionType.FINISHED in ActionSpace.DESKTOP_ACTIONS

    def test_mobile_actions_list(self):
        """测试移动端动作列表"""
        assert ActionType.CLICK in ActionSpace.MOBILE_ACTIONS
        assert ActionType.HOTKEY not in ActionSpace.MOBILE_ACTIONS


if __name__ == "__main__":
    pytest.main([__file__, "-v"])