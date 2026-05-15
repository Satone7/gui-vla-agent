"""
推理引擎模块

提供模型推理接口，处理图像输入和动作输出。
"""

from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
import logging
import base64

from .action_space import Action, ActionSpace
from .prompt_template import PromptTemplate, PromptType, ConversationHistory
from .model_loader import ModelLoader

logger = logging.getLogger(__name__)


class InferenceEngine:
    """Inference engine supporting UI-TARS, ShowUI-2B, and CogAgent models."""

    def __init__(
        self,
        model_name: str = "ui-tars-1.5-7b",
        precision: str = "bf16",
        local_path: Optional[str] = None,
        prompt_type: Optional[PromptType] = None,
    ):
        self.model_name = model_name

        # Load model first to detect type
        self.loader = ModelLoader()
        self.model = self.loader.load_model(model_name, precision, local_path=local_path)
        self.tokenizer = self.loader.tokenizer

        # Get model config
        self.model_config = self.loader.get_model_info(model_name)

        # Auto-detect prompt type based on model
        if prompt_type is not None:
            self.prompt_type = prompt_type
        elif "showui" in model_name.lower():
            self.prompt_type = PromptType.SHOWUI_DESKTOP
        else:
            self.prompt_type = PromptType.COMPUTER_USE

        self.is_showui = "showui" in model_name.lower()

        # Action space
        self.action_space = ActionSpace()

        # Conversation history
        self.history = ConversationHistory(task="")
        self._showui_history: List[str] = []

    def preprocess_image(self, image_path: str) -> Any:
        """
        预处理图像输入

        Args:
            image_path: 图像路径

        Returns:
            处理后的图像对象
        """
        from PIL import Image

        image = Image.open(image_path)

        # Qwen 系列模型的预处理
        if "Qwen" in self.model_config.get("base_vlm", ""):
            # Qwen2-VL 支持动态分辨率
            return image

        return image

    def run_inference(
        self,
        task: str,
        image_path: str,
        platform: str = "WIN",
        include_thought: bool = True
    ) -> Tuple[str, Action]:
        """Execute single-step inference.

        Returns (thought, action) tuple.
        """
        image = self.preprocess_image(image_path)

        if self.is_showui:
            return self._run_showui_inference(task, image, platform)

        # Standard UI-TARS path
        history_list = self.history.to_prompt_history()
        prompt = PromptTemplate.build_prompt_with_history(
            task=task,
            history=history_list,
            prompt_type=self.prompt_type,
            platform=platform,
            include_thought=include_thought
        )

        response = self._generate_response(prompt, image)
        thought, action_str = PromptTemplate.parse_response(response)
        action = self.action_space.parse_from_string(action_str)
        action.thought = thought

        self.history.add_step(thought, action_str, image_path)
        return thought, action

    def _run_showui_inference(
        self,
        task: str,
        image: Any,
        platform: str = "WIN",
    ) -> Tuple[str, Action]:
        """ShowUI-2B specific inference path.

        Uses structured dict prompt format: {'action': 'CLICK', 'position': [x,y]}
        Coordinates in [0,1] range.
        """
        prompt = PromptTemplate.build_showui_prompt(
            task=task,
            history=self._showui_history if hasattr(self, '_showui_history') else [],
            platform=platform,
        )

        messages = [{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image", "image": image},
            ],
        }]

        text = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )

        image_inputs, video_inputs = process_vision_info(messages)

        tokenizer_kwargs = {
            "text": [text],
            "images": image_inputs,
            "padding": True,
            "return_tensors": "pt",
        }
        if video_inputs:
            tokenizer_kwargs["videos"] = video_inputs
        inputs = self.tokenizer(**tokenizer_kwargs)
        inputs = inputs.to(self.loader.device)

        import torch
        with torch.no_grad():
            generated_ids = self.model.generate(
                **inputs,
                max_new_tokens=128,  # ShowUI outputs short dicts
                do_sample=True,
                temperature=0.7,
                top_p=0.9,
            )

        generated_ids_trimmed = [
            out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        response = self.tokenizer.batch_decode(
            generated_ids_trimmed,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=False
        )[0]

        action = self.action_space.parse_from_showui_dict(response)
        action_str = action.to_ui_tars_format()

        # Record history
        self._showui_history.append((response, action_str))
        self.history.add_step("", action_str, None)

        return "", action

    def _generate_response(self, prompt: str, image: Any) -> str:
        """
        生成模型响应

        Args:
            prompt: 提示词
            image: 图像对象

        Returns:
            模型响应字符串
        """
        # Qwen 系列模型 (UI-TARS, non-ShowUI)
        if "Qwen" in self.model_config.get("base_vlm", ""):
            # 构建 Qwen 格式的消息
            messages = [
                {
                    "role": "system",
                    "content": PromptTemplate.get_system_prompt(self.prompt_type)
                },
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
                messages, tokenize=False, add_generation_prompt=True
            )

            # 处理图像输入
            image_inputs, video_inputs = process_vision_info(messages)

            # 构建输入
            tokenizer_kwargs = {
                "text": [text],
                "images": image_inputs,
                "padding": True,
                "return_tensors": "pt",
            }
            if video_inputs:
                tokenizer_kwargs["videos"] = video_inputs
            inputs = self.tokenizer(**tokenizer_kwargs)
            inputs = inputs.to(self.loader.device)

            # 生成
            generated_ids = self.model.generate(
                **inputs,
                max_new_tokens=512,
                temperature=0.7,
                top_p=0.9,
            )

            # 解码
            generated_ids_trimmed = [
                out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
            ]
            response = self.tokenizer.batch_decode(
                generated_ids_trimmed,
                skip_special_tokens=True,
                clean_up_tokenization_spaces=False
            )[0]

            return response

        # GLM/CogAgent 模型的生成逻辑
        elif "GLM" in self.model_config.get("base_vlm", ""):
            # CogAgent 特定格式
            inputs = self.tokenizer.apply_chat_template(
                [
                    {"role": "user", "content": prompt},
                ],
                add_generation_prompt=True,
                tokenize=True,
                return_tensors="pt",
                return_dict=True
            )
            inputs = inputs.to(self.loader.device)

            outputs = self.model.generate(
                **inputs,
                max_new_tokens=512,
                temperature=0.7,
            )
            response = self.tokenizer.decode(outputs[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)

            return response

        # 通用生成逻辑
        else:
            inputs = self.tokenizer(prompt, return_tensors="pt")
            inputs = inputs.to(self.loader.device)

            outputs = self.model.generate(**inputs, max_new_tokens=512)
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

            return response

    def run_multi_step(
        self,
        task: str,
        screenshot_paths: List[str],
        max_steps: int = 50
    ) -> List[Tuple[str, Action]]:
        """
        执行多步推理

        Args:
            task: 任务描述
            screenshot_paths: 截图路径列表
            max_steps: 最大步数

        Returns:
            所有步骤的 (thought, action) 元组列表
        """
        results = []
        self.history.task = task

        for i, screenshot_path in enumerate(screenshot_paths):
            if i >= max_steps:
                logger.warning(f"达到最大步数限制 ({max_steps})")
                break

            thought, action = self.run_inference(task, screenshot_path)

            results.append((thought, action))

            # 检查是否完成
            if action.action_type.value == "finished":
                logger.info(f"任务在第 {i+1} 步完成")
                break

        return results

    def reset_history(self):
        """Reset conversation history."""
        self.history.clear()
        self._showui_history = []


def process_vision_info(messages: List[Dict]) -> Tuple[List, List]:
    """
    处理视觉信息（图像和视频）

    用于 Qwen2-VL 系列模型。
    """
    image_inputs = []
    video_inputs = []

    for message in messages:
        if isinstance(message["content"], list):
            for content in message["content"]:
                if content["type"] == "image":
                    image_inputs.append(content["image"])
                elif content["type"] == "video":
                    video_inputs.append(content["video"])

    return image_inputs, video_inputs


__all__ = ["InferenceEngine", "process_vision_info"]