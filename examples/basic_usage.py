"""
基础使用示例

展示如何使用 GUI-VLA-Agent 进行简单的桌面自动化任务。
"""

import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui_vla import InferenceEngine, ActionSpace, Action, Coordinate
from gui_vla.prompt_template import PromptTemplate, PromptType
from gui_vla.model_loader import ModelLoader
from gui_vla.utils import ImageProcessor, CoordinateConverter


def main():
    """基础示例：模型推理和动作生成"""

    print("=" * 60)
    print("GUI-VLA-Agent 基础使用示例")
    print("=" * 60)

    # 1. 查看支持的模型
    loader = ModelLoader()
    print("\n支持的模型列表:")
    for model_name in loader.list_supported_models():
        info = loader.get_model_info(model_name)
        print(f"  - {info['name']} ({info['size']})")
        print(f"    基座模型: {info['base_vlm']}")
        print(f"    显存需求: {info['min_vram']}")
        print()

    # 2. 创建动作示例
    print("\n动作空间示例:")
    action_space = ActionSpace()

    # 创建点击动作
    click_action = action_space.create_click(500, 300, "搜索按钮")
    print(f"点击动作 (UI-TARS 格式): {click_action.to_ui_tars_format()}")

    # 创建拖拽动作
    drag_action = action_space.create_drag(100, 200, 400, 500)
    print(f"拖拽动作: {drag_action.to_ui_tars_format()}")

    # 创建文本输入动作
    type_action = action_space.create_type("Hello World")
    print(f"输入动作: {type_action.to_ui_tars_format()}")

    # 创建组合键动作
    hotkey_action = action_space.create_hotkey(["ctrl", "c"])
    print(f"组合键动作: {hotkey_action.to_ui_tars_format()}")

    # 3. 坐标转换示例
    print("\n坐标转换示例:")
    coord = Coordinate(500, 500)  # 屏幕中心

    # 转换为 1920x1080 分辨率的像素坐标
    x_pixel, y_pixel = coord.to_pixel(1920, 1080)
    print(f"归一化坐标 (500, 500) 在 1920x1080 分辨率下:")
    print(f"  像素坐标: ({x_pixel}, {y_pixel})")

    # 从像素坐标创建归一化坐标
    pixel_coord = Coordinate.from_pixel(960, 540, 1920, 1080)
    print(f"像素坐标 (960, 540) 的归一化表示:")
    print(f"  归一化坐标: ({pixel_coord.x}, {pixel_coord.y})")

    # 4. Prompt 模板示例
    print("\nPrompt 模板示例:")
    prompt = PromptTemplate.build_prompt_with_history(
        task="打开浏览器并搜索 Python 教程",
        history=[],  # 无历史记录
        prompt_type=PromptType.COMPUTER_USE,
        platform="WIN"
    )
    print("生成的系统提示词:")
    print("-" * 40)
    print(prompt[:500] + "...")  # 截断显示

    # 5. 模拟推理流程
    print("\n模拟推理流程:")
    print("-" * 40)

    # 模拟模型响应
    mock_response = "Thought: 需要先点击浏览器的搜索框，然后输入查询内容\nAction: click(start_box='(500,100)')"

    # 解析响应
    thought, action_str = PromptTemplate.parse_response(mock_response)
    print(f"思考过程: {thought}")
    print(f"动作指令: {action_str}")

    # 解析动作
    action = action_space.parse_from_string(action_str)
    print(f"解析后的动作类型: {action.action_type.value}")
    print(f"动作坐标: {action.coordinates[0].to_string()}")

    # 转换为 PyAutoGUI 代码
    pyautogui_code = action.to_pyautogui_code(1920, 1080)
    print(f"可执行的 PyAutoGUI 代码: {pyautogui_code}")

    print("\n" + "=" * 60)
    print("示例完成！")


if __name__ == "__main__":
    main()