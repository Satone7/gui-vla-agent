"""
CogAgent 模型适配器

适配 THUDM 的 CogAgent-9B-20241220 模型。
"""

from typing import Dict, Any, Tuple
import logging

from .base import BaseModelAdapter

logger = logging.getLogger(__name__)


class CogAgentAdapter(BaseModelAdapter):
    """
    CogAgent 模型适配器

    CogAgent-9B-20241220 特点：
    - 基于 GLM-4V-9B
    - 中英双语支持
    - 多平台支持（Win/Mac/Mobile）
    - 坐标范围 [0, 1000]
    - 支持多种输出格式
    """

    MODEL_CONFIG = {
        "name": "CogAgent-9B-20241220",
        "hf_path": "THUDM/cogagent-9b-20241220",
        "base_vlm": "GLM-4V-9B",
        "size": "9B",
        "coordinates_range": (0, 1000),
        "supports_thought": True,
        "min_vram": 29,  # GB (BF16)
    }

    # 支持的输出格式
    OUTPUT_FORMATS = [
        "Action-Operation-Sensitive",      # 动作+操作+敏感度
        "Status-Plan-Action-Operation",    # 状态+计划+动作+操作
        "Status-Action-Operation-Sensitive",
        "Status-Action-Operation",
        "Action-Operation",                # 动作+操作
    ]

    def load(self):
        """加载 CogAgent 模型"""
        from transformers import AutoModelForCausalLM, AutoTokenizer

        logger.info(f"加载 CogAgent 模型: {self.model_path}")

        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            torch_dtype="auto",
            device_map=self.device,
            trust_remote_code=True
        )
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_path,
            trust_remote_code=True
        )

        logger.info("CogAgent 模型加载完成")

    def preprocess(self, image: Any, prompt: str) -> Dict[str, Any]:
        """预处理输入"""
        # CogAgent 使用特定格式的 prompt
        return {"image": image, "prompt": prompt}

    def generate(self, inputs: Dict[str, Any], **kwargs) -> str:
        """生成响应"""
        # 构建输入
        inputs_encoded = self.tokenizer.apply_chat_template(
            [{"role": "user", "content": inputs["prompt"]}],
            add_generation_prompt=True,
            tokenize=True,
            return_tensors="pt",
            return_dict=True
        )
        inputs_encoded = {k: v.to(self.device) for k, v in inputs_encoded.items()}

        # 生成
        outputs = self.model.generate(
            **inputs_encoded,
            max_new_tokens=kwargs.get("max_new_tokens", 512)
        )

        # 解码
        response = self.tokenizer.decode(
            outputs[0][inputs_encoded["input_ids"].shape[1]:],
            skip_special_tokens=True
        )

        return response

    def parse_action(self, response: str) -> Tuple[str, str]:
        """解析 CogAgent 格式的响应"""
        thought = ""
        action = ""

        # CogAgent 输出格式包含 Action 和 Grounded Operation
        if "Action:" in response:
            # 提取 Action
            action_start = response.find("Action:") + len("Action:")
            action_end = response.find("Grounded Operation:") if "Grounded Operation:" in response else len(response)
            thought = response[action_start:action_end].strip()

        if "Grounded Operation:" in response:
            # 提取具体操作
            op_start = response.find("Grounded Operation:") + len("Grounded Operation:")
            action = response[op_start:].strip()

        return thought, action

    def get_coordinates_range(self) -> Tuple[int, int]:
        """坐标范围 [0, 1000]"""
        return self.MODEL_CONFIG["coordinates_range"]

    def supports_thought(self) -> bool:
        """支持思考过程"""
        return self.MODEL_CONFIG["supports_thought"]

    def build_prompt(
        self,
        task: str,
        history: list,
        platform: str = "WIN",
        output_format: str = "Action-Operation-Sensitive"
    ) -> str:
        """
        构建 CogAgent 格式的完整提示词

        Args:
            task: 任务描述
            history: 历史动作列表
            platform: 平台标识
            output_format: 输出格式类型

        Returns:
            完整的提示词字符串
        """
        # 构建历史部分
        history_str = "\nHistory steps: "
        for i, (action, desc) in enumerate(history):
            history_str += f"\n{i}. {action}\t{desc}"

        # 构建平台和格式信息
        platform_str = f"(Platform: {platform})\n"
        format_str = f"(Answer in {output_format} format.)\n"

        # 组合
        full_prompt = f"Task: {task}{history_str}\n{platform_str}{format_str}"

        return full_prompt


__all__ = ["CogAgentAdapter"]