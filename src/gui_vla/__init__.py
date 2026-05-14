"""
GUI-VLA-Agent: GUI Agent 视觉-语言-动作模型框架

本项目提供统一的 GUI Agent 模型接口，支持多种 VLA 模型的部署和推理。
"""

__version__ = "0.1.0"
__author__ = "GUI-VLA Team"

# 导出主要模块
from .action_space import ActionSpace, Action, Coordinate
from .prompt_template import PromptTemplate, PromptType
from .model_loader import ModelLoader
from .inference import InferenceEngine

__all__ = [
    "ActionSpace",
    "Action",
    "Coordinate",
    "PromptTemplate",
    "PromptType",
    "ModelLoader",
    "InferenceEngine",
]