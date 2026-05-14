"""
基础模型适配器

定义所有模型适配器的通用接口。
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Tuple, List
from pathlib import Path


class BaseModelAdapter(ABC):
    """
    基础模型适配器抽象类

    所有模型适配器必须实现以下方法。
    """

    def __init__(self, model_path: str, device: str = "cuda:0"):
        """
        初始化适配器

        Args:
            model_path: 模型路径
            device: 设备标识
        """
        self.model_path = model_path
        self.device = device
        self.model = None
        self.tokenizer = None

    @abstractmethod
    def load(self):
        """加载模型"""
        pass

    @abstractmethod
    def preprocess(self, image: Any, prompt: str) -> Dict[str, Any]:
        """预处理输入"""
        pass

    @abstractmethod
    def generate(self, inputs: Dict[str, Any], **kwargs) -> str:
        """生成响应"""
        pass

    @abstractmethod
    def parse_action(self, response: str) -> Tuple[str, str]:
        """解析动作"""
        pass

    @abstractmethod
    def get_coordinates_range(self) -> Tuple[int, int]:
        """获取坐标范围"""
        pass

    @abstractmethod
    def supports_thought(self) -> bool:
        """是否支持思考过程"""
        pass

    def unload(self):
        """释放模型资源"""
        if self.model:
            del self.model
            self.model = None
        if self.tokenizer:
            del self.tokenizer
            self.tokenizer = None

    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        return {
            "path": self.model_path,
            "device": self.device,
            "loaded": self.model is not None,
            "coordinates_range": self.get_coordinates_range(),
            "supports_thought": self.supports_thought(),
        }


__all__ = ["BaseModelAdapter"]