"""
移动端控制示例

展示如何使用 GUI-VLA-Agent 进行移动端（Android）自动化操作。
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui_vla import ActionSpace
from gui_vla.prompt_template import PromptTemplate, PromptType


def main():
    """移动端控制示例"""

    print("=" * 60)
    print("GUI-VLA-Agent 移动端控制示例")
    print("=" * 60)

    # 1. 移动端 Prompt 模板
    print("\n1. 移动端系统提示词:")
    mobile_prompt = PromptTemplate.get_system_prompt(PromptType.MOBILE_USE)
    print("-" * 40)
    print(mobile_prompt[:500] + "...")

    # 2. 移动端动作空间
    print("\n2. 移动端支持的动作:")
    print(f"  {ActionSpace.MOBILE_ACTIONS}")

    # 3. 移动端任务示例
    print("\n3. 移动端任务示例:")

    mobile_tasks = [
        {
            "task": "打开微信并发送消息",
            "steps": [
                {"thought": "点击微信图标打开应用", "action": "open_app(app_name='微信')"},
                {"thought": "点击联系人", "action": "click(start_box='(200,300)')"},
                {"thought": "输入消息内容", "action": "type(text='你好')"},
                {"thought": "点击发送按钮", "action": "click(start_box='(900,500)')"},
                {"thought": "任务完成", "action": "finished()"},
            ]
        },
        {
            "task": "在抖音中搜索视频",
            "steps": [
                {"thought": "点击搜索按钮", "action": "click(start_box='(900,50)')"},
                {"thought": "输入搜索关键词", "action": "type(text='AI教程')"},
                {"thought": "点击搜索结果", "action": "click(start_box='(500,200)')"},
                {"thought": "任务完成", "action": "finished()"},
            ]
        }
    ]

    for task in mobile_tasks:
        print(f"\n任务: {task['task']}")
        print("-" * 40)
        for i, step in enumerate(task['steps']):
            print(f"  步骤 {i}: {step['thought']}")
            print(f"    动作: {step['action']}")

    # 4. 构建移动端 Prompt
    print("\n4. 构建移动端任务 Prompt:")
    prompt = PromptTemplate.build_prompt_with_history(
        task="在微信中发送消息给朋友",
        history=[],
        prompt_type=PromptType.MOBILE_USE,
        platform="Mobile"
    )
    print("-" * 40)
    print(prompt[:400] + "...")

    # 5. 移动端与桌面端差异
    print("\n5. 移动端与桌面端的主要差异:")
    print("-" * 40)
    print("  动作空间差异:")
    print("    移动端: open_app, long_press, press_home, press_back")
    print("    桌面端: hotkey, right_click, hover")
    print()
    print("  平台标识:")
    print("    移动端: Mobile")
    print("    桌面端: WIN / Mac")
    print()
    print("  分辨率范围:")
    print("    移动端: 通常竖屏，高度大于宽度")
    print("    桌面端: 通常横屏，宽度大于高度")

    print("\n" + "=" * 60)
    print("提示: 移动端控制需要 Android 模拟器或 ADB 连接")
    print("请参考 README.md 的部署指南")
    print("=" * 60)


if __name__ == "__main__":
    main()