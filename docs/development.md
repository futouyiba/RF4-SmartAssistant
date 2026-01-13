# 开发指南

本文档为 RF4 Smart Assistant 的开发者提供入门和开发指导。

## 1. 环境搭建

### 1.1 前置要求

- Python 3.10+
- Windows 10/11（部分功能依赖 Windows API）
- 可选：NVIDIA GPU（OCR 加速）

### 1.2 克隆和安装

```bash
# 克隆项目
git clone <repo-url>
cd RF4-SmartAssistant

# 创建虚拟环境
python -m venv venv
.\venv\Scripts\activate  # Windows

# 安装依赖
pip install -e .
pip install -r requirements-dev.txt
```

### 1.3 验证安装

```bash
# 运行测试
pytest tests/ -v

# 检查版本
python -m rf4_assistant --version

# 启动 GUI
python -m rf4_assistant gui
```

---

## 2. 项目结构

```
RF4-SmartAssistant/
├── src/rf4_assistant/       # 源代码
│   ├── __init__.py
│   ├── __main__.py          # 模块入口
│   ├── version.py           # 版本信息
│   ├── core/                # 核心逻辑
│   │   ├── bot.py           # 钓鱼机器人
│   │   ├── session.py       # 会话管理
│   │   └── collector.py     # 数据采集
│   ├── services/            # 服务层
│   │   ├── window/          # 窗口管理
│   │   ├── detection/       # 游戏检测
│   │   ├── ocr/             # 文字识别
│   │   └── player/          # 输入模拟
│   ├── data/                # 数据层
│   │   ├── models/          # 数据模型
│   │   ├── storage/         # 存储后端
│   │   └── analytics/       # 数据分析
│   └── ui/                  # 用户界面
│       ├── cli/             # 命令行
│       └── gui/             # 图形界面
├── tests/                   # 测试
├── docs/                    # 文档
├── config/                  # 配置文件
├── data/                    # 数据目录
└── resources/               # 资源文件
```

---

## 3. 编码规范

### 3.1 代码风格

- 遵循 PEP 8
- 使用 Black 格式化（行宽 100）
- 使用类型提示

```python
# 好的示例
def parse_weight(text: str) -> Optional[int]:
    """解析重量文本为克数。
    
    Args:
        text: OCR 识别的重量文本
        
    Returns:
        重量（克），解析失败返回 None
    """
    ...
```

### 3.2 文档字符串

使用 Google 风格：

```python
def function(arg1: str, arg2: int = 0) -> bool:
    """简短描述。
    
    详细描述（如需要）。
    
    Args:
        arg1: 参数1说明
        arg2: 参数2说明
        
    Returns:
        返回值说明
        
    Raises:
        ValueError: 何时抛出
    """
```

### 3.3 导入顺序

```python
# 标准库
import os
import time
from typing import Optional

# 第三方库
import pyautogui
from loguru import logger

# 项目模块
from rf4_assistant.core.session import Session
```

---

## 4. 添加新功能

### 4.1 添加新服务

1. 在 `services/` 创建目录
2. 实现服务类
3. 添加 `__init__.py` 导出
4. 更新 `services/__init__.py`
5. 编写测试

```python
# services/new_service/processor.py
class NewProcessor:
    def __init__(self):
        ...
    
    def process(self, data: str) -> str:
        ...

# services/new_service/__init__.py
from .processor import NewProcessor
__all__ = ["NewProcessor"]

# services/__init__.py
from rf4_assistant.services.new_service import NewProcessor
```

### 4.2 添加新 GUI 页面

1. 在 `ui/gui/frames/` 创建 Frame 类
2. 实现 `on_show()` 方法（可选）
3. 在 `app.py` 注册

```python
# ui/gui/frames/new_page.py
class NewPageFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        # 布局...
    
    def on_show(self):
        """页面显示时调用"""
        self._refresh_data()

# app.py
from rf4_assistant.ui.gui.frames.new_page import NewPageFrame

# 在 nav_items 添加
nav_items = [
    ...
    ("newpage", "🆕 New Page", 6),
]

# 在 _create_frames 添加
self.frames["newpage"] = NewPageFrame(self)
```

### 4.3 添加新 CLI 命令

```python
# ui/cli/main.py

# 1. 添加子解析器
new_parser = subparsers.add_parser("newcmd", help="New command")
new_parser.add_argument("-x", "--option", ...)

# 2. 实现处理函数
def run_newcmd(args):
    print("Running new command...")

# 3. 注册到 command_map
command_map = {
    ...
    "newcmd": run_newcmd,
}
```

---

## 5. 测试开发

### 5.1 编写测试

```python
# tests/unit/test_new_feature.py
import pytest
from rf4_assistant.services.new_service import NewProcessor

class TestNewProcessor:
    
    @pytest.fixture
    def processor(self):
        return NewProcessor()
    
    def test_process_valid_input(self, processor):
        result = processor.process("valid")
        assert result == "expected"
    
    def test_process_invalid_input(self, processor):
        with pytest.raises(ValueError):
            processor.process(None)
```

### 5.2 运行测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行新测试
pytest tests/unit/test_new_feature.py -v

# 带覆盖率
pytest tests/ --cov=rf4_assistant --cov-report=term-missing
```

---

## 6. 常见开发任务

### 6.1 调试 Bot

```python
from loguru import logger

# 设置详细日志级别
logger.remove()
logger.add(sys.stderr, level="DEBUG")

# 或者只看特定模块
logger.add("debug.log", filter="rf4_assistant.core.bot", level="DEBUG")
```

### 6.2 调试 OCR

```python
from rf4_assistant.services.ocr import OCRService

ocr = OCRService()

# 截图保存
img = ocr.capture_region((100, 100, 200, 50), filename="debug_capture.png")

# 查看识别结果
texts, raw = ocr.recognize(img)
print(f"Texts: {texts}")
print(f"Raw: {raw}")  # 包含坐标和置信度
```

### 6.3 调试检测

```python
from rf4_assistant.services.detection import Detection
from rf4_assistant.services.window import Window

window = Window()
detection = Detection(window=window)

# 检查各状态
print(f"Fish hooked: {detection.is_fish_hooked()}")
print(f"Retrieval done: {detection.is_retrieval_finished()}")
print(f"Energy: {detection.get_energy_level()}")
```

---

## 7. 发布流程

### 7.1 版本号规范

使用语义化版本：`MAJOR.MINOR.PATCH`

- MAJOR：不兼容的 API 变更
- MINOR：新功能（向后兼容）
- PATCH：Bug 修复

### 7.2 发布步骤

```bash
# 1. 更新版本号
# 编辑 src/rf4_assistant/version.py

# 2. 运行测试
pytest tests/ -v

# 3. 构建
python -m build

# 4. 发布（如果发到 PyPI）
twine upload dist/*
```

---

## 8. 问题排查

### 8.1 常见问题

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| `win32gui` 导入失败 | 非 Windows 环境 | 可忽略，降级运行 |
| OCR 初始化慢 | EasyOCR 加载模型 | 正常现象，约 10-30 秒 |
| 检测不准确 | 分辨率不匹配 | 检查游戏分辨率设置 |
| GUI 无响应 | 主线程阻塞 | 使用 `after()` 和线程 |

### 8.2 日志位置

```
# 默认日志输出到控制台
# 可配置文件日志：
logger.add("rf4_assistant.log", rotation="10 MB")
```

### 8.3 报告 Bug

请包含：
1. 操作系统版本
2. Python 版本
3. 完整错误日志
4. 复现步骤
