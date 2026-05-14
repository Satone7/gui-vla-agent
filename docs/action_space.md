# 动作空间设计文档

本文档详细描述 GUI-VLA-Agent 的动作空间设计。

## 设计原则

### 1. 归一化坐标

使用 [0, 1000] 归一化坐标范围，主要优势：

- **分辨率无关**：同一坐标在不同分辨率下语义一致
- **模型友好**：整数范围便于模型学习和输出
- **跨平台兼容**：桌面端、移动端统一表示

**示例**：
```
归一化坐标 (500, 500) 在不同分辨率下的像素位置：
- 1920x1080 → (960, 540)  # 屏幕中心
- 2560x1440 → (1280, 720) # 屏幕中心
- 1366x768  → (683, 384)  # 屏幕中心
```

### 2. 动作抽象

动作设计遵循以下原则：

- **原子性**：每个动作执行一个明确的操作
- **可组合**：复杂任务通过动作序列实现
- **可验证**：动作执行结果可检测

## 动作类型详解

### 鼠标操作

#### click(x, y)
单击指定坐标位置。

```python
# 示例
Action: click(start_box='(500,100)')
# 执行
pyautogui.click(960, 108)  # 在 1920x1080 分辨率下
```

#### double_click(x, y)
双击指定坐标位置。

```python
Action: double_click(start_box='(200,300)')
# 常用于打开文件/文件夹
```

#### right_click(x, y)
右键点击指定坐标。

```python
Action: right_click(start_box='(500,500)')
# 弹出上下文菜单
```

#### drag(x1, y1, x2, y2)
从起点拖拽到终点。

```python
Action: drag(start_box='(100,200)', end_box='(500,600)')
# 执行
pyautogui.moveTo(192, 216)  # 起点
pyautogui.dragTo(960, 648)  # 终点
```

#### hover(x, y)
鼠标悬停（不点击）。

```python
Action: hover(start_box='(300,400)')
# 用于触发悬停效果、显示提示信息
```

#### scroll(x, y, direction, count)
在指定位置滚动。

```python
Action: scroll(start_box='(500,500)', direction='down', count=3)
# 向下滚动 3 次
```

### 键盘操作

#### hotkey(key1, key2, ...)
组合键操作。

```python
Action: hotkey(key1='ctrl', key2='c')  # 复制
Action: hotkey(key1='ctrl', key2='v')  # 粘贴
Action: hotkey(key1='ctrl', key2='alt', key3='delete')
```

#### type(text)
输入文本内容。

```python
Action: type(text='Hello World')
# 执行
pyautogui.typewrite('Hello World')
```

#### press(key)
按下单个按键。

```python
Action: press(key='enter')
Action: press(key='escape')
```

### 控制操作

#### wait(seconds)
等待指定时间。

```python
Action: wait(seconds=2)  # 等待 2 秒
# 用于页面加载、动画等待等场景
```

#### finished()
标记任务完成。

```python
Action: finished()
# 终止任务执行循环
```

#### call_user()
请求用户介入。

```python
Action: call_user()
# 当 Agent 无法继续时，暂停并请求用户帮助
```

## 移动端特有动作

移动端支持额外的动作类型：

```python
# 长按
long_press(x, y)  # 长按指定位置

# 系统按键
press_home()  # 返回主屏幕
press_back()  # 返回键

# 应用操作
open_app(app_name)  # 打开指定应用
```

## 坐标格式转换

### UI-TARS 格式

```python
click(start_box='(500,100)')
drag(start_box='(100,200)', end_box='(500,600)')
```

### CogAgent 格式

使用边界框表示：

```python
CLICK(box=[[495,95,505,105]], element_info='搜索框')
TYPE(box=[[0,0,1000,1000]], text='查询内容', element_info='')
SCROLL_DOWN(box=[[500,500,600,600]], step_count=5, element_info='[None]')
```

### SeeClick 格式

归一化坐标 [0, 1]：

```python
# 输出格式
(0.5, 0.1)  # 对应 UI-TARS 的 (500, 100)
```

## 动作解析

从模型输出解析动作：

```python
def parse_action(response):
    """
    输入: "click(start_box='(500,100)')"
    输出: Action(
        action_type=ActionType.CLICK,
        coordinates=[Coordinate(500, 100)]
    )
    """
    # 1. 识别动作类型
    # 2. 提取参数
    # 3. 创建 Action 对象
```

## 动作执行流程

```python
def execute_action(action, screen_width, screen_height):
    # 1. 获取像素坐标
    x_pixel, y_pixel = action.coordinates[0].to_pixel(screen_width, screen_height)

    # 2. 执行对应操作
    if action.action_type == ActionType.CLICK:
        pyautogui.click(x_pixel, y_pixel)

    # 3. 记录结果
    return {"success": True, "message": "点击完成"}
```

## 安全考虑

### 敏感动作标记

```python
SENSITIVE_ACTIONS = ["hotkey", "type"]
# 这些动作可能影响系统状态，需要额外验证
```

### 动作限制

```python
MAX_CONTINUOUS_ACTIONS = 50  # 连续动作上限
ACTION_TIMEOUT = 5  # 单动作超时（秒）
```

## 未来扩展

可能的扩展动作类型：

- `screenshot(region)` - 截取指定区域
- `ocr(region)` - 文字识别
- `drag_drop(file, target)` - 文件拖放
- `voice_command(command)` - 语音命令