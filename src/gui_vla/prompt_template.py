"""
Prompt 模板模块

定义 GUI Agent 的提示词模板，支持 Thought → Action 格式。
参考 UI-TARS 和 OpenVLA 的设计思路。
"""

from enum import Enum
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field


class PromptType(Enum):
    """提示词类型"""
    COMPUTER_USE = "computer_use"

    # UI-TARS specific prompt for Windows desktop tasks
    UITARS_WINDOWS = "uitars_windows"    # 桌面端（Windows/Linux/Mac）
    MOBILE_USE = "mobile_use"        # 移动端（Android/iOS）
    GROUNDING = "grounding"          # 仅定位，无思考过程
    NAVIGATION = "navigation"        # 网页导航
    SHOWUI_DESKTOP = "showui_desktop"  # ShowUI-2B 桌面端


class PromptTemplate:
    """
    提示词模板类

    提供不同场景下的提示词模板，支持 Thought → Action 格式。
    """

    # 系统提示词 - 桌面端
    SYSTEM_PROMPT_DESKTOP = """你是一个专业的 GUI 操作助手，能够根据用户的指令在电脑屏幕上执行操作。

你可以执行以下操作：
- click(x,y): 在坐标 (x,y) 处单击鼠标
- double_click(x,y): 在坐标 (x,y) 处双击鼠标
- right_click(x,y): 在坐标 (x,y) 处右键点击
- drag(x1,y1,x2,y2): 从 (x1,y1) 拖拽到 (x2,y2)
- hover(x,y): 在坐标 (x,y) 处悬停鼠标
- scroll(x,y,direction,count): 在坐标 (x,y) 处滚动，direction 可为 up/down，count 为滚动次数
- hotkey(key1,key2,...): 执行组合键，如 hotkey(ctrl,c)
- type(text): 输入文本内容
- press(key): 按下单个按键
- wait(seconds): 等待指定秒数
- finished(): 任务完成
- call_user(): 需要用户介入时调用

坐标使用 [0,1000] 归一化范围，与屏幕分辨率无关。
例如：(500,500) 表示屏幕中心位置。

请先思考（Thought）当前状态和下一步操作，然后执行动作（Action）。
"""

    # 系统提示词 - 移动端
    SYSTEM_PROMPT_MOBILE = """你是一个专业的移动设备操作助手，能够根据用户的指令在手机屏幕上执行操作。

你可以执行以下操作：
- click(x,y): 在坐标 (x,y) 处点击
- double_click(x,y): 在坐标 (x,y) 处双击
- long_press(x,y): 在坐标 (x,y) 处长按
- drag(x1,y1,x2,y2): 从 (x1,y1) 拖拽到 (x2,y2)
- scroll(x,y,direction,count): 滚动操作
- type(text): 输入文本
- press_home(): 按下 Home 键
- press_back(): 按下返回键
- open_app(app_name): 打开指定应用
- wait(seconds): 等待
- finished(): 任务完成
- call_user(): 需要用户介入

坐标使用 [0,1000] 归一化范围。
"""

    # ShowUI 桌面端动作空间
    SHOWUI_ACTION_SPACE_DESKTOP = """
1. `CLICK`: Click on an element, value is not applicable and the position [x,y] is required.
2. `DOUBLE_CLICK`: Double click on an element, value is not applicable and the position [x,y] is required.
3. `RIGHT_CLICK`: Right click on an element, value is not applicable and the position [x,y] is required.
4. `INPUT`: Type a string into an element, value is a string to type and the position [x,y] is required.
5. `HOTKEY`: Press a key combination, value is the keys joined by '+' (e.g. 'ctrl+c'), and the position is not applicable.
6. `PRESS`: Press a single key, value is the key name, and the position is not applicable.
7. `SCROLL`: Scroll the screen at a position, value is the direction (up/down) and the position [x,y] is required.
8. `WAIT`: Wait for some seconds, value is the seconds, and the position is not applicable.
9. `DRAG`: Drag from one position to another, value is not applicable and position [[x1,y1], [x2,y2]] is required.
10. `ANSWER`: Task complete, value is the answer and the position is not applicable.
"""

    SHOWUI_SYSTEM_PROMPT = """You are an assistant trained to navigate the Windows desktop screen.
Given a task instruction, a screen observation, and an action history sequence,
output the next action and wait for the next observation.

Format the action as a dictionary with the following keys:
{'action': 'ACTION_TYPE', 'value': 'element', 'position': [x,y]}

If value or position is not applicable, set it as `None`.
Position represents the relative coordinates on the screenshot, scaled to a range of 0-1.
Output ONLY the action dictionary, no other text.
"""

    # 系统提示词 - 仅定位
    SYSTEM_PROMPT_GROUNDING = """你是一个屏幕元素定位助手。

根据用户指令，在屏幕截图上定位目标元素的位置。
输出格式为坐标点 (x,y)，使用 [0,1000] 归一化范围。

不需要思考过程，直接输出坐标。
"""

    # 系统提示词 - 网页导航
    SYSTEM_PROMPT_WEB = """你是一个网页导航助手，帮助用户在浏览器中完成任务。

支持的操作：
- click(x,y): 点击网页元素
- type(text): 在输入框中输入文本
- scroll(direction): 滚动网页
- goto(url): 访问指定网址
- back(): 返回上一页
- wait(seconds): 等待页面加载

请分析当前网页状态，思考下一步操作。
"""

    @classmethod
    def get_system_prompt(cls, prompt_type: PromptType) -> str:
        """
        根据类型获取系统提示词

        Args:
            prompt_type: 提示词类型

        Returns:
            系统提示词字符串
        """
        prompts = {
            PromptType.COMPUTER_USE: cls.SYSTEM_PROMPT_DESKTOP,
            PromptType.MOBILE_USE: cls.SYSTEM_PROMPT_MOBILE,
            PromptType.GROUNDING: cls.SYSTEM_PROMPT_GROUNDING,
            PromptType.NAVIGATION: cls.SYSTEM_PROMPT_WEB,
            PromptType.SHOWUI_DESKTOP: cls.SHOWUI_SYSTEM_PROMPT,
        }
        return prompts.get(prompt_type, cls.SYSTEM_PROMPT_DESKTOP)

    @classmethod
    def build_prompt_with_history(
        cls,
        task: str,
        history: List[Tuple[str, str]],
        prompt_type: PromptType = PromptType.COMPUTER_USE,
        platform: str = "WIN",
        include_thought: bool = True
    ) -> str:
        """
        构建包含历史记录的完整提示词

        Args:
            task: 用户任务描述
            history: 历史动作列表，每个元素为 (thought, action) 元组
            prompt_type: 提示词类型
            platform: 平台标识 (WIN/Mac/Mobile)
            include_thought: 是否包含思考过程

        Returns:
            完整的提示词字符串
        """
        system_prompt = cls.get_system_prompt(prompt_type)

        # 构建历史部分
        history_str = "\n历史步骤：\n"
        if history:
            for i, (thought, action) in enumerate(history):
                if include_thought and thought:
                    history_str += f"{i}. 思考: {thought}\n   动作: {action}\n"
                else:
                    history_str += f"{i}. {action}\n"
        else:
            history_str += "无历史记录\n"

        # 构建平台信息
        platform_str = f"(平台: {platform})\n"

        # 构建格式要求
        format_str = "(请以 Thought → Action 格式回答)\n" if include_thought else "(请直接输出动作)\n"

        # 组合完整提示词
        full_prompt = f"""{system_prompt}

当前任务: {task}
{history_str}
{platform_str}
{format_str}
"""
        return full_prompt

    @classmethod
    def build_showui_prompt(
        cls,
        task: str,
        history: List[Tuple[str, str]] = None,
        platform: str = "WIN",
    ) -> str:
        """Build ShowUI-specific prompt with action space and dict format."""
        action_space = cls.SHOWUI_ACTION_SPACE_DESKTOP
        system = cls.SHOWUI_SYSTEM_PROMPT

        history_str = ""
        if history:
            for i, (thought, action_str) in enumerate(history):
                history_str += f"\nStep {i}: {action_str}"

        return f"""{system}
Here is the action space:
{action_space}

Task: {task}
{history_str}
"""

    @classmethod
    def build_single_step_prompt(
        cls,
        task: str,
        screenshot_description: Optional[str] = None,
        prompt_type: PromptType = PromptType.COMPUTER_USE
    ) -> str:
        """
        构建单步任务的提示词

        Args:
            task: 任务描述
            screenshot_description: 截图描述（可选）
            prompt_type: 提示词类型

        Returns:
            提示词字符串
        """
        system_prompt = cls.get_system_prompt(prompt_type)

        prompt = f"""{system_prompt}

任务: {task}
"""
        if screenshot_description:
            prompt += f"\n当前屏幕状态: {screenshot_description}\n"

        prompt += "\n请分析屏幕并执行操作。"

        return prompt

    @classmethod
    def format_response(cls, thought: str, action: str) -> str:
        """
        格式化模型响应

        Args:
            thought: 思考过程
            action: 动作指令

        Returns:
            格式化的响应字符串
        """
        return f"""Thought: {thought}
Action: {action}"""

    @classmethod
    def parse_response(cls, response: str) -> Tuple[str, str]:
        """
        解析模型响应

        Args:
            response: 模型响应字符串

        Returns:
            (thought, action) 元组
        """
        thought = ""
        action = ""

        # 尝试解析 Thought 和 Action
        if "Thought:" in response:
            thought_start = response.find("Thought:") + len("Thought:")
            if "Action:" in response:
                thought_end = response.find("Action:")
                thought = response[thought_start:thought_end].strip()
                action = response[thought_end + len("Action:"):].strip()
            else:
                thought = response[thought_start:].strip()

        elif "Action:" in response:
            action_start = response.find("Action:") + len("Action:")
            action = response[action_start:].strip()

        else:
            # 无格式化输出，直接作为动作
            action = response.strip()

        return thought, action


@dataclass
class ConversationHistory:
    """
    多轮对话历史记录

    用于跟踪 GUI Agent 的操作历史。
    """
    task: str
    steps: List[Dict] = field(default_factory=list)

    def add_step(self, thought: str, action: str, screenshot_path: Optional[str] = None):
        """添加一步操作记录"""
        self.steps.append({
            "thought": thought,
            "action": action,
            "screenshot": screenshot_path,
            "step_number": len(self.steps)
        })

    def to_prompt_history(self) -> List[Tuple[str, str]]:
        """转换为提示词历史格式"""
        return [(step["thought"], step["action"]) for step in self.steps]

    def get_last_step(self) -> Optional[Dict]:
        """获取最后一步"""
        return self.steps[-1] if self.steps else None

    def clear(self):
        """清空历史"""
        self.steps = []


__all__ = ["PromptType", "PromptTemplate", "ConversationHistory"]