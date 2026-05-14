"""
自定义 Agent 示例

展示如何创建自定义的 GUI Agent，包括自定义模型和动作处理。
"""

import os
import sys
import time
import logging

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents import GUIAgent, ActionExecutor, ScreenObserver
from gui_vla import InferenceEngine
from gui_vla.prompt_template import PromptType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CustomAgent(GUIAgent):
    """
    自定义 GUI Agent 示例

    扩展基础 Agent，添加自定义行为。
    """

    def __init__(self, model_name: str = "showui-2b", **kwargs):
        super().__init__(model_name=model_name, **kwargs)

        # 自定义状态
        self.custom_state = {}
        self.allowed_actions = ["click", "type", "hotkey", "wait", "finished"]

    def pre_process_task(self, task: str) -> str:
        """
        任务预处理

        可以在这里添加任务分解、意图识别等。
        """
        # 简单的任务预处理示例
        if "搜索" in task:
            self.custom_state["task_type"] = "search"
        elif "打开" in task:
            self.custom_state["task_type"] = "open"
        else:
            self.custom_state["task_type"] = "general"

        return task

    def post_process_action(self, action: "Action") -> "Action":
        """
        动作后处理

        可以在这里添加动作验证、修正等。
        """
        # 检查动作是否允许
        action_type = action.action_type.value
        if action_type not in self.allowed_actions:
            logger.warning(f"动作 {action_type} 不在允许列表中，替换为等待")
            from gui_vla import ActionSpace
            return ActionSpace.create_wait(1)

        return action

    def run_custom_task(self, task: str, **kwargs) -> dict:
        """
        执行自定义任务流程
        """
        # 预处理任务
        processed_task = self.pre_process_task(task)

        # 执行任务
        result = self.run_task(processed_task, **kwargs)

        # 后处理
        logger.info(f"任务类型: {self.custom_state.get('task_type', 'unknown')}")

        return result


class SafeExecutor(ActionExecutor):
    """
    安全执行器示例

    添加额外的安全检查和日志记录。
    """

    def execute(self, action: "Action") -> dict:
        """安全执行动作"""
        # 记录所有操作
        logger.info(f"执行动作: {action.to_ui_tars_format()}")

        # 敏感操作警告
        if action.action_type.value in ["hotkey", "type"]:
            logger.warning("执行敏感操作，请确认...")
            # 这里可以添加确认逻辑

        # 执行
        result = super().execute(action)

        # 记录结果
        if result["success"]:
            logger.info(f"执行成功: {result['message']}")
        else:
            logger.error(f"执行失败: {result['message']}")

        return result


def main():
    """自定义 Agent 使用示例"""

    print("=" * 60)
    print("自定义 GUI Agent 示例")
    print("=" * 60)

    # 注意：实际运行需要模型和截图
    # 这里展示创建和配置过程

    print("\n1. 创建自定义 Agent")
    agent = CustomAgent(
        model_name="showui-2b",
        max_steps=20,
        step_delay=0.5
    )

    print(f"模型信息: {agent.get_model_info()}")
    print(f"预估显存需求: {agent.estimate_memory()} GB")

    print("\n2. 配置安全执行器")
    safe_executor = SafeExecutor(safety_mode=True)

    print("\n3. 设置步骤回调")
    def on_step_complete(step_result):
        print(f"步骤 {step_result['step']} 完成")
        print(f"  动作: {step_result['action']['action_type']}")

    agent.set_callback(on_step_complete)

    print("\n4. 运行自定义任务（模拟）")
    # 实际运行需要模型和截图文件
    # result = agent.run_custom_task(
    #     task="在浏览器中搜索 AI 教程",
    #     platform="WIN"
    # )

    print("\n提示: 完整运行需要下载模型并提供截图")
    print("参考 README.md 的部署指南")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()