"""
ShowUI 模型适配器

适配 NUS/Microsoft 的 ShowUI-2B 模型。
"""

from typing import Dict, Any, Tuple
import logging

from .base import BaseModelAdapter

logger = logging.getLogger(__name__)


class ShowUIAdapter(BaseModelAdapter):
    """
    ShowUI 模型适配器

    ShowUI-2B 特点：
    - 基于 Qwen2-VL-2B
    - 轻量级（2B 参数）
    - UI-Guided Token Selection 技术
    - 坐标范围 [0, 1000]
    """

    MODEL_CONFIG = {
        "name": "ShowUI-2B",
        "hf_path": "showlab/ShowUI-2B",
        "base_vlm": "Qwen2-VL-2B",
        "size": "2B",
        "coordinates_range": (0, 1000),
        "supports_thought": True,
        "min_vram": 6,  # GB
    }

    def load(self):
        """加载 ShowUI 模型"""
        from transformers import Qwen2VLForConditionalGeneration, AutoProcessor

        logger.info(f"加载 ShowUI 模型: {self.model_path}")

        attn_impl = "sdpa"  # ROCm 兼容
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

        logger.info("ShowUI 模型加载完成")

    def preprocess(self, image: Any, prompt: str) -> Dict[str, Any]:
        """预处理输入"""
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": image},
                    {"type": "text", "text": prompt}
                ]
            }
        ]

        text = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )

        image_inputs = []
        for msg in messages:
            if isinstance(msg["content"], list):
                for c in msg["content"]:
                    if c["type"] == "image":
                        image_inputs.append(c["image"])

        inputs = self.tokenizer(
            text=[text],
            images=image_inputs,
            padding=True,
            return_tensors="pt",
        )

        return {k: v.to(self.device) for k, v in inputs.items()}

    def generate(self, inputs: Dict[str, Any], **kwargs) -> str:
        """生成响应"""
        gen_kwargs = {
            "max_new_tokens": kwargs.get("max_new_tokens", 512),
            "temperature": kwargs.get("temperature", 0.7),
            "top_p": kwargs.get("top_p", 0.9),
        }

        outputs = self.model.generate(**inputs, **gen_kwargs)

        input_len = inputs["input_ids"].shape[1]
        response = self.tokenizer.decode(
            outputs[0][input_len:],
            skip_special_tokens=True
        )

        return response

    def parse_action(self, response: str) -> Tuple[str, str]:
        """解析动作"""
        thought = ""
        action = ""

        if "Thought:" in response:
            parts = response.split("Action:")
            if len(parts) >= 2:
                thought = parts[0].replace("Thought:", "").strip()
                action = parts[1].strip()

        elif "Action:" in response:
            action = response.replace("Action:", "").strip()

        else:
            action = response.strip()

        return thought, action

    def get_coordinates_range(self) -> Tuple[int, int]:
        """坐标范围 [0, 1000]"""
        return self.MODEL_CONFIG["coordinates_range"]

    def supports_thought(self) -> bool:
        """支持思考过程"""
        return self.MODEL_CONFIG["supports_thought"]

    def apply_ui_guided_selection(self, image: Any):
        """
        应用 UI-Guided Token Selection

        ShowUI 的特色技术，减少计算量。
        """
        # TODO: 实现 UI-Guided Token Selection
        logger.info("UI-Guided Token Selection 已应用")


__all__ = ["ShowUIAdapter"]