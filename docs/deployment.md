# 部署指南

本指南详细介绍 GUI-VLA-Agent 在不同环境下的部署方案。

## 系统要求

### 最低要求
- Python 3.10+
- 8GB 系统内存
- 6GB GPU 显存（ShowUI-2B）

### 推荐配置
- Python 3.11+
- 16GB+ 系统内存
- NVIDIA GPU 16GB+ 或 AMD GPU 16GB+

---

## ROCm 环境部署（AMD GPU）

### 1. 检查 ROCm 环境

```bash
# 检查 ROCm 版本
rocminfo
/opt/rocm/bin/rocm-smi

# 确认版本为 7.1
cat /opt/rocm/.info/version
```

### 2. 安装 PyTorch ROCm 版本

```bash
# 安装 PyTorch for ROCm 7.1
pip install torch --index-url https://download.pytorch.org/whl/rocm7.1

# 验证安装
python -c "import torch; print(torch.version.hip); print(torch.cuda.is_available())"
```

### 3. 安装项目依赖

```bash
cd gui-vla-agent
pip install -r requirements.txt

# 注意：bitsandbytes 不支持 ROCm，量化需使用其他方案
```

### 4. 配置 ROCm 环境

```bash
# 设置环境变量
export DISABLE_FLASH_ATTN=1
export ATTENTION_IMPLEMENTATION=sdpa
export PYTORCH_HIP_ALLOC_CONF="garbage_collection_threshold:0.6,max_split_size_mb:128"
```

### 5. 下载模型

使用 HuggingFace 镜像（不经过代理）：

```bash
export HF_ENDPOINT=https://hf-mirror.com

# 下载 ShowUI-2B（推荐，显存需求最低）
huggingface-cli download showlab/ShowUI-2B --local-dir ~/Models/showui-2b

# 或下载 UI-TARS
huggingface-cli download ByteDance-Seed/UI-TARS-1.5-7B --local-dir ~/Models/ui-tars-1.5-7b
```

### 6. 运行测试

```bash
python examples/basic_usage.py
```

---

## CUDA 环境部署（NVIDIA GPU）

### 1. 安装 PyTorch CUDA 版本

```bash
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

### 2. 安装 Flash Attention（可选）

```bash
pip install flash-attn --no-build-isolation
```

### 3. 安装量化库（可选）

```bash
pip install bitsandbytes
pip install auto-gptq
```

### 4. 其他步骤同 ROCm

---

## CPU 环境部署

适用于无 GPU 或边缘设备场景：

```bash
# 安装 CPU 版本 PyTorch
pip install torch --index-url https://download.pytorch.org/whl/cpu

# 使用 ShowUI-2B + INT8 量化
# 推理速度较慢，但可运行
```

---

## Docker 部署

### ROCm Docker

```dockerfile
FROM rocm/pytorch:rocm7.1_ubuntu22.04_py3.11_pytorch

WORKDIR /app
COPY . .

RUN pip install -r requirements.txt

ENV DISABLE_FLASH_ATTN=1
ENV ATTENTION_IMPLEMENTATION=sdpa

CMD ["python", "src/scripts/run_agent.py"]
```

### CUDA Docker

```dockerfile
FROM nvidia/cuda:12.1-cudnn8-runtime-ubuntu22.04

RUN pip install torch --index-url https://download.pytorch.org/whl/cu121

WORKDIR /app
COPY . .

RUN pip install -r requirements.txt

CMD ["python", "src/scripts/run_agent.py"]
```

---

## 常见问题

### Q1: ROCm 环境下 Flash Attention 报错

**解决方案**：ROCm 不支持 Flash Attention，项目已自动使用 SDPA 替代。

### Q2: 显存不足

**解决方案**：
- 使用 ShowUI-2B（仅需 6GB）
- 启用 INT8 量化
- 减小 batch_size

### Q3: 模型下载失败

**解决方案**：
- 使用 HuggingFace 镜像 `HF_ENDPOINT=https://hf-mirror.com`
- 检查 ~/Models/ 目录是否已有模型

### Q4: 截图捕获失败

**解决方案**：
- 安装 pyautogui
- Linux 需安装 X11 相关依赖

---

## 性能优化建议

1. **推理加速**：使用 vLLM 批处理
2. **内存优化**：INT8 量化
3. **缓存利用**：保存截图和 Prompt 缓存
4. **异步处理**：多线程截图捕获