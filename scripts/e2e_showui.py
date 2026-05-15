"""E2E test: ShowUI-2B + VNC backend controlling Windows VM"""
import sys; sys.path.insert(0, "src")
import time, logging, json
from datetime import datetime

# Mock torchvision (ShowUI's Qwen2-VL processor doesn't need it, but safety)
sys.path.insert(0, "src/_mock_torchvision")
try:
    import _mock_torchvision
except ImportError:
    pass

from gui_vla import InferenceEngine
from agents.backends.vnc_backend import VNCScreenBackend, VNCActionBackend
from agents.gui_agent import ActionExecutor, ScreenObserver

LOG_DIR = "data/benchmarks"
Path = __import__('pathlib').Path
Path(LOG_DIR).mkdir(parents=True, exist_ok=True)
TS = datetime.now().strftime("%Y%m%d_%H%M%S")

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
logger = logging.getLogger("e2e_showui")

# ── Load ShowUI-2B ──
logger.info("Loading ShowUI-2B...")
t0 = time.time()
engine = InferenceEngine(model_name="showui-2b")
load_time = time.time() - t0
logger.info(f"Loaded in {load_time:.1f}s")

# ── VNC backends ──
screen_backend = VNCScreenBackend(host="127.0.0.1", port=5900)
action_backend = VNCActionBackend(host="127.0.0.1", port=5900)
screen_backend.connect()
action_backend.connect()

width, height = screen_backend.get_screen_size()
logger.info(f"Resolution: {width}x{height}")

executor = ActionExecutor(backend=action_backend)
executor.screen_width = width
executor.screen_height = height
observer = ScreenObserver(screenshot_dir=f"{LOG_DIR}/showui_screens", backend=screen_backend)

# ── Task loop ──
task = "Press the Windows key to open Start menu. Then type 'SakuraCat' and launch it."
max_steps = 10
results = []

for step in range(max_steps):
    # Screenshot
    t_cap = time.time()
    shot = observer.capture(f"{LOG_DIR}/showui_screens/step_{step}.png")
    cap_time = time.time() - t_cap

    # Inference
    t_inf = time.time()
    thought, action = engine.run_inference(task=task, image_path=shot, platform="WIN")
    inf_time = time.time() - t_inf

    action_str = action.to_ui_tars_format()

    # Execute
    t_exec = time.time()
    result = executor.execute(action)
    exec_time = time.time() - t_exec

    total = time.time() - t_cap

    step_record = {
        "step": step, "action": action_str,
        "parsed": action.to_dict(), "exec_result": result["message"],
        "timing": {"capture": round(cap_time,3), "inference": round(inf_time,3),
                   "execution": round(exec_time,3), "total": round(total,1)},
    }
    results.append(step_record)

    logger.info(f"Step {step}: {action_str} | inference={inf_time:.2f}s total={total:.1f}s")
    logger.info(f"  -> {result['message']}")

    # Stop conditions
    if action.action_type.value == "finished" or action.action_type.value == "call_user":
        logger.info(f"Task ended: {action.action_type.value}")
        break

    time.sleep(1.0)

# ── Summary ──
logger.info("\n" + "=" * 50)
total_time = sum(r["timing"]["total"] for r in results)
infer_times = [r["timing"]["inference"] for r in results]
logger.info(f"Steps: {len(results)} | Total: {total_time:.1f}s")
if infer_times:
    logger.info(f"Inference avg: {sum(infer_times)/len(infer_times):.2f}s | "
                f"min: {min(infer_times):.2f}s | max: {max(infer_times):.2f}s")

summary = {"task": task, "model": "showui-2b", "steps": results,
           "resolution": [width, height], "load_time_s": load_time}
json_path = f"{LOG_DIR}/showui_e2e_{TS}.json"
with open(json_path, "w") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False, default=str)
logger.info(f"Saved: {json_path}")

# Cleanup
screen_backend.disconnect()
action_backend.disconnect()
