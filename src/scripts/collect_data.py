"""
数据收集脚本

收集 GUI 操作轨迹数据用于微调。
"""

import argparse
import time
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui_vla.utils import ImageProcessor, capture_sequence
from agents import ScreenObserver

import logging
logging.basicConfig(level=logging.INFO)


def collect_task_data(task_name: str, output_dir: str, count: int, interval: float):
    """
    收集任务执行轨迹数据
    """
    output_path = os.path.join(output_dir, task_name)
    os.makedirs(output_path, exist_ok=True)

    print("=" * 60)
    print(f"数据收集: {task_name}")
    print("=" * 60)
    print(f"输出目录: {output_path}")
    print(f"截图数量: {count}")
    print(f"截图间隔: {interval} 秒")

    print("\n开始收集...")
    print("请在浏览器中执行任务操作")
    print("按 Ctrl+C 停止收集")

    try:
        screenshots = capture_sequence(output_path, interval, count, "step")

        print(f"\n收集完成，共 {len(screenshots)} 张截图")

        # 创建元数据文件
        metadata = {
            "task_name": task_name,
            "output_dir": output_path,
            "screenshot_count": len(screenshots),
            "interval": interval,
            "screenshots": screenshots,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

        metadata_path = os.path.join(output_path, "metadata.json")
        with open(metadata_path, "w") as f:
            json.dump(metadata, f, indent=2)

        print(f"元数据已保存: {metadata_path}")

    except KeyboardInterrupt:
        print("\n收集已停止")


def interactive_collect():
    """
    交互式数据收集
    """
    print("=" * 60)
    print("交互式数据收集模式")
    print("=" * 60)

    task_name = input("任务名称: ")
    output_dir = input("输出目录 [data/training]: ") or "data/training"
    count = int(input("截图数量 [50]: ") or "50")
    interval = float(input("截图间隔 [0.5]: ") or "0.5")

    collect_task_data(task_name, output_dir, count, interval)


def main():
    parser = argparse.ArgumentParser(description="GUI-VLA-Agent 数据收集")

    parser.add_argument("--task", type=str, required=True, help="任务名称")
    parser.add_argument("--output", type=str, default="data/training", help="输出目录")
    parser.add_argument("--count", type=int, default=50, help="截图数量")
    parser.add_argument("--interval", type=float, default=0.5, help="截图间隔（秒）")
    parser.add_argument("--interactive", action="store_true", help="交互式模式")

    args = parser.parse_args()

    if args.interactive:
        interactive_collect()
    else:
        collect_task_data(args.task, args.output, args.count, args.interval)


if __name__ == "__main__":
    main()