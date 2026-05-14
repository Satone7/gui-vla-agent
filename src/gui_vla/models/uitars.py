"""
UI-TARS 模型适配器

适配 ByteDance 的 UI-TARS-1.5-7B 模型。
"""

from typing import Dict, Any, Tuple, Optional
import logging

from .base import BaseModelAdapter

logger = logging.getLogger(__name__)


class UITarsAdapter(BaseModelAdapter):
    """
    UI-TARS 模型适配器

    UI-TARS-1.5-7B 特点：
    - 基于 Qwen2.5-VL-7B
    - 支持 Thought → Action 格式
    - 坐标范围 [0, 1000]
    - OSWorld SOTA 性能
    """

    # 模型配置
    MODEL_CONFIG = {
        "name": "UI-TARS-1.5-7B",
        "hf_path": "ByteDance-Seed/UI-TARS-1.5-7B",
        "base_vlm": "Qwen2.5-VL-7B",
        "size": "7B",
        "coordinates_range": (0, 1000),
        "supports_thought": True,
        "min_vram": 18,  # GB
    }

    def load(self):
        """加载 UI-TARS 模型"""
        from transformers import Qwen2VLForConditionalGeneration, AutoProcessor

        logger.info(f"加载 UI-TARS 模型: {self.model_path}")

        # 检查 ROCm 环境
        attn_impl = "sdpa"  # ROCm 使用 SDPA
        try:
            import torch
            if not torch.version.hip:
                attn_impl = "flash_attention_2"
        except:
            pass

        self.model = Qwen2VLForConditionalGeneration.from_pretrained(
            self.model_path,
            torch_dtype="auto",
            device_map=self.device,
            attn_implementation=attn_impl,
            trust_remote_code=True
        )
        self.tokenizer = AutoProcessor.from_pretrained(
            self.model_path,
            trust_remote_code=True
        )

        logger.info("UI-TARS 模型加载完成")

    def preprocess(self, image: Any, prompt: str) -> Dict[str, Any]:
        """预处理输入"""
        # 构建消息格式
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": image},
                    {"type": "text", "text": prompt}
                ]
            }
        ]

        # 应用模板
        text = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )

        # 处理图像输入
        image_inputs = []
        for msg in messages:
            if isinstance(msg["content"], list):
                for c in msg["content"]:
                    if c["type"] == "image":
                        image_inputs.append(c["image"])

        # Tokenize
        inputs = self.tokenizer(
            text=[text],
            images=image_inputs,
            padding=True,
            return_tensors="pt",
        )

        return {k: v.to(self.device) for k, v in inputs.items()}

    def generate(self, inputs: Dict[str, Any], **kwargs) -> str:
        """生成响应"""
        # 默认生成参数
        gen_kwargs = {
            "max_new_tokens": kwargs.get("max_new_tokens", 512),
            "temperature": kwargs.get("temperature", 0.7),
            "top_p": kwargs.get("top_p", 0.9),
            "do_sample": kwargs.get("do_sample", True),
        }

        # 生成
        outputs = self.model.generate(**inputs, **gen_kwargs)

        # 解码
        input_len = inputs["input_ids"].shape[1]
        response = self.tokenizer.decode(
            outputs[0][input_len:],
            skip_special_tokens=True
        )

        return response

    def parse_action(self, response: str) -> Tuple[str, str]:
        """解析 Thought 和 Action"""
        thought = ""
        action = ""

        # UI-TARS 格式: Thought: xxx\nAction: xxx
        if "Thought:" in response:
            parts = response.split("Action:")
            if len(parts) >= 2:
                thought_part = parts[0].replace("Thought:", "").strip()
                action_part = parts[1].strip()
                thought = thought_part
                action = action_part

        elif "Action:" in response:
            action = response.replace("Action:", "").strip()

        else:
            # 直接作为动作
            action = response.strip()

        return thought, action

    def get_coordinates_range(self) -> Tuple[int, int]:
        """坐标范围 [0, 1000]"""
        return self.MODEL_CONFIG["coordinates_range"]

    def supports_thought(self) -> bool:
        """支持思考过程"""
        return self.MODEL_CONFIG["supports_thought"]

    def get_performance_benchmarks(self) -> Dict[str, float]:
        """获取性能基准"""
        return {
            "OSWorld": 42.5,  # 100 steps
            "WebVoyager": 84.8,
            "AndroidWorld": 64.2,
            "ScreenSpot-V2": 94.2,
            "ScreenSpotPro": 61.6,
        }


__all__ = ["UITarsAdapter"]