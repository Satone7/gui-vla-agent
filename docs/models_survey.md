# 模型调研报告

本文档汇总 GUI Agent 领域主流 VLA 模型的调研结果。

## 调研目标

调研 6 个主流 GUI Agent VLA 模型，分析其：

1. 模型架构和基座 VLM
2. 动作空间和坐标表示
3. 训练数据和性能表现
4. 开源状态和部署需求

## 模型汇总

### 1. UI-TARS (ByteDance)

**基本信息**
- 论文：[UI-TARS: Pioneering Automated GUI Interaction with Native Agents](https://arxiv.org/abs/2501.12326)
- 开发者：ByteDance Seed Team
- 发布时间：2025.01（论文），2025.04（开源）

**技术架构**
- 基座模型：Qwen2.5-VL-7B
- 模型规模：7B（开源），更大版本仅 API
- 训练方法：强化学习增强推理能力

**动作空间**
- 坐标范围：[0, 1000]
- 输出格式：Thought → Action
- 支持动作：click, double_click, drag, scroll, type, hotkey, wait, finished

**性能表现**
| Benchmark | Score | 备注 |
|-----------|-------|------|
| OSWorld (100步) | 42.5% | SOTA |
| WebVoyager | 84.8% | |
| AndroidWorld | 64.2% | SOTA |
| ScreenSpot-V2 | 94.2% | SOTA |
| ScreenSpotPro | 61.6% | SOTA |

**部署需求**
- BF16：18GB 显存
- INT8：15GB 显存
- INT4：8GB 显存（性能损失明显）

**开源状态**
- 7B 模型：完全开源（HuggingFace）
- 更大版本：仅通过 API 提供
- Desktop 工具：开源（UI-TARS-desktop）

---

### 2. ShowUI (NUS/Microsoft)

**基本信息**
- 论文：[ShowUI: One Vision-Language-Action Model for GUI Visual Agent](https://arxiv.org/abs/2411.17465)
- 开发者：NUS Show Lab + Microsoft
- 发布时间：2024.11
- 会议：CVPR 2025

**技术架构**
- 基座模型：Qwen2-VL-2B
- 模型规模：2B（轻量级）
- 特色技术：UI-Guided Token Selection

**动作空间**
- 坐标范围：[0, 1000]
- 输出格式：Thought → Action
- 支持动作：完整动作空间

**特色技术：UI-Guided Token Selection**

将 1296 个图像 patch 通过 UI 图结构减少到约 167 个 token：
- 减少计算量约 87%
- 提高推理效率
- 保留关键 UI 元素信息

**性能表现**
| Benchmark | Score |
|-----------|-------|
| ScreenSpot-V2 | 91.6% |
| 前作基准 | 良好 |

**部署需求**
- BF16：仅需 6GB 显存
- 量化：可降至更低
- vLLM：支持批处理加速

**开源状态**
- 完全开源
- 包含训练代码和数据
- 提供 API 调用示例

---

### 3. SeeClick (NJU)

**基本信息**
- 论文：[SeeClick: Harnessing GUI Grounding for Advanced Visual GUI Agents](https://arxiv.org/abs/2401.10935)
- 开发者：南京大学
- 发布时间：2024.01
- 会议：ACL 2024

**技术架构**
- 基座模型：Qwen-VL-Chat
- 模型规模：9.6B
- 定位：专注 GUI Grounding

**动作空间**
- 坐标范围：[0, 1]（归一化）
- 输出格式：仅坐标点，无 Thought
- 支持动作：仅定位输出

**ScreenSpot 基准**

SeeClick 创建了首个专门的 GUI Grounding 基准：
- 1200+ 测试样本
- 5 个平台：iOS, Android, macOS, Windows, Web
- 2 种元素类型：Text, Icon/Widget

**性能表现**
| Benchmark | Score |
|-----------|-------|
| ScreenSpot | 53.4% |
| Mobile Text | 78.0% |
| Desktop Text | 72.2% |

**训练数据**
- 首个开源大规模 Web GUI Grounding 数据
- 来自 Common Crawl 的网页数据

**部署需求**
- BF16：约 20GB 显存

**开源状态**
- 完全开源
- 包含训练和评估代码
- 包含数据收集工具

---

### 4. CogAgent (THUDM)

**基本信息**
- 论文：[CogAgent: A Vision-Language-Action Model for GUI Agents](https://arxiv.org/abs/2312.08914)
- 开发者：清华大学 KEG 实验室
- 发布时间：2023.12（初版），2024.12（新版）
- 会议：CVPR 2024 Highlight (Top 3%)

**技术架构**
- 基座模型：GLM-4V-9B
- 模型规模：9B
- 特色：中英双语支持

**动作空间**
- 坐标范围：[0, 1000]
- 输出格式：边界框 [[left, top, right, bottom]]
- 支持动作：CLICK, TYPE, SCROLL_DOWN, SCROLL_UP
- 多种输出格式：Action-Operation-Sensitive 等

**多平台支持**
- Windows 10, 11
- macOS 14, 15
- Android 13, 14, 15

**性能表现**
| Benchmark | Score |
|-----------|-------|
| OSWorld | 38.1% |
| ScreenSpot | 78.0% |
| OmniAct | 良好 |

**部署需求**
- BF16：29GB 显存
- INT8：15GB 显存
- INT4：8GB 显存（不推荐）

**开源状态**
- 完全开源
- 已集成到 GLM-PC 产品

---

### 5. OS-Atlas (OSU-NLP)

**基本信息**
- 论文：[OS-Atlas: A Unified Action Understanding Framework for GUI Agents](https://arxiv.org/abs/2410.23218)
- 开发者：Ohio State University NLP Lab
- 发布时间：2024.10
- 会议：NeurIPS 2024

**技术架构**
- 基座模型：Qwen2-VL
- 特色：统一框架设计

**动作空间**
- 坐标范围：[0, 1000]
- 统一动作空间：整合 grounding + navigation

**核心创新**
- 统一的动作理解框架
- Grounding 和 Navigation 任务无缝切换
- 高效的多任务处理

**性能表现**
- 多基准 SOTA
- 具体分数待补充

**开源状态**
- 完全开源
- GitHub: x-OS-Atlas/OS-Atlas

---

### 6. OmniParser (Microsoft)

**基本信息**
- 论文：[OmniParser for Pure Vision Based GUI Agent](https://arxiv.org/abs/2408.00203)
- 开发者：Microsoft Research
- 发布时间：2024.08

**技术架构**
- 检测模型：YOLO（AGPL 许可）
- 描述模型：Florence-2（MIT 许可）
- 功能定位：GUI 解析工具

**输出格式**
- 边界框 + 元素描述
- 可交互性预测

**版本演进**
- V1：基础检测
- V1.5：细粒度图标检测 + 交互性预测
- V2：ScreenSpotPro 39.5%

**部署需求**
- 仅需 4GB 显存
- 轻量级设计

**开源状态**
- 完全开源
- 配合 OmniTool 使用

---

## 对比总结

| 特性 | UI-TARS | ShowUI | SeeClick | CogAgent | OS-Atlas | OmniParser |
|------|---------|--------|----------|----------|----------|------------|
| 模型大小 | 7B | 2B | 9.6B | 9B | 未知 | 0.5B |
| 显存需求 | 18GB | **6GB** | 20GB | 29GB | 未知 | **4GB** |
| 坐标范围 | [0,1000] | [0,1000] | [0,1] | [0,1000] | [0,1000] | bbox |
| Thought支持 | ✅ | ✅ | ❌ | ✅ | ✅ | ❌ |
| OSWorld | **42.5%** | - | - | 38.1% | SOTA | - |
| ScreenSpot | **94.2%** | 91.6% | 53.4% | 78.0% | SOTA | 39.5%* |
| 开源程度 | 模型开源 | 完全 | 完全 | 完全 | 完全 | 完全 |

## 推荐建议

### 根据硬件

- **低端 GPU (≤8GB)**：ShowUI-2B 或 OmniParser
- **中端 GPU (16-24GB)**：UI-TARS-1.5-7B
- **高端 GPU (≥32GB)**：CogAgent-9B 或 SeeClick

### 根据任务

- **桌面自动化**：UI-TARS 或 CogAgent
- **元素定位**：SeeClick 或 OmniParser
- **轻量部署**：ShowUI-2B
- **双语场景**：CogAgent