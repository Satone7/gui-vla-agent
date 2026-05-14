"""
性能基准测试脚本

测试不同模型的推理性能和资源消耗。
"""

import argparse
import logging
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui_vla.model_loader import ModelLoader
from gui_vla.utils.rocm_compat import estimate_memory_usage, check_memory_available

logging.basicConfig(level=logging.INFO)


def benchmark_inference(model_name: str, iterations: int = 10):
    """
    基准测试模型推理性能
    """
    loader = ModelLoader()
    model_config = loader.get_model_info(model_name)

    print("=" * 60)
    print(f"基准测试: {model_config.get('name', model_name)}")
    print("=" * 60)

    # 显存估算
    required_memory = estimate_memory_usage(model_config.get("size", "7B"), "bf16")
    print(f"\n预估显存需求: {required_memory} GB")

    # 检查显存是否足够
    if not check_memory_available(required_memory):
        print("警告: 显存可能不足")

    print(f"\n模型信息:")
    for key, value in model_config.items():
        print(f"  {key}: {value}")

    # 加载时间测试
    print(f"\n加载时间测试:")
    start_time = time.time()
    try:
        model = loader.load_model(model_name)
        load_time = time.time() - start_time
        print(f"  加载时间: {load_time:.2f} 秒")
    except Exception as e:
        print(f"  加载失败: {e}")
        return None

    # 推理时间测试
    print(f"\n推理时间测试 ({iterations} 次):")

    inference_times = []
    for i in range(iterations):
        start_time = time.time()

        # 模拟推理（实际需要输入数据）
        # outputs = model.generate(...)

        inference_time = time.time() - start_time
        inference_times.append(inference_time)
        print(f"  第 {i+1} 次: {inference_time:.2f} 秒")

    avg_time = sum(inference_times) / len(inference_times)
    print(f"\n平均推理时间: {avg_time:.2f} 秒")

    # 清理
    loader.unload_model()

    return {
        "load_time": load_time,
        "avg_inference_time": avg_time,
        "total_iterations": iterations,
    }


def compare_models(models: list):
    """
    比较多个模型的性能
    """
    print("=" * 60)
    print("模型性能对比")
    print("=" * 60)

    results = {}
    for model in models:
        try:
            result = benchmark_inference(model, iterations=3)
            if result:
                results[model] = result
        except Exception as e:
            print(f"模型 {model} 测试失败: {e}")

    if results:
        print("\n" + "=" * 60)
        print("对比结果汇总")
        print("=" * 60)
        print(f"\n{'模型':<20} {'加载时间':<12} {'平均推理时间':<12}")
        print("-" * 44)
        for model, result in results.items():
            print(f"{model:<20} {result['load_time']:.2f}s{'':<8} {result['avg_inference_time']:.2f}s")


def main():
    parser = argparse.ArgumentParser(description="GUI-VLA-Agent 基准测试")

    parser.add_argument("--model", type=str, default="showui-2b", help="测试模型")
    parser.add_argument("--iterations", type=int, default=10, help="推理测试次数")
    parser.add_argument("--compare", action="store_true", help="比较多个模型")
    parser.add_argument("--models", type=str, nargs="+",
                        default=["showui-2b", "ui-tars-1.5-7b"],
                        help="要比较的模型列表")

    args = parser.parse_args()

    if args.compare:
        compare_models(args.models)
    else:
        benchmark_inference(args.model, args.iterations)


if __name__ == "__main__":
    main()