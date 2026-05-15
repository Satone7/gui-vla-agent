"""
模型加载器模块

提供统一的 VLA 模型加载接口，支持多种模型后端。
考虑 ROCm 兼容性，适配 AMD GPU 环境。
"""

from typing import Dict, Any, Optional, Type, Union
from pathlib import Path
import os
import logging

logger = logging.getLogger(__name__)


class ModelConfig:
    """
    模型配置类

    定义模型的基本配置参数。
    """
    # 已支持的模型配置
    SUPPORTED_MODELS = {
        "ui-tars-1.5-7b": {
            "name": "UI-TARS-1.5-7B",
            "hf_path": "ByteDance-Seed/UI-TARS-1.5-7B",
            "base_vlm": "Qwen2.5-VL-7B",
            "size": "7B",
            "coordinates_range": [0, 1000],
            "supports_thought": True,
            "precision": "bf16",
            "min_vram": "18GB",
        },
        "showui-2b": {
            "name": "ShowUI-2B",
            "hf_path": "showlab/ShowUI-2B",
            "base_vlm": "Qwen2-VL-2B",
            "size": "2B",
            "coordinates_range": [0, 1],  # ShowUI 使用 [0,1] 归一化
            "supports_thought": False,  # 直接输出结构化动作，无思考
            "precision": "bf16",
            "min_vram": "6GB",
            "output_format": "dict",  # {'action': ..., 'position': [x,y]}
        },
        "seeclick": {
            "name": "SeeClick",
            "hf_path": "cckevinn/SeeClick",
            "base_vlm": "Qwen-VL-Chat",
            "size": "9.6B",
            "coordinates_range": [0, 1],  # 归一化到 [0,1]
            "supports_thought": False,
            "precision": "bf16",
            "min_vram": "20GB",
        },
        "cogagent-9b": {
            "name": "CogAgent-9B-20241220",
            "hf_path": "THUDM/cogagent-9b-20241220",
            "base_vlm": "GLM-4V-9B",
            "size": "9B",
            "coordinates_range": [0, 1000],
            "supports_thought": True,
            "precision": "bf16",
            "min_vram": "29GB",
        },
        "omniparser": {
            "name": "OmniParser",
            "hf_path": "microsoft/OmniParser-v2.0",
            "base_vlm": "Florence-2",
            "size": "0.5B",  # 检测模型较小
            "coordinates_range": [0, 1],
            "supports_thought": False,
            "precision": "fp16",
            "min_vram": "4GB",
            "is_parsing_tool": True,  # 是解析工具而非完整 Agent
        },
    }


class ModelLoader:
    """
    模型加载器

    提供统一的模型加载接口，支持：
    - HuggingFace 模型加载
    - ROCm 兼容的 GPU 推理
    - 多种精度选项（bf16, fp16, int8, int4）
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化模型加载器

        Args:
            config: 配置字典，包含模型路径、精度等参数
        """
        self.config = config or {}
        self.model = None
        self.tokenizer = None
        self.device = self._detect_device()

    def _detect_device(self) -> str:
        """
        检测可用设备

        优先使用 ROCm GPU，其次是 CUDA，最后是 CPU。
        """
        try:
            import torch

            # 检查 ROCm
            if torch.version.hip:
                logger.info(f"检测到 ROCm 环境: {torch.version.hip}")
                if torch.cuda.is_available():
                    return "cuda:0"

            # 检查 CUDA
            if torch.cuda.is_available():
                logger.info(f"检测到 CUDA 环境")
                return "cuda:0"

            # 使用 CPU
            logger.warning("未检测到 GPU，使用 CPU 推理（速度较慢）")
            return "cpu"

        except ImportError:
            logger.warning("PyTorch 未安装，无法检测设备")
            return "cpu"

    def _check_rocm_compatibility(self) -> bool:
        """
        检查 ROCm 兼容性

        AMD ROCm 不支持 Flash Attention，需要使用替代方案。
        """
        try:
            import torch
            if torch.version.hip:
                logger.info("ROCm 环境，使用 SDPA (Scaled Dot Product Attention) 替代 Flash Attention")
                return True
            return False
        except:
            return False

    def load_model(
        self,
        model_name: str,
        precision: str = "bf16",
        use_flash_attention: bool = True,
        local_path: Optional[str] = None
    ) -> Any:
        """
        加载指定模型

        Args:
            model_name: 模型名称（如 "ui-tars-1.5-7b"）
            precision: 精度（bf16, fp16, int8, int4）
            use_flash_attention: 是否使用 Flash Attention
            local_path: 本地模型路径（可选，优先使用）

        Returns:
            加载的模型对象
        """
        model_config = ModelConfig.SUPPORTED_MODELS.get(model_name)
        if not model_config:
            raise ValueError(f"不支持的模型: {model_name}")

        # 检查本地模型
        models_dir = Path.home() / "Models"
        if local_path:
            model_path = Path(local_path)
        else:
            # 检查 ~/Models/ 目录是否已有模型
            local_model = models_dir / model_name
            if local_model.exists():
                logger.info(f"使用本地模型: {local_model}")
                model_path = local_model
            else:
                model_path = model_config["hf_path"]

        # ROCm 兼容性处理
        is_rocm = self._check_rocm_compatibility()
        if is_rocm and use_flash_attention:
            logger.warning("ROCm 不支持 Flash Attention，将使用 SDPA")
            use_flash_attention = False

        # 根据模型类型选择加载方式
        base_vlm = model_config.get("base_vlm", "")

        if "Qwen" in base_vlm or "qwen" in base_vlm.lower():
            return self._load_qwen_model(model_path, precision, use_flash_attention, base_vlm)
        elif "GLM" in base_vlm:
            return self._load_glm_model(model_path, precision, use_flash_attention)
        elif "Florence" in base_vlm:
            return self._load_florence_model(model_path, precision)
        else:
            return self._load_generic_model(model_path, precision, use_flash_attention)

    def _load_qwen_model(
        self,
        model_path: Union[str, Path],
        precision: str,
        use_flash_attention: bool,
        base_vlm: str = "",
    ) -> Any:
        """
        加载 Qwen 系列模型

        包括 UI-TARS、ShowUI、SeeClick 等。
        """
        from transformers import AutoProcessor

        import torch

        torch_dtype_map = {
            "bf16": torch.bfloat16,
            "fp16": torch.float16,
            "int8": torch.int8,
            "int4": torch.float16,  # int4 需要特殊处理
        }

        # 加载模型
        logger.info(f"加载 Qwen 模型: {model_path}")

        model_kwargs = {
            "torch_dtype": torch_dtype_map.get(precision, torch.bfloat16),
            "device_map": self.device,
            "trust_remote_code": True,
        }

        # ROCm 使用 SDPA
        if not use_flash_attention:
            model_kwargs["attn_implementation"] = "sdpa"
        else:
            model_kwargs["attn_implementation"] = "flash_attention_2"

        # Qwen2.5-VL vs Qwen2-VL
        if "2.5" in base_vlm or "qwen2_5" in base_vlm.lower():
            from transformers import Qwen2_5_VLForConditionalGeneration
            model_cls = Qwen2_5_VLForConditionalGeneration
        else:
            from transformers import Qwen2VLForConditionalGeneration
            model_cls = Qwen2VLForConditionalGeneration

        self.model = model_cls.from_pretrained(model_path, **model_kwargs)
        self.tokenizer = AutoProcessor.from_pretrained(model_path, trust_remote_code=True)

        logger.info(f"模型加载完成，设备: {self.device}")
        return self.model

    def _load_glm_model(
        self,
        model_path: Union[str, Path],
        precision: str,
        use_flash_attention: bool
    ) -> Any:
        """
        加载 GLM/CogAgent 模型
        """
        from transformers import AutoModelForCausalLM, AutoTokenizer

        logger.info(f"加载 GLM/CogAgent 模型: {model_path}")

        import torch

        torch_dtype_map = {
            "bf16": torch.bfloat16,
            "fp16": torch.float16,
        }

        model_kwargs = {
            "torch_dtype": torch_dtype_map.get(precision, torch.bfloat16),
            "device_map": self.device,
            "trust_remote_code": True,
        }

        if not use_flash_attention:
            model_kwargs["attn_implementation"] = "eager"  # GLM 使用 eager attention

        self.model = AutoModelForCausalLM.from_pretrained(
            model_path,
            **model_kwargs
        )
        self.tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)

        return self.model

    def _load_florence_model(
        self,
        model_path: Union[str, Path],
        precision: str
    ) -> Any:
        """
        加载 Florence-2 模型（用于 OmniParser）
        """
        from transformers import AutoModelForCausalLM, AutoProcessor

        logger.info(f"加载 Florence-2 模型: {model_path}")

        self.model = AutoModelForCausalLM.from_pretrained(
            model_path,
            torch_dtype="auto",
            device_map=self.device,
            trust_remote_code=True
        )
        self.tokenizer = AutoProcessor.from_pretrained(model_path, trust_remote_code=True)

        return self.model

    def _load_generic_model(
        self,
        model_path: Union[str, Path],
        precision: str,
        use_flash_attention: bool
    ) -> Any:
        """
        加载通用模型（作为备选方案）
        """
        from transformers import AutoModelForCausalLM, AutoTokenizer

        logger.info(f"加载通用模型: {model_path}")

        self.model = AutoModelForCausalLM.from_pretrained(
            model_path,
            torch_dtype="auto",
            device_map=self.device,
            trust_remote_code=True
        )
        self.tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)

        return self.model

    def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """
        获取模型信息
        """
        return ModelConfig.SUPPORTED_MODELS.get(model_name, {})

    def list_supported_models(self) -> List[str]:
        """
        列出所有支持的模型
        """
        return list(ModelConfig.SUPPORTED_MODELS.keys())

    def unload_model(self):
        """
        释放模型资源
        """
        if self.model:
            del self.model
            self.model = None
        if self.tokenizer:
            del self.tokenizer
            self.tokenizer = None

        # 清理 GPU 内存
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except:
            pass


__all__ = ["ModelConfig", "ModelLoader"]