"""
动作空间定义模块

定义 GUI Agent 可执行的所有动作类型和坐标表示方式。
参考 UI-TARS 的设计，使用 [0, 1000] 归一化坐标范围。
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Tuple, Optional, Dict, Any
import json


class ActionType(Enum):
    """动作类型枚举"""
    # 鼠标操作
    CLICK = "click"              # 单击
    DOUBLE_CLICK = "double_click"  # 双击
    RIGHT_CLICK = "right_click"    # 右键点击
    DRAG = "drag"                 # 拖拽
    HOVER = "hover"               # 悬停
    SCROLL = "scroll"             # 滚动

    # 键盘操作
    HOTKEY = "hotkey"             # 组合键
    TYPE = "type"                 # 输入文本
    PRESS = "press"               # 单键按下

    # 特殊操作
    WAIT = "wait"                 # 等待
    FINISHED = "finished"         # 任务完成
    CALL_USER = "call_user"       # 请求用户介入


@dataclass
class Coordinate:
    """
    归一化坐标表示

    使用 [0, 1000] 范围表示坐标，与分辨率解耦。
    这种设计源自 UI-TARS，便于模型学习和跨平台应用。

    例如：
    - 坐标 (100, 200) 在 1920x1080 分辨率下对应像素 (192, 216)
    - 坐标 (500, 500) 在任何分辨率下都表示屏幕中心

    Attributes:
        x: 横坐标，范围 [0, 1000]
        y: 纵坐标，范围 [0, 1000]
    """
    x: int  # 范围 [0, 1000]
    y: int  # 范围 [0, 1000]

    def __post_init__(self):
        """验证并钳制坐标范围"""
        self.x = max(0, min(1000, self.x))
        self.y = max(0, min(1000, self.y))

    def to_pixel(self, width: int, height: int) -> Tuple[int, int]:
        """
        转换为像素坐标

        Args:
            width: 屏幕宽度（像素）
            height: 屏幕高度（像素）

        Returns:
            Tuple[int, int]: 像素坐标 (x_pixel, y_pixel)
        """
        x_pixel = int(self.x * width / 1000)
        y_pixel = int(self.y * height / 1000)
        return (x_pixel, y_pixel)

    def to_bbox_pixel(self, width: int, height: int) -> Tuple[int, int, int, int]:
        """
        转换为边界框像素坐标（用于点击操作）

        Args:
            width: 屏幕宽度
            height: 屏幕高度

        Returns:
            边界框坐标 (left, top, right, bottom)
        """
        # 默认点击区域为 10x10 的归一化区域
        padding = 5  # 归一化坐标下的边距
        left = max(0, self.x - padding)
        top = max(0, self.y - padding)
        right = min(1000, self.x + padding)
        bottom = min(1000, self.y + padding)

        return (
            int(left * width / 1000),
            int(top * height / 1000),
            int(right * width / 1000),
            int(bottom * height / 1000)
        )

    @classmethod
    def from_pixel(cls, x_pixel: int, y_pixel: int, width: int, height: int) -> "Coordinate":
        """
        从像素坐标创建归一化坐标

        Args:
            x_pixel: 像素横坐标
            y_pixel: 像素纵坐标
            width: 屏幕宽度
            height: 屏幕高度

        Returns:
            Coordinate: 归一化坐标对象
        """
        x = int(x_pixel * 1000 / width)
        y = int(y_pixel * 1000 / height)
        return cls(x, y)

    def to_string(self) -> str:
        """转换为字符串表示"""
        return f"({self.x},{self.y})"

    def to_dict(self) -> Dict[str, int]:
        """转换为字典"""
        return {"x": self.x, "y": self.y}


@dataclass
class Action:
    """
    GUI Agent 动作定义

    包含动作类型、坐标参数和额外信息。

    Attributes:
        action_type: 动作类型
        coordinates: 相关坐标（可能包含起点、终点等）
        text: 文本内容（用于 TYPE 操作）
        keys: 按键列表（用于 HOTKEY/PRESS 操作）
        scroll_direction: 滚动方向（up/down/left/right）
        scroll_count: 滚动次数
        wait_seconds: 等待秒数
        thought: 模型的思考过程（可选）
        element_info: 目标元素描述（可选）
    """
    action_type: ActionType
    coordinates: List[Coordinate] = field(default_factory=list)
    text: Optional[str] = None
    keys: Optional[List[str]] = None
    scroll_direction: Optional[str] = None  # "up", "down", "left", "right"
    scroll_count: Optional[int] = None
    wait_seconds: Optional[float] = None
    thought: Optional[str] = None
    element_info: Optional[str] = None

    def to_ui_tars_format(self) -> str:
        """
        转换为 UI-TARS 格式的动作字符串

        格式示例：
        - click(start_box='(100,200)')
        - type(text='hello')
        - hotkey(key1='ctrl',key2='c')
        - scroll(start_box='(100,200)', direction='down')
        """
        if self.action_type == ActionType.CLICK:
            coord = self.coordinates[0]
            return f"click(start_box='{coord.to_string()}')"

        elif self.action_type == ActionType.DOUBLE_CLICK:
            coord = self.coordinates[0]
            return f"double_click(start_box='{coord.to_string()}')"

        elif self.action_type == ActionType.RIGHT_CLICK:
            coord = self.coordinates[0]
            return f"right_click(start_box='{coord.to_string()}')"

        elif self.action_type == ActionType.DRAG:
            start = self.coordinates[0]
            end = self.coordinates[1]
            return f"drag(start_box='{start.to_string()}', end_box='{end.to_string()}')"

        elif self.action_type == ActionType.HOVER:
            coord = self.coordinates[0]
            return f"hover(start_box='{coord.to_string()}')"

        elif self.action_type == ActionType.SCROLL:
            coord = self.coordinates[0]
            direction = self.scroll_direction or "down"
            count = self.scroll_count or 1
            return f"scroll(start_box='{coord.to_string()}', direction='{direction}', count={count})"

        elif self.action_type == ActionType.TYPE:
            return f"type(text='{self.text}')"

        elif self.action_type == ActionType.HOTKEY:
            keys_str = ",".join([f"key{i+1}='{k}'" for i, k in enumerate(self.keys or [])])
            return f"hotkey({keys_str})"

        elif self.action_type == ActionType.PRESS:
            return f"press(key='{self.keys[0] if self.keys else ''}')"

        elif self.action_type == ActionType.WAIT:
            return f"wait(seconds={self.wait_seconds or 1})"

        elif self.action_type == ActionType.FINISHED:
            return "finished()"

        elif self.action_type == ActionType.CALL_USER:
            return "call_user()"

        return f"unknown_action(type='{self.action_type.value}')"

    def to_cogagent_format(self) -> str:
        """
        转换为 CogAgent 格式的动作字符串

        CogAgent 使用 bbox 格式：[[left, top, right, bottom]]
        """
        if self.action_type == ActionType.CLICK:
            coord = self.coordinates[0]
            # CogAgent 使用 1000 范围，但输出格式不同
            return f"CLICK(box=[[{coord.x-5},{coord.y-5},{coord.x+5},{coord.y+5}]], element_info='{self.element_info or ''}')"

        elif self.action_type == ActionType.TYPE:
            return f"TYPE(box=[[0,0,1000,1000]], text='{self.text}', element_info='')"

        elif self.action_type == ActionType.SCROLL:
            coord = self.coordinates[0]
            direction = self.scroll_direction or "down"
            if direction == "down":
                return f"SCROLL_DOWN(box=[[{coord.x},{coord.y},{coord.x+100},{coord.y+100}]], step_count={self.scroll_count or 5}, element_info='[None]')"
            else:
                return f"SCROLL_UP(box=[[{coord.x},{coord.y},{coord.x+100},{coord.y+100}]], step_count={self.scroll_count or 5}, element_info='[None]')"

        # 其他类型类似处理...
        return f"UNKNOWN(type='{self.action_type.value}')"

    def to_pyautogui_code(self, width: int, height: int) -> str:
        """
        转换为 PyAutoGUI 可执行的 Python 代码

        Args:
            width: 屏幕宽度
            height: 屏幕高度

        Returns:
            可执行的 Python 代码字符串
        """
        import pyautogui

        if self.action_type == ActionType.CLICK:
            x, y = self.coordinates[0].to_pixel(width, height)
            return f"pyautogui.click({x}, {y})"

        elif self.action_type == ActionType.DOUBLE_CLICK:
            x, y = self.coordinates[0].to_pixel(width, height)
            return f"pyautogui.doubleClick({x}, {y})"

        elif self.action_type == ActionType.RIGHT_CLICK:
            x, y = self.coordinates[0].to_pixel(width, height)
            return f"pyautogui.rightClick({x}, {y})"

        elif self.action_type == ActionType.DRAG:
            x1, y1 = self.coordinates[0].to_pixel(width, height)
            x2, y2 = self.coordinates[1].to_pixel(width, height)
            return f"pyautogui.drag({x2-x1}, {y2-y1}, start={x1},{y1})"

        elif self.action_type == ActionType.SCROLL:
            x, y = self.coordinates[0].to_pixel(width, height)
            direction = self.scroll_direction or "down"
            count = self.scroll_count or 1
            scroll_amount = count * 100 if direction == "down" else -count * 100
            return f"pyautogui.scroll({scroll_amount}, {x}, {y})"

        elif self.action_type == ActionType.TYPE:
            return f"pyautogui.typewrite('{self.text}')"

        elif self.action_type == ActionType.HOTKEY:
            keys_str = ",".join([f"'{k}'" for k in (self.keys or [])])
            return f"pyautogui.hotkey({keys_str})"

        elif self.action_type == ActionType.PRESS:
            return f"pyautogui.press('{self.keys[0] if self.keys else ''}')"

        elif self.action_type == ActionType.WAIT:
            return f"import time; time.sleep({self.wait_seconds or 1})"

        elif self.action_type == ActionType.FINISHED:
            return "# 任务完成"

        return f"# 未知动作: {self.action_type.value}"

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        result = {
            "action_type": self.action_type.value,
            "coordinates": [c.to_dict() for c in self.coordinates],
        }
        if self.text:
            result["text"] = self.text
        if self.keys:
            result["keys"] = self.keys
        if self.scroll_direction:
            result["scroll_direction"] = self.scroll_direction
        if self.scroll_count:
            result["scroll_count"] = self.scroll_count
        if self.wait_seconds:
            result["wait_seconds"] = self.wait_seconds
        if self.thought:
            result["thought"] = self.thought
        if self.element_info:
            result["element_info"] = self.element_info
        return result


class ActionSpace:
    """
    动作空间管理类

    定义所有可用的动作类型，并提供动作创建和解析功能。
    """

    # 桌面端支持的动作
    DESKTOP_ACTIONS = [
        ActionType.CLICK,
        ActionType.DOUBLE_CLICK,
        ActionType.RIGHT_CLICK,
        ActionType.DRAG,
        ActionType.HOVER,
        ActionType.SCROLL,
        ActionType.HOTKEY,
        ActionType.TYPE,
        ActionType.PRESS,
        ActionType.WAIT,
        ActionType.FINISHED,
        ActionType.CALL_USER,
    ]

    # 移动端支持的动作
    MOBILE_ACTIONS = [
        ActionType.CLICK,
        ActionType.DOUBLE_CLICK,
        ActionType.DRAG,
        ActionType.SCROLL,
        ActionType.TYPE,
        ActionType.WAIT,
        ActionType.FINISHED,
        ActionType.CALL_USER,
    ]

    @classmethod
    def create_click(cls, x: int, y: int, element_info: str = "") -> Action:
        """创建点击动作"""
        return Action(
            action_type=ActionType.CLICK,
            coordinates=[Coordinate(x, y)],
            element_info=element_info
        )

    @classmethod
    def create_double_click(cls, x: int, y: int, element_info: str = "") -> Action:
        """创建双击动作"""
        return Action(
            action_type=ActionType.DOUBLE_CLICK,
            coordinates=[Coordinate(x, y)],
            element_info=element_info
        )

    @classmethod
    def create_drag(cls, x1: int, y1: int, x2: int, y2: int, element_info: str = "") -> Action:
        """创建拖拽动作"""
        return Action(
            action_type=ActionType.DRAG,
            coordinates=[Coordinate(x1, y1), Coordinate(x2, y2)],
            element_info=element_info
        )

    @classmethod
    def create_type(cls, text: str) -> Action:
        """创建文本输入动作"""
        return Action(
            action_type=ActionType.TYPE,
            text=text
        )

    @classmethod
    def create_hotkey(cls, keys: List[str]) -> Action:
        """创建组合键动作"""
        return Action(
            action_type=ActionType.HOTKEY,
            keys=keys
        )

    @classmethod
    def create_scroll(cls, x: int, y: int, direction: str = "down", count: int = 1) -> Action:
        """创建滚动动作"""
        return Action(
            action_type=ActionType.SCROLL,
            coordinates=[Coordinate(x, y)],
            scroll_direction=direction,
            scroll_count=count
        )

    @classmethod
    def create_wait(cls, seconds: float = 1.0) -> Action:
        """创建等待动作"""
        return Action(
            action_type=ActionType.WAIT,
            wait_seconds=seconds
        )

    @classmethod
    def create_finished(cls) -> Action:
        """创建任务完成动作"""
        return Action(
            action_type=ActionType.FINISHED
        )

    @classmethod
    def parse_from_string(cls, action_str: str) -> Action:
        """
        从字符串解析动作

        支持解析 UI-TARS 格式的动作字符串。

        Args:
            action_str: 动作字符串，如 "click(start_box='(100,200)')"

        Returns:
            Action: 解析后的动作对象
        """
        # 基础解析逻辑
        action_str = action_str.strip()

        # 匹配动作类型
        if action_str.startswith("click"):
            # 提取坐标
            import re
            match = re.search(r"\((\d+),(\d+)\)", action_str)
            if match:
                x, y = int(match.group(1)), int(match.group(2))
                return cls.create_click(x, y)

        elif action_str.startswith("double_click"):
            import re
            match = re.search(r"\((\d+),(\d+)\)", action_str)
            if match:
                x, y = int(match.group(1)), int(match.group(2))
                return cls.create_double_click(x, y)

        elif action_str.startswith("drag"):
            import re
            match = re.search(r"\((\d+),(\d+)\).*\((\d+),(\d+)\)", action_str)
            if match:
                x1, y1, x2, y2 = map(int, match.groups())
                return cls.create_drag(x1, y1, x2, y2)

        elif action_str.startswith("type"):
            import re
            # UI-TARS uses content='...', our prompt says text='...'
            match = re.search(r"(?:text|content)='([^']*)'", action_str)
            if not match:
                match = re.search(r'(?:text|content)="([^"]*)"', action_str)
            if match:
                return cls.create_type(match.group(1))

        elif action_str.startswith("hotkey"):
            import re
            keys = re.findall(r"key\d*='([^']*)'", action_str)
            if not keys:
                # Also try key="value" format
                keys = re.findall(r'key\d*="([^"]*)"', action_str)
            if keys:
                return cls.create_hotkey(keys)

        elif action_str.startswith("scroll"):
            import re
            coord_match = re.search(r"\((\d+),(\d+)\)", action_str)
            dir_match = re.search(r"direction='(\w+)'", action_str)
            count_match = re.search(r"count=(\d+)", action_str)
            if coord_match:
                x, y = int(coord_match.group(1)), int(coord_match.group(2))
                direction = dir_match.group(1) if dir_match else "down"
                count = int(count_match.group(1)) if count_match else 1
                return cls.create_scroll(x, y, direction, count)

        elif action_str.startswith("wait"):
            import re
            match = re.search(r"seconds=(\d+\.?\d*)", action_str)
            seconds = float(match.group(1)) if match else 1.0
            return cls.create_wait(seconds)

        elif action_str.startswith("finished"):
            return cls.create_finished()

        # 默认返回等待动作
        return cls.create_wait()

    @classmethod
    def parse_from_showui_dict(cls, output_str: str) -> Action:
        """Parse ShowUI-2B dict output format.

        Format: {'action': 'CLICK', 'value': None, 'position': [0.45, 0.22]}
        Coordinates in [0, 1] range, converted to [0, 1000].
        """
        import ast
        output_str = output_str.strip()

        # Extract dict from response (may have markdown or extra text)
        # Find the first '{' and last '}'
        start = output_str.find('{')
        end = output_str.rfind('}')
        if start == -1 or end == -1:
            return cls.create_wait()

        try:
            # Replace single quotes with double for JSON compat, but ast handles both
            d = ast.literal_eval(output_str[start:end+1])
        except (ValueError, SyntaxError):
            return cls.create_wait()

        action_type = d.get('action', '').upper()
        value = d.get('value')
        position = d.get('position')

        # Convert [0,1] coordinates to [0,1000]
        def to_norm(coord):
            if coord is None:
                return None
            return int(float(coord) * 1000)

        if action_type == 'CLICK':
            if position and len(position) == 2:
                return cls.create_click(to_norm(position[0]), to_norm(position[1]))
            return cls.create_click(500, 500)

        elif action_type == 'DOUBLE_CLICK':
            if position and len(position) == 2:
                return cls.create_double_click(to_norm(position[0]), to_norm(position[1]))
            return cls.create_double_click(500, 500)

        elif action_type == 'RIGHT_CLICK':
            if position and len(position) == 2:
                x, y = to_norm(position[0]), to_norm(position[1])
                return Action(action_type=ActionType.RIGHT_CLICK, coordinates=[Coordinate(x, y)])
            return Action(action_type=ActionType.RIGHT_CLICK, coordinates=[Coordinate(500, 500)])

        elif action_type == 'INPUT':
            return cls.create_type(str(value or ''))

        elif action_type == 'HOTKEY':
            keys = str(value).split('+') if value else []
            return cls.create_hotkey(keys)

        elif action_type == 'PRESS':
            return Action(action_type=ActionType.PRESS,
                         keys=[str(value)] if value else [])

        elif action_type == 'SCROLL':
            x, y = 500, 500
            if position and len(position) == 2:
                x, y = to_norm(position[0]), to_norm(position[1])
            direction = str(value or 'down')
            return cls.create_scroll(x, y, direction)

        elif action_type == 'DRAG':
            if position and len(position) == 2 and isinstance(position[0], list):
                x1, y1 = to_norm(position[0][0]), to_norm(position[0][1])
                x2, y2 = to_norm(position[1][0]), to_norm(position[1][1])
                return cls.create_drag(x1, y1, x2, y2)
            return cls.create_wait()

        elif action_type == 'WAIT':
            seconds = float(value) if value else 1.0
            return cls.create_wait(seconds)

        elif action_type == 'ANSWER':
            return cls.create_finished()

        return cls.create_wait()

    @classmethod
    def parse_action(cls, output_str: str, model_name: str = "ui-tars-1.5-7b") -> Action:
        """Parse action from model output, auto-detecting format.

        Args:
            output_str: Raw model output string
            model_name: Model identifier

        Returns:
            Parsed Action object
        """
        if 'showui' in model_name.lower() or output_str.strip().startswith('{'):
            return cls.parse_from_showui_dict(output_str)
        return cls.parse_from_string(output_str)


# 导出所有类
__all__ = ["ActionType", "Coordinate", "Action", "ActionSpace"]