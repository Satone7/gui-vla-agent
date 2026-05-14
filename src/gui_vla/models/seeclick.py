"""
SeeClick 模型适配器

适配 NJU 的 SeeClick 模型。
"""

from typing import Dict, Any, Tuple
import logging

from .base import BaseModelAdapter

logger = logging.getLogger(__name__)


class SeeClickAdapter(BaseModelAdapter):
    """
    SeeClick 模型适配器

    SeeClick 特点：
    - 基于 Qwen-VL-Chat (9.6B)
    - 专注 GUI Grounding
    - 坐标范围 [0, 1]（归一化）
    - ScreenSpot 基准最佳
    """

    MODEL_CONFIG = {
        "name": "SeeClick",
        "hf_path": "cckevinn/SeeClick",
        "base_vlm": "Qwen-VL-Chat",
        "size": "9.6B",
        "coordinates_range": (0, 1),
        "supports_thought": False,
        "min_vram": 20,  # GB
    }

    def load(self):
        """加载 SeeClick 模型"""
        from transformers import AutoModelForCausalLM, AutoTokenizer
        from transformers.generation import GenerationConfig

        logger.info(f"加载 SeeClick 模型: {self.model_path}")

        self.tokenizer = AutoTokenizer.from_pretrained(
            "Qwen/Qwen-VL-Chat",
            trust_remote_code=True
        )
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            device_map=self.device,
            trust_remote_code=True,
            bf16=True
        ).eval()
        self.model.generation_config = GenerationConfig.from_pretrained(
            "Qwen/Qwen-VL-Chat",
            trust_remote_code=True
        )

        logger.info("SeeClick 模型加载完成")

    def preprocess(self, image: Any, prompt: str) -> Dict[str, Any]:
        """预处理输入"""
        # SeeClick 使用 chat 方法
        return {"image": image, "prompt": prompt}

    def generate(self, inputs: Dict[str, Any], **kwargs) -> str:
        """生成响应"""
        query = self.tokenizer.from_list_format([
            {'image': inputs["image"]},
            {'text': inputs["prompt"]}
        ])

        response, history = self.model.chat(
            self.tokenizer,
            query=query,
            history=None
        )

        return response

    def parse_action(self, response: str) -> Tuple[str, str]:
        """解析动作（SeeClick 直接输出坐标）"""
        # SeeClick 输出格式: (x,y) 其中 x,y 为 [0,1] 范围的浮点数
        import re
        match = re.search(r"\((\d+\.?\d*),(\d+\.?\d*)\)", response)

        if match:
            x, y = float(match.group(1)), float(match.group(2))
            # 转换到 [0, 1000] 标准
            x_std = int(x * 1000)
            y_std = int(y * 1000)
            action = f"click(start_box='({x_std},{y_std})')"
            return "", action

        return "", response

    def get_coordinates_range(self) -> Tuple[int, int]:
        """坐标范围 [0, 1]"""
        return self.MODEL_CONFIG["coordinates_range"]

    def supports_thought(self) -> bool:
        """不支持思考过程（专注定位）"""
        return self.MODEL_CONFIG["supports_thought"]

    def get_screen_format_prompt(self, instruction: str) -> str:
        """生成 ScreenSpot 格式的提示词"""
        return f"In this UI screenshot, what is the position of the element corresponding to the command \"{instruction}\" (with point)?"


__all__ = ["SeeClickAdapter"]