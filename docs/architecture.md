# 架构设计文档

本文档详细描述 GUI-VLA-Agent 的架构设计。

## 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        Application Layer                        │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                      GUIAgent                              │ │
│  │  - 任务管理                                                │ │
│  │  - 状态跟踪                                                │ │
│  │  - 回调机制                                                │ │
│  └───────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│                        Service Layer                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐ │
│  │ Observer    │  │ Inference   │  │ Executor                │ │
│  │ - 截图捕获  │  │ - Prompt 构建│  │ - 动作执行              │ │
│  │ - 变化检测  │  │ - 模型推理  │  │ - 坐标转换              │ │
│  │ - 元素定位  │  │ - 响应解析  │  │ - 安全控制              │ │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│                        Model Layer                              │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                    ModelLoader                             │ │
│  │  - 模型发现                                                │ │
│  │  - ROCm 适配                                               │ │
│  │  - 精度配置                                                │ │
│  └───────────────────────────────────────────────────────────┘ │
│  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌─────────────────┐ │
│  │ UI-TARS   │ │ ShowUI    │ │ SeeClick  │ │ CogAgent        │ │
│  │ Adapter   │ │ Adapter   │ │ Adapter   │ │ Adapter         │ │
│  └───────────┘ └───────────┘ └───────────┘ └─────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│                        Platform Layer                           │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                    ROCm Compatibility                     │ │
│  │  - SDPA 替代 Flash Attention                              │ │
│  │  - BF16 精度支持                                          │ │
│  │  - 内存优化                                               │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## 核心模块设计

### 1. ActionSpace

动作空间模块定义了所有可执行的动作类型：

```python
class ActionType(Enum):
    # 鼠标操作
    CLICK = "click"
    DOUBLE_CLICK = "double_click"
    RIGHT_CLICK = "right_click"
    DRAG = "drag"
    HOVER = "hover"
    SCROLL = "scroll"

    # 键盘操作
    HOTKEY = "hotkey"
    TYPE = "type"
    PRESS = "press"

    # 控制
    WAIT = "wait"
    FINISHED = "finished"
    CALL_USER = "call_user"
```

### 2. Coordinate

坐标系统使用 [0, 1000] 归一化范围：

```python
@dataclass
class Coordinate:
    x: int  # [0, 1000]
    y: int  # [0, 1000]

    def to_pixel(width, height):
        # 转换为像素坐标
        return (x * width / 1000, y * height / 1000)

    def from_pixel(x_pixel, y_pixel, width, height):
        # 从像素坐标创建
        return Coordinate(x_pixel * 1000 / width, y_pixel * 1000 / height)
```

### 3. PromptTemplate

支持多种提示词格式：

```python
class PromptType(Enum):
    COMPUTER_USE = "computer_use"  # 桌面端
    MOBILE_USE = "mobile_use"      # 移动端
    GROUNDING = "grounding"        # 仅定位
    NAVIGATION = "navigation"      # 网页导航
```

### 4. InferenceEngine

推理引擎封装模型调用：

```python
class InferenceEngine:
    def run_inference(task, image_path, platform):
        # 1. 构建提示词
        prompt = PromptTemplate.build_prompt_with_history(task, history)

        # 2. 预处理图像
        image = preprocess_image(image_path)

        # 3. 调用模型
        response = model.generate(prompt, image)

        # 4. 解析响应
        thought, action = parse_response(response)

        return thought, action
```

## ROCm 兼容性设计

AMD ROCm 7.1 环境的适配策略：

1. **Flash Attention 替代**：使用 SDPA (Scaled Dot Product Attention)
2. **精度支持**：BF16 支持良好，推荐使用
3. **内存管理**：配置 `PYTORCH_HIP_ALLOC_CONF`
4. **检测机制**：自动识别 ROCm 环境

```python
def configure_for_rocm():
    os.environ["DISABLE_FLASH_ATTN"] = "1"
    os.environ["ATTENTION_IMPLEMENTATION"] = "sdpa"
    os.environ["PYTORCH_HIP_ALLOC_CONF"] = "garbage_collection_threshold:0.6"
```

## 数据流设计

任务执行的完整数据流：

```
用户任务 → Prompt 构建 → 截图捕获 → 图像预处理 → 模型推理 → 响应解析 → 坐标转换 → 动作执行 → 反馈收集
    ↑                                                                                    │
    └────────────────────────────────────────────────────────────────────────────────────┘
                                     (循环直到任务完成)
```

## 扩展设计

### 添加新模型

1. 在 `src/gui_vla/models/` 创建新的适配器文件
2. 继承 `BaseModelAdapter` 类
3. 实现必要的方法：`load()`, `preprocess()`, `generate()`, `parse_action()`
4. 在 `ModelConfig.SUPPORTED_MODELS` 中注册

### 添加新动作

1. 在 `ActionType` 枚举中添加新类型
2. 在 `Action` 类中添加相应属性
3. 更新 `to_ui_tars_format()` 方法
4. 在 `ActionExecutor` 中实现执行逻辑

## 性能优化

1. **推理加速**：使用 vLLM 进行批处理推理
2. **内存优化**：INT8/INT4 量化
3. **缓存机制**：Prompt 缓存、模型缓存
4. **并行处理**：多截图并行分析