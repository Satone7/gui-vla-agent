"""
ROCm 兼容性工具模块

提供 AMD GPU (ROCm 7.1) 环境下的兼容性处理。
"""

import os
import logging
import warnings

logger = logging.getLogger(__name__)


def check_rocm_available() -> bool:
    """
    检查 ROCm 是否可用
    """
    try:
        import torch
        if torch.version.hip and torch.cuda.is_available():
            logger.info(f"ROCm 版本: {torch.version.hip}")
            logger.info(f"可用 GPU 数量: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                logger.info(f"GPU {i}: {torch.cuda.get_device_name(i)}")
            return True
    except ImportError:
        logger.warning("PyTorch 未安装")
    return False


def get_rocm_device() -> str:
    """
    获取 ROCm 设备标识
    """
    if check_rocm_available():
        return "cuda:0"
    return "cpu"


def configure_for_rocm():
    """
    配置 ROCm 环境参数

    包括：
    - 禁用 Flash Attention（ROCm 不支持）
    - 设置内存优化参数
    - 配置 HIP 相关环境变量
    """
    # 禁用 Flash Attention
    os.environ["DISABLE_FLASH_ATTN"] = "1"

    # 使用 SDPA 替代
    os.environ["ATTENTION_IMPLEMENTATION"] = "sdpa"

    # ROCm 内存优化
    os.environ["PYTORCH_HIP_ALLOC_CONF"] = "garbage_collection_threshold:0.6,max_split_size_mb:128"

    # 抑制 ROCm 相关警告
    warnings.filterwarnings("ignore", message=".*HIP.*")

    logger.info("ROCm 环境已配置")


def get_optimal_dtype_for_rocm() -> str:
    """
    获取 ROCm 环境下的最优数据类型

    AMD ROCm 对 bfloat16 有良好的支持。
    """
    try:
        import torch
        if torch.version.hip:
            # ROCm 5.0+ 对 bf16 支持良好
            return "torch.bfloat16"
    except:
        pass
    return "torch.float16"


def estimate_memory_usage(model_size: str, precision: str = "bf16") -> int:
    """
    估算模型显存需求（GB）

    Args:
        model_size: 模型大小标识（如 "7B", "2B"）
        precision: 精度类型

    Returns:
        预估显存需求（GB）
    """
    # 基础估算（参数量 × 每参数字节数）
    size_map = {
        "2B": 2,
        "7B": 7,
        "9B": 9,
        "9.6B": 9.6,
        "18B": 18,
        "72B": 72,
    }

    params = size_map.get(model_size, 7)

    precision_bytes = {
        "bf16": 2,
        "fp16": 2,
        "fp32": 4,
        "int8": 1,
        "int4": 0.5,
    }

    bytes_per_param = precision_bytes.get(precision, 2)

    # 模型权重占用
    model_memory = params * bytes_per_param

    # 推理时额外开销（约 20-30%）
    overhead = model_memory * 0.3

    # KV Cache（取决于序列长度，保守估计）
    kv_cache = 2  # GB

    total = model_memory + overhead + kv_cache

    return int(total)


def check_memory_available(required_gb: int) -> bool:
    """
    检查是否有足够的显存
    """
    try:
        import torch
        if torch.cuda.is_available():
            total_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            free_memory = (total_memory - torch.cuda.memory_allocated(0) / (1024**3))

            logger.info(f"显存总量: {total_memory:.1f} GB")
            logger.info(f"可用显存: {free_memory:.1f} GB")
            logger.info(f"需要显存: {required_gb} GB")

            return free_memory >= required_gb
    except:
        pass

    # 无法检测时保守返回 False
    return False


class ROCmModelWrapper:
    """
    ROCm 模型包装器

    自动处理 ROCm 环境下的特殊配置。
    """

    def __init__(self, model_class, model_path: str, **kwargs):
        """
        初始化包装器

        Args:
            model_class: 模型类
            model_path: 模型路径
            **kwargs: 其他参数
        """
        self.is_rocm = check_rocm_available()

        if self.is_rocm:
            configure_for_rocm()

            # 替换 Flash Attention 配置
            if "attn_implementation" in kwargs:
                if kwargs["attn_implementation"] == "flash_attention_2":
                    kwargs["attn_implementation"] = "sdpa"
                    logger.info("Flash Attention 已替换为 SDPA")

            # 设置最优数据类型
            if "torch_dtype" not in kwargs:
                kwargs["torch_dtype"] = eval(get_optimal_dtype_for_rocm())

        # 加载模型
        self.model = model_class.from_pretrained(model_path, **kwargs)

    def __getattr__(self, name):
        return getattr(self.model, name)

    def __call__(self, *args, **kwargs):
        return self.model(*args, **kwargs)


__all__ = [
    "check_rocm_available",
    "get_rocm_device",
    "configure_for_rocm",
    "get_optimal_dtype_for_rocm",
    "estimate_memory_usage",
    "check_memory_available",
    "ROCmModelWrapper",
]