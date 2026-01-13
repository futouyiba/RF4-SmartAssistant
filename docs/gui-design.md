# GUI 设计文档

本文档详细说明 RF4 Smart Assistant GUI 的设计决策和实现细节。

## 1. 技术选型

### 1.1 框架对比分析

| 框架 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| **Tkinter** | 内置、轻量 | 外观老旧、控件少 | 简单工具 |
| **CustomTkinter** | 现代外观、基于Tkinter | 额外依赖 | 桌面应用 |
| **PyQt5/6** | 功能强大、跨平台 | 许可证、体积大 | 专业软件 |
| **Kivy** | 触屏支持 | 学习曲线 | 移动应用 |
| **Web (Flask)** | 跨平台、UI灵活 | 需要浏览器 | 远程访问 |

### 1.2 选择 CustomTkinter

**决策理由**：

1. **现代化外观**
   - 内置暗色主题，与游戏风格匹配
   - 圆角按钮、渐变色、阴影效果
   
2. **低学习成本**
   - 基于 Tkinter，API 相似
   - 文档完善，社区活跃
   
3. **轻量级**
   - pip 安装即可
   - 无需额外系统依赖

4. **满足需求**
   - 提供所需的所有控件
   - 支持主题切换

---

## 2. 界面架构

### 2.1 整体布局

```
┌────────────────────────────────────────────────────┐
│                    Title Bar                        │
├──────────────┬─────────────────────────────────────┤
│              │                                     │
│   Sidebar    │         Content Area                │
│   (200px)    │         (Flexible)                  │
│              │                                     │
│  ┌────────┐  │                                     │
│  │  Logo  │  │                                     │
│  ├────────┤  │                                     │
│  │  Nav   │  │                                     │
│  │  Btns  │  │                                     │
│  ├────────┤  │                                     │
│  │  ...   │  │                                     │
│  ├────────┤  │                                     │
│  │ Theme  │  │                                     │
│  └────────┘  │                                     │
└──────────────┴─────────────────────────────────────┘
```

### 2.2 布局决策

**决策 1**：固定宽度侧边栏

- 宽度：200px
- 理由：足够放置文字和图标，不占用太多空间

**决策 2**：内容区域自适应

- 使用 grid 布局的 weight 属性
- 窗口缩放时内容区域随之变化

**决策 3**：Frame 切换而非窗口切换

- 所有页面预加载到内存
- 使用 `tkraise()` 切换显示
- 理由：切换流畅，保持状态

### 2.3 导航设计

```python
nav_items = [
    ("home", "🏠 Home", 2),
    ("bot", "🎣 Fishing Bot", 3),
    ("data", "📊 Data", 4),
    ("settings", "⚙️ Settings", 5),
]
```

**选择 Emoji 图标的理由**：
- 无需图标资源文件
- 跨平台支持好
- 简单直观

---

## 3. 页面设计

### 3.1 Home 页面

**功能定位**：仪表盘，一眼了解状态

**布局结构**：
```
┌─────────────────────────────────────────────┐
│  Welcome Message                            │
├─────────┬─────────┬─────────┬───────────────┤
│ Stat 1  │ Stat 2  │ Stat 3  │   Stat 4      │
├─────────┴─────────┴─────────┴───────────────┤
│                                             │
│           Recent Activity                   │
│           (Scrollable List)                 │
│                                             │
├─────────────────────────────────────────────┤
│  [Start Fishing] [View Data] [Settings]     │
└─────────────────────────────────────────────┘
```

**统计卡片设计**：
```
┌───────────────┐
│      🐟       │  <- 图标
│      42       │  <- 数值（大号加粗）
│  Total Catches│  <- 标签（小号灰色）
└───────────────┘
```

### 3.2 Bot 页面

**功能定位**：Bot 控制中心

**状态机设计**：
```
       ┌─────────────┐
       │   Stopped   │ <── 初始状态
       └──────┬──────┘
              │ [Start]
              ▼
       ┌─────────────┐
       │   Running   │ ◄───┐
       └──────┬──────┘     │
              │ [Pause]    │ [Resume]
              ▼            │
       ┌─────────────┐     │
       │   Paused    │ ────┘
       └─────────────┘
```

**UI 状态映射**：

| 状态 | 按钮文字 | 按钮颜色 | 指示器 |
|------|----------|----------|--------|
| Stopped | ▶ Start Bot | 绿色 | ⚫ |
| Running | ⏹ Stop Bot | 红色 | 🟢 |
| Paused | ▶ Resume | 黄色 | 🟡 |

**日志区域设计**：
- 使用 CTkTextbox
- 等宽字体 (Consolas)
- 自动滚动到底部
- 只读模式

### 3.3 Data 页面

**功能定位**：数据浏览和搜索

**表格设计决策**：

由于 CustomTkinter 没有原生表格控件，使用组合方案：

```python
# 表头
header_frame = CTkFrame(parent, fg_color="gray20")
for col in columns:
    CTkLabel(header_frame, text=col).grid(row=0, column=i)

# 数据行 (Scrollable)
data_frame = CTkScrollableFrame(parent)
for row in data:
    for col in row:
        CTkLabel(data_frame, text=col).grid(...)
```

**搜索和过滤**：
- 搜索框：按鱼名搜索
- 地图过滤：下拉选择
- 导出按钮：CSV/JSON

### 3.4 Settings 页面

**功能定位**：配置管理

**分组设计**：
```
[Bot Settings]
  - Cast Power: [===|========] 80%
  - [x] Enable ClickLock
  - [x] Auto Coffee

[OCR Settings]
  - Language: [English ▼]
  - [ ] Use GPU

[Data Settings]
  - [x] Auto-save catches
  - Database: [path/to/db] [Browse]

[Display Settings]
  - Theme: [Blue ▼]

[About]
  - Version info
  - Credits

[💾 Save Settings]
```

---

## 4. 交互设计

### 4.1 状态回调机制

**问题**：Bot 运行在后台线程，如何更新 UI？

**解决方案**：使用 `after()` 方法

```python
# Bot 回调
def _on_status_change(status: str):
    # 不能直接修改 UI，需要通过 after()
    self.after(0, lambda: self.status_label.configure(text=status))

# 日志更新
def _log(self, message: str):
    def update():
        self.log_display.configure(state="normal")
        self.log_display.insert("end", f"{message}\n")
        self.log_display.see("end")
        self.log_display.configure(state="disabled")
    self.after(0, update)
```

### 4.2 长时间操作处理

**原则**：不阻塞 UI 线程

**实现**：
```python
def start_bot(self):
    # UI 更新
    self.start_btn.configure(state="disabled")
    
    # 后台线程启动 Bot
    self._bot_thread = threading.Thread(target=self._run_bot, daemon=True)
    self._bot_thread.start()
```

### 4.3 主题切换

```python
def _change_appearance(self, mode: str):
    # mode: "Dark", "Light", "System"
    ctk.set_appearance_mode(mode.lower())
```

**支持的模式**：
- **Dark**：深色主题（默认）
- **Light**：浅色主题
- **System**：跟随系统设置

---

## 5. 视觉设计

### 5.1 配色方案

**暗色主题**：

| 元素 | 颜色 |
|------|------|
| 背景 | #1a1a1a |
| 侧边栏 | #242424 |
| 卡片 | #2b2b2b |
| 主按钮 | #1f538d (蓝) |
| 成功 | #28a745 (绿) |
| 危险 | #dc3545 (红) |
| 文字 | #ffffff |
| 次要文字 | #888888 |

### 5.2 字体规范

| 用途 | 字体 | 大小 |
|------|------|------|
| 标题 | 默认字体 Bold | 28px |
| 副标题 | 默认字体 | 16px |
| 正文 | 默认字体 | 14px |
| 数值显示 | 默认字体 Bold | 24px |
| 日志 | Consolas | 12px |

### 5.3 控件规范

**按钮**：
- 主按钮：高度 50px，圆角 10px
- 次要按钮：高度 40px，灰色背景
- 导航按钮：透明背景，hover 时显示

**输入框**：
- 圆角 8px
- placeholder 灰色
- 聚焦时边框高亮

**卡片**：
- 圆角 10px
- 内边距 15px
- 微妙阴影（通过颜色差异模拟）

---

## 6. 响应式设计

### 6.1 窗口尺寸

```python
WIDTH = 1000
HEIGHT = 700
MIN_WIDTH = 800
MIN_HEIGHT = 600
```

### 6.2 自适应布局

```python
# 使用 grid 的 weight 实现
self.grid_columnconfigure(1, weight=1)  # 内容区域可伸缩
self.grid_rowconfigure(0, weight=1)     # 高度可伸缩
```

### 6.3 统计卡片响应

```python
# 4 列等宽
stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
```

---

## 7. 扩展性考虑

### 7.1 添加新页面

1. 在 `frames/` 创建新的 Frame 类
2. 在 `FEATURES` 列表添加条目
3. 在 `_create_frames()` 中实例化
4. 导航自动生效

### 7.2 自定义控件

**示例：统计卡片**
```python
def _create_stat_card(self, parent, title, value, icon):
    card = ctk.CTkFrame(parent, corner_radius=10)
    # ... 内部布局
    return card
```

### 7.3 国际化准备

当前：硬编码英文文本

未来：
```python
# 使用字符串资源
STRINGS = {
    "en": {"start_bot": "Start Bot", ...},
    "zh": {"start_bot": "启动机器人", ...},
}
```
