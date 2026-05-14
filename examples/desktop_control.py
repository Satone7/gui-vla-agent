"""
桌面控制示例

展示如何使用 GUI-VLA-Agent 进行桌面自动化操作。
"""

import os
import sys
import time
import logging

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents import ScreenObserver
from gui_vla.utils import ImageProcessor

logging.basicConfig(level=logging.INFO)


def capture_and_analyze():
    """
    截图捕获和分析示例
    """
    print("=" * 60)
    print("截图捕获和分析示例")
    print("=" * 60)

    # 创建观察器
    observer = ScreenObserver(screenshot_dir="data/demo")

    # 捕获截图
    print("\n1. 捕获屏幕截图...")
    screenshot_path = observer.capture()
    print(f"截图已保存: {screenshot_path}")

    # 获取屏幕信息
    print("\n2. 屏幕信息:")
    screen_info = observer.get_screen_info()
    print(f"  分辨率: {screen_info['resolution']}")
    print(f"  鼠标位置: {screen_info['mouse_position']}")

    # 检测屏幕变化
    print("\n3. 检测屏幕变化...")
    time.sleep(1)  # 等待 1 秒
    has_changed = observer.detect_screen_change(threshold=0.01)
    print(f"  屏幕是否变化: {has_changed}")


def simulate_gui_task():
    """
    模拟 GUI 任务执行流程
    """
    print("\n" + "=" * 60)
    print("模拟 GUI 任务执行流程")
    print("=" * 60)

    # 模拟任务步骤
    task_steps = [
        {
            "thought": "需要点击浏览器的地址栏",
            "action": "click(start_box='(500,100)')"
        },
        {
            "thought": "在地址栏输入搜索内容",
            "action": "type(text='Python GUI automation')"
        },
        {
            "thought": "按回车键执行搜索",
            "action": "press(key='enter')"
        },
        {
            "thought": "等待搜索结果加载",
            "action": "wait(seconds=2)"
        },
        {
            "thought": "任务完成",
            "action": "finished()"
        }
    ]

    print("\n模拟任务: 在浏览器中搜索 'Python GUI automation'")
    print("-" * 40)

    for i, step in enumerate(task_steps):
        print(f"\n步骤 {i}:")
        print(f"  思考: {step['thought']}")
        print(f"  动作: {step['action']}")

        # 这里可以添加实际的执行逻辑
        # time.sleep(0.5)  # 模拟执行延迟

    print("\n" + "-" * 40)
    print("模拟任务完成！")


def demonstrate_action_conversion():
    """
    动作转换示例
    """
    print("\n" + "=" * 60)
    print("动作转换示例")
    print("=" * 60)

    from gui_vla import ActionSpace, Coordinate

    action_space = ActionSpace()

    # 示例 1: 点击转换
    print("\n1. 点击动作转换:")
    click = action_space.create_click(500, 500)
    print(f"  UI-TARS 格式: {click.to_ui_tars_format()}")
    print(f"  CogAgent 格式: {click.to_cogagent_format()}")
    print(f"  PyAutoGUI 代码 (1920x1080): {click.to_pyautogui_code(1920, 1080)}")

    # 示例 2: 拖拽转换
    print("\n2. 拖拽动作转换:")
    drag = action_space.create_drag(100, 200, 500, 600)
    print(f"  UI-TARS 格式: {drag.to_ui_tars_format()}")
    print(f"  PyAutoGUI 代码: {drag.to_pyautogui_code(1920, 1080)}")

    # 示例 3: 坐标转换
    print("\n3. 不同分辨率下的坐标转换:")
    coord = Coordinate(500, 500)

    resolutions = [(1920, 1080), (2560, 1440), (1366, 768)]
    for width, height in resolutions:
        x, y = coord.to_pixel(width, height)
        print(f"  {width}x{height}: 像素坐标 ({x}, {y})")


def main():
    """桌面控制示例主函数"""

    print("\n" + "=" * 60)
    print("GUI-VLA-Agent 桌面控制示例")
    print("=" * 60 + "\n")

    # 运行各个示例
    try:
        capture_and_analyze()
    except Exception as e:
        print(f"截图示例失败（可能缺少依赖）: {e}")

    simulate_gui_task()
    demonstrate_action_conversion()

    print("\n" + "=" * 60)
    print("提示: 完整的桌面控制需要安装模型")
    print("请参考 README.md 的部署指南")
    print("=" * 60)


if __name__ == "__main__":
    main()