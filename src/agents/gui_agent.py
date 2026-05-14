"""
GUI Agent 主类

整合模型推理和动作执行的完整 Agent 实现。
"""

from typing import Dict, Any, Optional, List, Tuple, Callable
from pathlib import Path
import logging
import time

from gui_vla import InferenceEngine, Action, ActionSpace
from gui_vla.prompt_template import PromptTemplate, PromptType
from gui_vla.utils import ImageProcessor
from agents.backends.base import ScreenCaptureBackend, ActionExecutionBackend
from agents.backends.pyautogui_backend import PyAutoGUIScreenBackend, PyAutoGUIActionBackend

logger = logging.getLogger(__name__)


class GUIAgent:
    """
    GUI Agent 主类

    提供完整的 GUI 自动化能力：
    - 模型推理
    - 动作执行
    - 任务监控
    """

    def __init__(
        self,
        model_name: str = "ui-tars-1.5-7b",
        model_path: Optional[str] = None,
        prompt_type: PromptType = PromptType.COMPUTER_USE,
        executor: Optional["ActionExecutor"] = None,
        observer: Optional["ScreenObserver"] = None,
        max_steps: int = 50,
        step_delay: float = 1.0,
        screen_backend: Optional[ScreenCaptureBackend] = None,
        action_backend: Optional[ActionExecutionBackend] = None,
    ):
        """
        初始化 GUI Agent

        Args:
            model_name: 模型名称
            model_path: 本地模型路径（可选）
            prompt_type: 提示词类型
            executor: 动作执行器（可选，与 action_backend 互斥）
            observer: 屏幕观察器（可选，与 screen_backend 互斥）
            max_steps: 最大执行步数
            step_delay: 步间延迟（秒）
            screen_backend: 屏幕截图后端（可选）
            action_backend: 动作执行后端（可选）
        """
        # 初始化推理引擎
        self.engine = InferenceEngine(
            model_name=model_name,
            local_path=model_path,
            prompt_type=prompt_type
        )

        # 初始化后端
        self.screen_backend = screen_backend or PyAutoGUIScreenBackend()
        self.action_backend = action_backend or PyAutoGUIActionBackend()

        # 初始化执行器和观察器（优先使用显式传入的，否则用后端创建）
        if executor and observer:
            self.executor = executor
            self.observer = observer
        else:
            self.executor = executor or ActionExecutor(backend=self.action_backend)
            self.observer = observer or ScreenObserver(backend=self.screen_backend)

        # 配置参数
        self.max_steps = max_steps
        self.step_delay = step_delay

        # 状态跟踪
        self.current_task = ""
        self.step_count = 0
        self.is_running = False
        self.on_step_complete: Optional[Callable] = None

    def run_task(
        self,
        task: str,
        platform: str = "WIN",
        screenshot_interval: float = 1.0,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        执行完整任务

        Args:
            task: 任务描述
            platform: 平台标识
            screenshot_interval: 截图间隔
            verbose: 是否显示详细日志

        Returns:
            任务执行结果
        """
        self.current_task = task
        self.step_count = 0
        self.is_running = True

        results = {
            "task": task,
            "steps": [],
            "success": False,
            "final_action": None,
            "total_steps": 0,
        }

        try:
            while self.is_running and self.step_count < self.max_steps:
                # 捕获屏幕
                screenshot_path = self.observer.capture(f"data/demo/step_{self.step_count}.png")

                # 推理
                thought, action = self.engine.run_inference(
                    task=task,
                    image_path=screenshot_path,
                    platform=platform
                )

                # 记录步骤
                step_result = {
                    "step": self.step_count,
                    "thought": thought,
                    "action": action.to_dict(),
                    "screenshot": screenshot_path,
                    "timestamp": time.time(),
                }
                results["steps"].append(step_result)

                if verbose:
                    logger.info(f"步骤 {self.step_count}:")
                    logger.info(f"  思考: {thought}")
                    logger.info(f"  动作: {action.to_ui_tars_format()}")

                # 执行动作
                execution_result = self.executor.execute(action)
                step_result["execution"] = execution_result

                # 回调
                if self.on_step_complete:
                    self.on_step_complete(step_result)

                # 检查是否完成
                if action.action_type.value == "finished":
                    results["success"] = True
                    results["final_action"] = action.to_dict()
                    break

                # 检查是否需要用户介入
                if action.action_type.value == "call_user":
                    logger.warning("Agent 需要用户介入，暂停执行")
                    break

                # 延迟
                time.sleep(self.step_delay)
                self.step_count += 1

        except Exception as e:
            logger.error(f"任务执行出错: {e}")
            results["error"] = str(e)

        finally:
            self.is_running = False
            results["total_steps"] = self.step_count

        return results

    def stop(self):
        """停止任务执行"""
        self.is_running = False
        logger.info("任务已停止")

    def reset(self):
        """重置 Agent 状态"""
        self.engine.reset_history()
        self.current_task = ""
        self.step_count = 0

    def set_callback(self, callback: Callable):
        """设置步骤完成回调"""
        self.on_step_complete = callback

    def get_model_info(self) -> Dict[str, Any]:
        """获取当前模型信息"""
        return self.engine.loader.get_model_info(self.engine.model_name)

    def estimate_memory(self) -> int:
        """估算显存需求"""
        from gui_vla.utils import estimate_memory_usage

        model_config = self.get_model_info()
        return estimate_memory_usage(model_config.get("size", "7B"), "bf16")


class ActionExecutor:
    """
    动作执行器

    将模型输出的动作转换为实际操作，委托给 ActionExecutionBackend。
    """

    def __init__(
        self,
        safety_mode: bool = True,
        backend: Optional[ActionExecutionBackend] = None,
    ):
        """
        初始化执行器

        Args:
            safety_mode: 安全模式（限制敏感操作）
            backend: 动作执行后端（默认 PyAutoGUI）
        """
        self.safety_mode = safety_mode
        self.backend = backend or PyAutoGUIActionBackend()
        self.screen_width = 1920
        self.screen_height = 1080

        self._update_resolution()

    def _update_resolution(self):
        """更新屏幕分辨率"""
        try:
            self.screen_width, self.screen_height = self.backend.get_screen_size()
        except Exception:
            pass

    def execute(self, action: Action) -> Dict[str, Any]:
        """
        执行动作

        Args:
            action: 动作对象

        Returns:
            执行结果
        """
        result = {
            "action_type": action.action_type.value,
            "success": False,
            "message": "",
        }

        try:
            if action.action_type.value == "click":
                if action.coordinates:
                    x, y = action.coordinates[0].to_pixel(self.screen_width, self.screen_height)
                    self.backend.click(x, y)
                    result["success"] = True
                    result["message"] = f"点击 ({x}, {y})"

            elif action.action_type.value == "double_click":
                if action.coordinates:
                    x, y = action.coordinates[0].to_pixel(self.screen_width, self.screen_height)
                    self.backend.double_click(x, y)
                    result["success"] = True
                    result["message"] = f"双击 ({x}, {y})"

            elif action.action_type.value == "right_click":
                if action.coordinates:
                    x, y = action.coordinates[0].to_pixel(self.screen_width, self.screen_height)
                    self.backend.right_click(x, y)
                    result["success"] = True
                    result["message"] = f"右键点击 ({x}, {y})"

            elif action.action_type.value == "drag":
                if len(action.coordinates) >= 2:
                    x1, y1 = action.coordinates[0].to_pixel(self.screen_width, self.screen_height)
                    x2, y2 = action.coordinates[1].to_pixel(self.screen_width, self.screen_height)
                    self.backend.drag(x1, y1, x2, y2)
                    result["success"] = True
                    result["message"] = f"拖拽 ({x1},{y1}) -> ({x2},{y2})"

            elif action.action_type.value == "type":
                if action.text:
                    self.backend.type_text(action.text)
                    result["success"] = True
                    result["message"] = f"输入文本: {action.text}"

            elif action.action_type.value == "hotkey":
                if action.keys:
                    self.backend.hotkey(action.keys)
                    result["success"] = True
                    result["message"] = f"组合键: {action.keys}"

            elif action.action_type.value == "scroll":
                if action.coordinates:
                    x, y = action.coordinates[0].to_pixel(self.screen_width, self.screen_height)
                    direction = action.scroll_direction or "down"
                    count = action.scroll_count or 1
                    self.backend.scroll(x, y, direction, count)
                    result["success"] = True
                    result["message"] = f"滚动: {direction} {count} 次"

            elif action.action_type.value == "wait":
                time.sleep(action.wait_seconds or 1)
                result["success"] = True
                result["message"] = f"等待 {action.wait_seconds or 1} 秒"

            elif action.action_type.value == "finished":
                result["success"] = True
                result["message"] = "任务完成"

            elif action.action_type.value == "call_user":
                result["success"] = True
                result["message"] = "请求用户介入"

            else:
                result["message"] = f"未知动作类型: {action.action_type.value}"

        except Exception as e:
            result["message"] = f"执行失败: {str(e)}"

        return result


class ScreenObserver:
    """
    屏幕观察器

    持续监控屏幕状态，提供截图和分析功能。
    委托给 ScreenCaptureBackend 进行实际截图。
    """

    def __init__(
        self,
        screenshot_dir: str = "data/demo",
        backend: Optional[ScreenCaptureBackend] = None,
    ):
        """
        初始化观察器

        Args:
            screenshot_dir: 截图保存目录
            backend: 屏幕截图后端（默认 PyAutoGUI）
        """
        self.screenshot_dir = Path(screenshot_dir)
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        self.screenshot_count = 0
        self.backend = backend or PyAutoGUIScreenBackend()

    def capture(self, output_path: Optional[str] = None) -> str:
        """
        捕获屏幕截图

        Args:
            output_path: 保存路径（可选）

        Returns:
            截图路径
        """
        if not output_path:
            output_path = str(self.screenshot_dir / f"screen_{self.screenshot_count}.png")
            self.screenshot_count += 1

        return self.backend.capture(output_path)

    def get_screen_info(self) -> Dict[str, Any]:
        """获取屏幕信息"""
        try:
            width, height = self.backend.get_screen_size()
        except Exception:
            width, height = 1920, 1080
        return {
            "width": width,
            "height": height,
        }


__all__ = ["GUIAgent", "ActionExecutor", "ScreenObserver"]