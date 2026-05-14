"""对比有/无思考过程的推理速度"""
import sys
sys.path.insert(0, "src")
import time
from gui_vla import InferenceEngine

engine = InferenceEngine(
    model_name="ui-tars-1.5-7b",
    prompt_type="computer_use"
)

task = "在开始菜单中搜索并启动 SakuraCat"
screenshot = "data/benchmarks/screenshots/step_0.png"

# ── 带思考 ──
print("=" * 50)
print("测试 1: include_thought=True (带思考)")
print("=" * 50)
t0 = time.time()
thought, action = engine.run_inference(
    task=task, image_path=screenshot, platform="WIN",
    include_thought=True
)
t1 = time.time()
print(f"耗时: {t1-t0:.1f}s")
print(f"思考: {thought[:300]}")
print(f"动作: {action.to_ui_tars_format()}")
engine.reset_history()

# ── 不带思考 ──
print("\n" + "=" * 50)
print("测试 2: include_thought=False (直接输出动作)")
print("=" * 50)
t0 = time.time()
thought2, action2 = engine.run_inference(
    task=task, image_path=screenshot, platform="WIN",
    include_thought=False
)
t1 = time.time()
print(f"耗时: {t1-t0:.1f}s")
print(f"思考: {thought2[:200] if thought2 else '(无)'}")
print(f"动作: {action2.to_ui_tars_format()}")

# ── 汇总 ──
print("\n" + "=" * 50)
print("对比:")
print(f"  带思考: {t1-t0:.0f}s (已记录在第2次跑)")
print(f"  不带思考: 请看上面对比")
