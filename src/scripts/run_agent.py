"""
运行 Agent 脚本

提供命令行接口启动 GUI Agent。
"""

import argparse
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents import GUIAgent, ActionExecutor, ScreenObserver
from agents.backends import create_backends
from gui_vla.prompt_template import PromptType

logging.basicConfig(level=logging.INFO)


def main():
    parser = argparse.ArgumentParser(description="GUI-VLA-Agent 命令行工具")

    parser.add_argument("--model", type=str, default="showui-2b", help="模型名称")
    parser.add_argument("--model-path", type=str, default=None, help="本地模型路径")
    parser.add_argument("--task", type=str, required=True, help="任务描述")
    parser.add_argument("--platform", type=str, default="WIN", choices=["WIN", "Mac", "Mobile", "Web"])
    parser.add_argument("--max-steps", type=int, default=50, help="最大执行步数")
    parser.add_argument("--precision", type=str, default="bf16", choices=["bf16", "fp16", "int8", "int4"])
    parser.add_argument("--screenshot-dir", type=str, default="data/session", help="截图保存目录")
    parser.add_argument("--verbose", action="store_true", help="显示详细日志")

    # 后端参数
    parser.add_argument("--backend", type=str, default="local", choices=["local", "vnc"],
                        help="交互后端: 'local' (PyAutoGUI) 或 'vnc'")
    parser.add_argument("--vnc-host", type=str, default="127.0.0.1", help="VNC 主机地址")
    parser.add_argument("--vnc-port", type=int, default=5900, help="VNC 端口")

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    print("=" * 60)
    print("GUI-VLA-Agent")
    print("=" * 60)
    print(f"模型: {args.model}")
    print(f"任务: {args.task}")
    print(f"平台: {args.platform}")
    print(f"后端: {args.backend}")
    print(f"最大步数: {args.max_steps}")
    print("=" * 60)

    # 确定 Prompt 类型
    prompt_type_map = {
        "WIN": PromptType.COMPUTER_USE,
        "Mac": PromptType.COMPUTER_USE,
        "Mobile": PromptType.MOBILE_USE,
        "Web": PromptType.NAVIGATION,
    }
    prompt_type = prompt_type_map.get(args.platform, PromptType.COMPUTER_USE)

    # 创建后端
    screen_backend, action_backend = create_backends(
        backend_type=args.backend,
        host=args.vnc_host,
        port=args.vnc_port,
    )

    # 连接后端
    try:
        screen_backend.connect()
        action_backend.connect()
        if args.backend == "vnc":
            # VNC 后端：唤醒屏幕
            action_backend.wake_screen()
    except Exception as e:
        print(f"后端连接失败: {e}")
        return

    # 创建 Agent
    try:
        agent = GUIAgent(
            model_name=args.model,
            model_path=args.model_path,
            prompt_type=prompt_type,
            max_steps=args.max_steps,
            step_delay=2.0 if args.backend == "vnc" else 1.0,
            screen_backend=screen_backend,
            action_backend=action_backend,
        )

        # 执行任务
        result = agent.run_task(
            task=args.task,
            platform=args.platform,
            verbose=args.verbose
        )

        print("\n" + "=" * 60)
        print("执行结果:")
        print(f"  成功: {result['success']}")
        print(f"  总步数: {result['total_steps']}")
        print("=" * 60)

    except Exception as e:
        print(f"\n错误: {e}")
        print("\n提示: 请确保已下载模型并安装所有依赖")
        print("参考 README.md 的部署指南")

    finally:
        screen_backend.disconnect()
        action_backend.disconnect()


if __name__ == "__main__":
    main()