# GUI-VLA-Agent

**GUI Agent 视觉-语言-动作模型框架**

本项目提供统一的 GUI Agent 模型接口，支持多种 VLA 模型的部署、推理和微调。专为 AMD ROCm 环境（feax1）优化。

## 项目概述

GUI-VLA-Agent 是一个完整的 GUI 自动化解决方案，整合了当前最先进的 Vision-Language-Action (VLA) 模型，提供：

- **统一的模型接口**：支持 UI-TARS、ShowUI、SeeClick、CogAgent 等主流模型
- **标准化动作空间**：使用 [0, 1000] 归一化坐标，跨平台兼容
- **Thought → Action 格式**：支持模型思考过程，提升决策质量
- **ROCm 兼容性**：针对 AMD GPU 优化，替代 Flash Attention
- **完整 Agent 流程**：从截图捕获到动作执行的一站式解决方案

---

## 📊 模型对比分析

### 主流 GUI Agent VLA 模型对比

| 模型 | 开发者 | 模型大小 | 基座 VLM | 坐标范围 | 支持思考 | OSWorld | ScreenSpot-V2 | 显存需求 | 开源程度 |
|------|--------|---------|---------|---------|---------|---------|---------------|---------|---------|
| **UI-TARS-1.5-7B** | ByteDance | 7B | Qwen2.5-VL | [0,1000] | ✅ | **42.5%** | **94.2%** | 18GB | 模型开源 |
| **UI-TARS-1.5** | ByteDance | 未知 | Qwen2.5-VL | [0,1000] | ✅ | 42.5% | - | >40GB | 仅 API |
| **ShowUI-2B** | NUS/Microsoft | 2B | Qwen2-VL | [0,1000] | ✅ | - | 91.6% | **6GB** | 完全开源 |
| **SeeClick** | NJU | 9.6B | Qwen-VL | [0,1] | ❌ | - | 53.4% | 20GB | 完全开源 |
| **CogAgent-9B** | THUDM | 9B | GLM-4V | [0,1000] | ✅ | 38.1% | 78.0% | 29GB | 完全开源 |
| **OS-Atlas** | OSU-NLP | 未知 | Qwen2-VL | [0,1000] | ✅ | SOTA | - | 未知 | 完全开源 |
| **OmniParser** | Microsoft | 0.5B | Florence-2 | [0,1] | ❌ | - | 39.5%* | 4GB | 完全开源 |

*OmniParser 是 GUI 解析工具而非完整 Agent，ScreenSpotPro 结果

### 详细特性对比

#### 1. UI-TARS (ByteDance)

| 特性 | 详情 |
|------|------|
| **模型架构** | 基于 Qwen2.5-VL，通过强化学习增强推理能力 |
| **动作空间** | click, double_click, drag, scroll, type, hotkey, wait, finished |
| **坐标表示** | 绝对坐标 [0, 1000]，需转换为像素坐标执行 |
| **特色功能** | Thought → Action 推理链，OSWorld SOTA 性能 |
| **训练数据** | 大规模 GUI 操作轨迹数据，包含 200+ 游戏任务 |
| **性能表现** | OSWorld 42.5% (100步), WebVoyager 84.8%, AndroidWorld 64.2% |
| **部署需求** | 7B 模型需 18GB+ 显存，INT8 可降至 15GB |
| **开源状态** | 7B 模型已开源，更大版本仅通过 API 提供 |

#### 2. ShowUI (NUS/Microsoft)

| 特性 | 详情 |
|------|------|
| **模型架构** | 基于 Qwen2-VL-2B，轻量级设计 |
| **动作空间** | 与 UI-TARS 类似 |
| **坐标表示** | [0, 1000] 归一化坐标 |
| **特色功能** | **UI-Guided Token Selection**：将 1296 个 patch 降至 167 个 token |
| **训练数据** | ShowUI-desktop-8K 数据集 |
| **性能表现** | ScreenSpot-V2 91.6%，CVPR 2025 接收 |
| **部署需求** | **仅需 6GB 显存**，适合低端 GPU |
| **开源状态** | 完全开源，包含训练代码和数据 |

#### 3. SeeClick (NJU)

| 特性 | 详情 |
|------|------|
| **模型架构** | 基于 Qwen-VL-Chat (9.6B) |
| **动作空间** | 专注 GUI Grounding，仅输出坐标点 |
| **坐标表示** | 归一化坐标 [0, 1] |
| **特色功能** | ScreenSpot 基准创建者，专注定位能力 |
| **训练数据** | 首个开源大规模 Web GUI Grounding 数据 |
| **性能表现** | ScreenSpot 53.4%，ACL 2024 接收 |
| **部署需求** | 20GB 显存 (BF16) |
| **开源状态** | 完全开源，包含数据收集工具 |

#### 4. CogAgent (THUDM)

| 特性 | 详情 |
|------|------|
| **模型架构** | 基于 GLM-4V-9B，中英双语支持 |
| **动作空间** | CLICK, TYPE, SCROLL_DOWN/UP，bbox 格式输出 |
| **坐标表示** | [0, 1000]，输出边界框 [[left, top, right, bottom]] |
| **特色功能** | 多平台支持（WIN/Mac/Mobile），多种输出格式 |
| **训练数据** | 大规模中英文 GUI 数据 |
| **性能表现** | OSWorld 38.1%，ScreenSpot 78.0%，CVPR 2024 Highlight |
| **部署需求** | 29GB 显存 (BF16)，INT4 需 8GB |
| **开源状态** | 完全开源，已集成到 GLM-PC 产品 |

#### 5. OS-Atlas (OSU-NLP)

| 特性 | 详情 |
|------|------|
| **模型架构** | 统一动作理解框架，整合 grounding + navigation |
| **动作空间** | 统一的动作表示，支持多种任务类型 |
| **坐标表示** | [0, 1000] |
| **特色功能** | 统一框架设计，Grounding 和 Navigation 任务无缝切换 |
| **性能表现** | NeurIPS 2024，多个基准 SOTA |
| **开源状态** | 完全开源 |

#### 6. OmniParser (Microsoft)

| 特性 | 详情 |
|------|------|
| **模型架构** | YOLO 检测 + Florence-2 描述 |
| **功能定位** | GUI 元素解析工具，非完整 Agent |
| **坐标表示** | 边界框 + 元素描述 |
| **特色功能** | 检测交互区域，预测元素是否可交互 |
| **性能表现** | ScreenSpotPro 39.5% (V2) |
| **部署需求** | 仅需 4GB 显存 |
| **开源状态** | 完全开源，配合 OmniTool 使用 |

---

## 🏗️ 架构设计

### 从 OpenVLA 到 GUI-VLA 的映射

OpenVLA 是机器人领域的 VLA 模型范式，GUI-VLA 延续了其核心设计思路：

| OpenVLA 概念 | GUI-VLA 映射 |
|--------------|--------------|
| 视觉编码器 | 截图 + 元素检测 |
| 语言模型 | 任务指令 + 上下文 |
| 动作 Tokenizer | 动作空间编码 |
| 动作维度 (7D) | GUI 动作（click, type 等） |
| 模型输出 | Thought + Action |

### 本项目架构

```
┌─────────────────────────────────────────────────────────┐
│                    GUI-VLA-Agent                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐ │
│  │ ScreenObs.  │───▶│  Inference  │───▶│  Executor   │ │
│  │   截图捕获   │    │   模型推理   │    │   动作执行   │ │
│  └─────────────┘    └─────────────┘    └─────────────┘ │
│        │                  │                  │        │
│        ▼                  ▼                  ▼        │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐ │
│  │ UI Detector │    │PromptTempl. │    │ CoordConv.  │ │
│  │   元素检测   │    │   提示模板   │    │   坐标转换   │ │
│  └─────────────┘    └─────────────┘    └─────────────┘ │
│                                                         │
├─────────────────────────────────────────────────────────┤
│                    Model Layer                          │
│  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌─────────┐ │
│  │ UI-TARS   │ │  ShowUI   │ │ SeeClick  │ │CogAgent │ │
│  └───────────┘ └───────────┘ └───────────┘ └─────────┘ │
├─────────────────────────────────────────────────────────┤
│                    ROCm Layer                           │
│  ┌───────────────────────────────────────────────────┐ │
│  │  SDPA (替代 Flash Attention) + BF16 推理优化       │ │
│  └───────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### 动作空间设计

采用 UI-TARS 的设计思路，使用 [0, 1000] 归一化坐标：

```python
# 鼠标操作
click(x,y)              # 单击 (x,y ∈ [0,1000])
double_click(x,y)       # 双击
right_click(x,y)        # 右键点击
drag(x1,y1,x2,y2)       # 拖拽
hover(x,y)              # 悬停
scroll(x,y,direction,count)  # 滚动

# 键盘操作
hotkey(key1,key2,...)   # 组合键，如 hotkey(ctrl,c)
type(text)              # 输入文本
press(key)              # 单键按下

# 控制操作
wait(seconds)           # 等待
finished()              # 任务完成
call_user()             # 请求用户介入
```

### Prompt 模板设计

支持 Thought → Action 格式：

```python
SYSTEM_PROMPT = """
你是一个专业的 GUI 操作助手...

当前任务: {task}
历史步骤: {history}
平台: {platform}

请先思考（Thought）当前状态和下一步操作，
然后执行动作（Action）。
"""

RESPONSE_FORMAT = """
Thought: 需要点击搜索框输入查询内容
Action: click(start_box='(500,100)')
"""
```

---

## 🚀 技术选型建议

### 根据硬件选择模型

| 硬件配置 | 推荐模型 | 原因 |
|---------|---------|------|
| **低端 GPU (8GB)** | ShowUI-2B | 最小显存需求，性能出色 |
| **中端 GPU (16-24GB)** | UI-TARS-1.5-7B | 平衡性能与资源，OSWorld SOTA |
| **高端 GPU (32GB+)** | CogAgent-9B | 中英双语，多平台支持 |
| **CPU/边缘设备** | ShowUI-2B + int8 | 量化后可 CPU 推理 |

### 根据任务选择模型

| 任务类型 | 推荐模型 | 原因 |
|---------|---------|------|
| **桌面自动化** | UI-TARS / CogAgent | OSWorld 性能领先 |
| **网页导航** | UI-TARS / ShowUI | WebVoyager 性能优秀 |
| **移动端操作** | CogAgent | Mobile 平台专门优化 |
| **元素定位** | SeeClick / OmniParser | 专注 Grounding 能力 |
| **轻量部署** | ShowUI-2B | 2B 参数，推理快速 |

### ROCm 环境特别建议

针对 AMD ROCm 7.1 环境：

1. **首选 ShowUI-2B**：最小显存需求，ROCm 适配容易
2. **替代方案**：UI-TARS-1.5-7B + INT8 量化
3. **注意事项**：
   - Flash Attention 不支持，使用 SDPA 替代
   - BF16 精度支持良好
   - 需设置 `DISABLE_FLASH_ATTN=1`

---

## 🔧 部署方案

### feax1 (ROCm 7.1) 部署指南

#### 1. 环境准备

```bash
# 检查 ROCm 环境
rocminfo
/opt/rocm/bin/rocm-smi

# 安装 PyTorch ROCm 版本
pip install torch --index-url https://download.pytorch.org/whl/rocm7.1
```

#### 2. 安装依赖

```bash
cd gui-vla-agent
pip install -r requirements.txt
```

#### 3. 下载模型

```bash
# 检查 ~/Models/ 是否已有模型
ls ~/Models/

# 使用 HuggingFace 镜像下载（不经过代理）
export HF_ENDPOINT=https://hf-mirror.com

# 下载 ShowUI-2B（推荐）
huggingface-cli download showlab/ShowUI-2B --local-dir ~/Models/showui-2b

# 或下载 UI-TARS
huggingface-cli download ByteDance-Seed/UI-TARS-1.5-7B --local-dir ~/Models/ui-tars-1.5-7b
```

#### 4. 运行推理

```python
from gui_vla import InferenceEngine, ActionSpace

# 创建推理引擎（自动检测 ROCm）
engine = InferenceEngine(
    model_name="showui-2b",
    local_path="~/Models/showui-2b"
)

# 执行推理
thought, action = engine.run_inference(
    task="打开浏览器并搜索 Python 教程",
    image_path="screenshot.png",
    platform="WIN"
)

# 转换为可执行代码
pyautogui_code = action.to_pyautogui_code(1920, 1080)
print(pyautogui_code)  # pyautogui.click(96, 108)
```

### 显存优化策略

```python
# INT8 量化（减少显存约 50%）
engine = InferenceEngine(model_name="ui-tars-1.5-7b", precision="int8")

# 清理显存
engine.loader.unload_model()
```

---

## 📚 微调方案

### 数据准备

```python
# 收集自己的操作轨迹
from gui_vla.utils import capture_sequence

screenshots = capture_sequence(
    output_dir="data/training/my_task",
    interval=0.5,
    count=100
)

# 标注数据（使用 ShowUI 提供的工具）
# 参考: https://github.com/showlab/ShowUI/blob/main/recaption.ipynb
```

### LoRA 微调

```bash
# 配置 LoRA 参数
python src/scripts/finetune.py \
    --model_name showui-2b \
    --data_path data/training/my_task.json \
    --output_path models/my_finetuned \
    --lora_rank 16 \
    --learning_rate 3e-5 \
    --epochs 3 \
    --batch_size 1 \
    --gradient_accumulation 8
```

### 微调脚本示例

```python
# 使用 ShowUI 的训练框架
# 参考: https://github.com/showlab/ShowUI/blob/main/TRAIN.md

from transformers import TrainingArguments
from peft import LoraConfig

lora_config = LoraConfig(
    r=16,  # LoRA rank
    lora_alpha=32,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05,
)

training_args = TrainingArguments(
    output_dir="models/finetuned",
    num_train_epochs=3,
    per_device_train_batch_size=1,
    gradient_accumulation_steps=8,
    learning_rate=3e-5,
    bf16=True,  # ROCm 支持 BF16
    logging_steps=10,
    save_steps=500,
)
```

---

## 📖 项目结构

```
gui-vla-agent/
├── README.md              # 本文档
├── docs/
│   ├── architecture.md    # 架构设计详细文档
│   ├── action_space.md    # 动作空间设计文档
│   ├── models_survey.md   # 模型调研报告
│   └── deployment.md      # 部署指南
├── src/
│   ├── gui_vla/           # 核心模块
│   │   ├── action_space.py    # 动作空间定义
│   │   ├── prompt_template.py # 提示词模板
│   │   ├── model_loader.py    # 模型加载器
│   │   ├── inference.py       # 推理引擎
│   │   ├── utils/             # 工具模块
│   │   │   ├── rocm_compat.py # ROCm 兼容性
│   │   │   ├── coordinates.py # 坐标转换
│   │   │   └── image_utils.py # 图像处理
│   │   └── models/           # 模型适配器
│   │   │   ├── uitars.py
│   │   │   ├── showui.py
│   │   │   ├── seeclick.py
│   │   │   └── cogagent.py
│   ├── agents/            # Agent 模块
│   │   ├── gui_agent.py       # 主 Agent 类
│   │   ├── executor.py        # 动作执行器
│   │   └── observer.py        # 屏幕观察器
│   └── scripts/           # 实用脚本
├── configs/               # 配置文件
├── tests/                 # 测试文件
├── examples/              # 使用示例
├── requirements.txt       # 依赖列表
└── setup.py               # 安装脚本
```

---

## 📄 参考文献

- [UI-TARS: Pioneering Automated GUI Interaction with Native Agents](https://arxiv.org/abs/2501.12326)
- [ShowUI: One Vision-Language-Action Model for GUI Visual Agent](https://arxiv.org/abs/2411.17465)
- [SeeClick: Harnessing GUI Grounding for Advanced Visual GUI Agents](https://arxiv.org/abs/2401.10935)
- [CogAgent: A Vision-Language-Action Model for GUI Agents](https://arxiv.org/abs/2312.08914)
- [OS-Atlas: A Unified Action Understanding Framework for GUI Agents](https://arxiv.org/abs/2410.23218)
- [OmniParser for Pure Vision Based GUI Agent](https://arxiv.org/abs/2408.00203)

---

## 📜 许可证

本项目采用 MIT 许可证。各模型遵循其原始许可证：
- UI-TARS: Apache 2.0
- ShowUI: MIT
- SeeClick: Apache 2.0
- CogAgent: Apache 2.0
- OmniParser: AGPL (检测模型) + MIT (描述模型)

---

## 🙏 致谢

感谢以下开源项目的贡献：
- ByteDance UI-TARS 团队
- NUS Show Lab (ShowUI)
- NJU SeeClick 团队
- THUDM CogAgent 团队
- OSU-NLP (OS-Atlas)
- Microsoft OmniParser 团队
- Qwen Team (基座模型)