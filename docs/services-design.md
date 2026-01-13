# 服务层设计文档

本文档详细说明 RF4 Smart Assistant 服务层的设计决策和实现细节。

## 1. 服务层概述

### 1.1 服务职责划分

| 服务 | 职责 | 依赖 |
|------|------|------|
| Window | 游戏窗口管理 | win32gui, pyautogui |
| Detection | 游戏状态检测 | pyautogui, opencv |
| OCR | 文本识别 | easyocr, mss, opencv |
| Player | 输入模拟 | pyautogui, pynput |

### 1.2 设计原则

1. **可选依赖**：核心库缺失时能降级运行
2. **单一职责**：每个服务只做一件事
3. **无状态**：服务不保存业务状态，只保存技术状态
4. **可测试**：通过依赖注入支持 Mock

---

## 2. Window 服务

### 2.1 功能需求

- 检测游戏是否运行
- 获取游戏窗口句柄
- 激活游戏窗口
- 获取窗口尺寸和分辨率

### 2.2 设计决策

#### 决策 1：win32gui 可选

**问题**：`win32gui` 仅在 Windows 可用，如何支持跨平台开发？

**方案**：
```python
try:
    import win32gui
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    logger.warning("win32gui not available")
```

**结果**：
- Windows：完整功能
- 其他平台：降级运行，日志警告

#### 决策 2：窗口标题匹配

**问题**：游戏窗口标题可能因版本变化

**方案**：使用部分匹配
```python
GAME_TITLE = "Russian Fishing 4"

def _find_game_window():
    # 使用 EnumWindows 枚举所有窗口
    # 标题包含 GAME_TITLE 即匹配
```

#### 决策 3：分辨率偏移量表

**背景**：游戏 UI 元素位置因分辨率而异

**方案**：
```python
RESOLUTION_OFFSETS = {
    "2560x1440": {"fish_icon_x": 100, ...},
    "1920x1080": {"fish_icon_x": 80, ...},
    "1600x900": {"fish_icon_x": 60, ...},
    ...
}
```

**来源**：继承自 RF4S 项目的已验证数据

### 2.3 接口设计

```python
class Window:
    def is_game_running(self) -> bool
    def activate_game_window(self) -> bool
    def get_resolution(self) -> Tuple[int, int]
    def get_resolution_str(self) -> str
    def get_window_rect(self) -> Tuple[int, int, int, int]
    def take_screenshot(self) -> Optional[np.ndarray]
```

---

## 3. Detection 服务

### 3.1 功能需求

- 检测鱼咬钩状态
- 检测收线完成
- 检测线缠绕/断裂
- 检测摩擦制动状态
- 检测玩家状态（能量、饥饿）

### 3.2 设计决策

#### 决策 1：像素检测 vs 图像匹配

**分析**：

| 方法 | 速度 | 准确性 | 适用场景 |
|------|------|--------|----------|
| 像素颜色 | 快 | 高（固定位置） | 状态指示器 |
| 模板匹配 | 慢 | 中 | 可变位置图标 |

**方案**：优先使用像素检测，图标识别使用模板匹配

#### 决策 2：坐标计算

**问题**：不同分辨率的 UI 位置不同

**方案**：基于分辨率的相对坐标
```python
def _get_fish_icon_position(self) -> Tuple[int, int]:
    base_x = 1234  # 基准分辨率的 X
    base_y = 567   # 基准分辨率的 Y
    
    # 应用分辨率偏移
    offset = self._offsets.get(self._resolution)
    return (base_x + offset['x'], base_y + offset['y'])
```

#### 决策 3：检测阈值管理

**问题**：颜色检测容易因游戏画面变化而误判

**方案**：
1. 使用颜色范围而非精确匹配
2. 可配置的阈值参数
3. 多次检测取众数

```python
def _is_color_match(self, actual, expected, tolerance=10):
    return all(abs(a - e) <= tolerance for a, e in zip(actual, expected))
```

### 3.3 检测方法设计

| 方法 | 检测技术 | 返回值 |
|------|----------|--------|
| `is_fish_hooked` | 像素颜色变化 | bool |
| `is_retrieval_finished` | 进度条像素 | bool |
| `is_line_snagged` | 图标模板匹配 | bool |
| `is_tackle_broken` | 颜色检测 | bool |
| `is_friction_brake_high` | 颜色范围 | bool |
| `is_fish_captured` | 对话框检测 | bool |
| `get_energy_level` | 进度条像素 | float |

---

## 4. OCR 服务

### 4.1 功能需求

- 屏幕区域截图
- 文本识别（EasyOCR）
- 结果解析（重量、时间、温度等）

### 4.2 设计决策

#### 决策 1：EasyOCR 选择

**对比分析**：

| OCR 引擎 | 准确率 | 速度 | 安装难度 |
|----------|--------|------|----------|
| Tesseract | 中 | 快 | 需要系统依赖 |
| **EasyOCR** | 高 | 中 | pip 安装 |
| PaddleOCR | 高 | 快 | 配置复杂 |

**选择理由**：
- 准确率高，尤其对游戏字体
- 纯 Python 安装
- 支持 GPU 加速

#### 决策 2：单例模式

**问题**：EasyOCR Reader 初始化耗时（10-30秒）且内存占用大

**方案**：
```python
class OCRService:
    _instance = None
    _reader = None
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
```

**效果**：全局只初始化一次

#### 决策 3：Allowlist 优化

**问题**：全字符识别容易出错

**方案**：针对不同场景使用预定义 allowlist
```python
ALLOWLISTS = {
    "digits": "0123456789",
    "weight": "0123456789.gkGK ",
    "time": "0123456789:",
    "temperature": "0123456789.-°C",
    "coordinates": "ABCDEFGHIJ0123456789",
}
```

### 4.3 解析器设计

#### WeightParser

**输入示例**：`"1.5 kg"`, `"500 g"`, `"1,5kg"`

**解析逻辑**：
1. 正则提取数字和单位
2. 统一转换为克
3. 处理欧洲小数点（逗号）
4. 异常值校正（如 "1234 kg" → 视为克）

```python
PATTERN = re.compile(r"(\d{1,6}(?:[.,]\d{1,3})?)\s*(kg|g)", re.IGNORECASE)
```

#### TemperatureParser

**验证范围**：-10°C ~ 40°C（游戏合理范围）

**容错处理**：
- 移除 "°" 和 "C"
- 支持欧洲逗号小数
- 超范围值返回 None

#### WeatherParser

**设计挑战**：风向识别

**解决方案**：按长度排序匹配
```python
WIND_DIRECTIONS = ["NE", "NW", "SE", "SW", "N", "E", "S", "W"]
# 先匹配双字母，再匹配单字母
```

---

## 5. Player 服务

### 5.1 功能需求

- 键盘输入模拟
- 鼠标点击/按住/移动
- 鼠标滚轮
- 钓鱼专用操作封装

### 5.2 设计决策

#### 决策 1：pyautogui + pynput

**分析**：

| 库 | 优点 | 缺点 |
|-----|------|------|
| pyautogui | API 简单 | 某些场景不稳定 |
| pynput | 底层控制 | API 复杂 |

**方案**：主用 pyautogui，特殊情况用 pynput 补充

#### 决策 2：ClickLock 支持

**背景**：Windows ClickLock 功能允许短按后锁定鼠标按键

**实现**：
```python
if self.click_lock:
    # 双击来"锁定"
    pag.click(clicks=2, interval=0.1)
else:
    # 常规按住
    pag.mouseDown()
```

#### 决策 3：状态跟踪

**问题**：程序异常退出时可能留下按键按住状态

**解决**：
```python
def __init__(self):
    self._mouse_held = False
    self._keyboard_held = set()

def cleanup(self):
    """释放所有按住的输入"""
    for key in list(self._keyboard_held):
        self.release_key(key)
    if self._mouse_held:
        self.release_mouse()
```

### 5.3 钓鱼操作封装

| 方法 | 功能 | 实现 |
|------|------|------|
| `cast(power)` | 抛竿 | 按住左键 + 延时 + 释放 |
| `reel(speed)` | 收线 | 按住右键 + 滚轮上滚 |
| `hook()` | 扬竿 | 快速上滚 |
| `keep_fish()` | 保留 | 按空格 |
| `release_fish()` | 释放 | 按退格 |

---

## 6. 服务间协作

### 6.1 典型调用流程

```
FishingBot
    ├── Window.activate_game_window()
    ├── Player.cast()
    ├── Detection.is_retrieval_finished()  [loop]
    ├── Detection.is_fish_hooked()  [loop]
    │       └── OCRService.recognize_region()  [环境数据]
    ├── Player.hook()
    ├── Detection.is_fish_captured()  [loop]
    │   ├── Player.reel()
    │   └── Detection.is_friction_brake_high()
    │           └── Player.scroll(down)  [自动减速]
    │       └── OCRService.recognize_region()  [鱼类数据]
    └── Player.keep_fish() / release_fish()
```

### 6.2 错误处理策略

| 场景 | 处理方式 |
|------|----------|
| 窗口未找到 | 返回 False，Bot停止 |
| OCR 失败 | 返回空值，使用默认 |
| 检测超时 | 重试3次后跳过 |
| 输入失败 | 记录日志，继续 |

---

## 7. 性能考量

### 7.1 检测频率

| 检测类型 | 推荐间隔 | 理由 |
|----------|----------|------|
| 咬钩检测 | 100ms | 需要快速响应 |
| 状态检测 | 200ms | 状态变化较慢 |
| OCR | 按需 | 耗时操作 |

### 7.2 资源占用

| 服务 | CPU | 内存 | GPU |
|------|-----|------|-----|
| Window | 低 | 低 | - |
| Detection | 中 | 低 | - |
| OCR | 高 | 高(1GB+) | 可选 |
| Player | 低 | 低 | - |

### 7.3 优化建议

1. **OCR 懒加载**：首次使用时才初始化
2. **截图复用**：同一帧多个检测共享截图
3. **区域裁剪**：只截取需要的区域
