"""
SakuraCat 启动基准测试
记录每一步的执行时间、决策输出和 GPU 显存利用率
"""
import sys
sys.path.insert(0, "src")

import logging
import time
import json
import os
import subprocess
from pathlib import Path
from datetime import datetime

# 配置日志
LOG_DIR = Path("data/benchmarks")
LOG_DIR.mkdir(parents=True, exist_ok=True)
TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

# 文件日志 — 完整记录
log_file = LOG_DIR / f"sakuracat_benchmark_{TIMESTAMP}.log"
json_file = LOG_DIR / f"sakuracat_benchmark_{TIMESTAMP}.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("benchmark")


def get_gpu_memory():
    """获取 GPU 显存使用情况 (GB)"""
    try:
        result = subprocess.run(
            ["rocm-smi", "--showmeminfo", "vram", "--json"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            for card_id, info in data.items():
                used = info.get("VRAM Total Used Memory (B)", 0) / 1024**3
                total = info.get("VRAM Total Memory (B)", 0) / 1024**3
                return {"used_gb": round(used, 2), "total_gb": round(total, 2), "card": card_id}
    except Exception:
        pass

    # Fallback: PyTorch
    try:
        import torch
        if torch.cuda.is_available():
            allocated = torch.cuda.memory_allocated() / 1024**3
            reserved = torch.cuda.memory_reserved() / 1024**3
            total = torch.cuda.get_device_properties(0).total_memory / 1024**3
            return {"used_gb": round(reserved, 2), "total_gb": round(total, 2), "allocated_gb": round(allocated, 2), "card": "pytorch"}
    except Exception:
        pass

    return {"used_gb": -1, "total_gb": -1}


# ── 记录初始状态 ──
gpu_before = get_gpu_memory()
logger.info("=" * 60)
logger.info("SakuraCat 启动基准测试")
logger.info(f"时间戳: {TIMESTAMP}")
logger.info(f"GPU 显存 [初始]: {gpu_before}")
logger.info("=" * 60)

# ── 加载模型并测量显存 ──
logger.info("正在加载 UI-TARS-1.5-7B 模型...")
load_start = time.time()

from gui_vla import InferenceEngine
from agents.backends.vnc_backend import VNCScreenBackend, VNCActionBackend
from agents.gui_agent import ActionExecutor, ScreenObserver

engine = InferenceEngine(
    model_name="ui-tars-1.5-7b",
    prompt_type="computer_use"
)

load_time = time.time() - load_start
gpu_after_load = get_gpu_memory()
logger.info(f"模型加载耗时: {load_time:.1f}s")
logger.info(f"GPU 显存 [加载后]: {gpu_after_load}")

# ── 初始化 VNC 后端 ──
screen_backend = VNCScreenBackend(host="127.0.0.1", port=5900)
action_backend = VNCActionBackend(host="127.0.0.1", port=5900)
screen_backend.connect()
action_backend.connect()

# 获取实际分辨率
screen_size = screen_backend.get_screen_size()
logger.info(f"实际屏幕分辨率: {screen_size[0]}x{screen_size[1]}")

executor = ActionExecutor(backend=action_backend)
executor.screen_width = screen_size[0]
executor.screen_height = screen_size[1]

observer = ScreenObserver(screenshot_dir="data/benchmarks/screenshots", backend=screen_backend)

# ── 执行任务 ──
task = "Press the Windows key to open the Start menu. Type 'SakuraCat' in the search box. Click on the SakuraCat application to launch it."
logger.info(f"任务: {task}")
logger.info("-" * 60)

all_steps = []
max_steps = 10

for step_idx in range(max_steps):
    gpu_step_start = get_gpu_memory()

    # 1. 截图
    t0 = time.time()
    screenshot_path = observer.capture(f"data/benchmarks/screenshots/step_{step_idx}.png")
    screenshot_time = time.time() - t0

    # 2. 推理
    t1 = time.time()
    thought, action = engine.run_inference(
        task=task,
        image_path=screenshot_path,
        platform="WIN"
    )
    inference_time = time.time() - t1

    # 推理后 GPU
    gpu_after_infer = get_gpu_memory()

    # 3. 解析 (计时)
    t2 = time.time()
    action_str = action.to_ui_tars_format()
    parse_time = time.time() - t2

    # 4. 执行
    t3 = time.time()
    result = executor.execute(action)
    execution_time = time.time() - t3

    total_step_time = time.time() - t0

    # 记录步骤详情
    step_record = {
        "step": step_idx,
        "timestamp": datetime.now().isoformat(),
        "screenshot": screenshot_path,
        "thought": thought,
        "action_raw": action_str,
        "action_parsed": action.to_dict(),
        "execution_result": result,
        "timing": {
            "screenshot_s": round(screenshot_time, 3),
            "inference_s": round(inference_time, 3),
            "parse_s": round(parse_time, 6),
            "execution_s": round(execution_time, 3),
            "total_s": round(total_step_time, 3),
        },
        "gpu": {
            "step_start": gpu_step_start,
            "after_inference": gpu_after_infer,
        },
    }
    all_steps.append(step_record)

    # 打印步骤摘要
    logger.info(f"\n{'─' * 50}")
    logger.info(f"步骤 {step_idx}")
    logger.info(f"  截图耗时:     {screenshot_time:.3f}s")
    logger.info(f"  推理耗时:     {inference_time:.3f}s")
    logger.info(f"  解析耗时:     {parse_time:.6f}s")
    logger.info(f"  执行耗时:     {execution_time:.3f}s")
    logger.info(f"  步骤总耗时:   {total_step_time:.3f}s")
    logger.info(f"  GPU 显存:     {gpu_after_infer}")
    logger.info(f"  思考:         {thought[:200]}")
    logger.info(f"  动作:         {action_str}")
    logger.info(f"  执行结果:     {result['message']}")

    # 检查终止
    if action.action_type.value == "finished":
        logger.info(f"\n✓ 任务完成 (第 {step_idx} 步)")
        break
    elif action.action_type.value == "call_user":
        logger.warning("Agent 请求用户介入")
        break

# ── 最终 GPU 状态 ──
gpu_final = get_gpu_memory()
logger.info(f"\n{'=' * 60}")
logger.info(f"GPU 显存 [最终]: {gpu_final}")

# ── 汇总 ──
total_time = sum(s["timing"]["total_s"] for s in all_steps)
infer_times = [s["timing"]["inference_s"] for s in all_steps]
logger.info(f"\n{'=' * 60}")
logger.info("汇总:")
logger.info(f"  总步数:       {len(all_steps)}")
logger.info(f"  总耗时:       {total_time:.1f}s")
if infer_times:
    logger.info(f"  推理平均耗时: {sum(infer_times)/len(infer_times):.2f}s")
    logger.info(f"  推理最慢:     {max(infer_times):.2f}s")
    logger.info(f"  推理最快:     {min(infer_times):.2f}s")
logger.info(f"  GPU 显存峰值: 待从日志分析")
logger.info(f"\n日志文件: {log_file}")
logger.info(f"JSON 数据: {json_file}")

# 保存 JSON
with open(json_file, "w", encoding="utf-8") as f:
    json.dump({
        "timestamp": TIMESTAMP,
        "task": task,
        "model": "ui-tars-1.5-7b",
        "resolution": list(screen_size),
        "gpu_before": gpu_before,
        "gpu_after_load": gpu_after_load,
        "gpu_final": gpu_final,
        "load_time_s": load_time,
        "total_steps": len(all_steps),
        "total_time_s": total_time,
        "steps": all_steps,
    }, f, indent=2, ensure_ascii=False, default=str)

logger.info("完成!")
