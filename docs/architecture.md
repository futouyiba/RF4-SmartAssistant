# RF4 Smart Assistant 架构设计文档

## 1. 项目背景与目标

### 1.1 背景

本项目源于两个现有项目的整合需求：

| 项目 | 功能 | 技术特点 |
|------|------|----------|
| **RussianFishing4Script (RF4S)** | 自动钓鱼脚本 | 窗口检测、图像识别、输入模拟 |
| **Russian-fishing-4-data-syphon** | 数据采集工具 | OCR识别、数据解析、日志记录 |

### 1.2 整合目标

1. **功能合一**：在一个应用中同时提供自动钓鱼和数据采集
2. **数据驱动**：采集的数据用于优化钓鱼策略
3. **易于使用**：提供图形界面，降低使用门槛
4. **可扩展性**：模块化设计，便于添加新功能

---

## 2. 架构决策

### 2.1 项目结构选择

**决策**：采用独立新项目方案，而非修改现有项目

**理由**：
- 避免污染原有项目的代码库
- 可以从头设计更清晰的架构
- 便于独立迭代和发布
- 两个源项目的代码风格差异较大，强行合并会增加维护成本

### 2.2 分层架构

```
┌─────────────────────────────────────┐
│           UI Layer                  │
│     (CLI / GUI / API)              │
├─────────────────────────────────────┤
│         Core Layer                  │
│   (Bot / Session / Collector)       │
├─────────────────────────────────────┤
│        Services Layer               │
│ (Window/Detection/OCR/Player)       │
├─────────────────────────────────────┤
│          Data Layer                 │
│  (Models / Storage / Analytics)     │
└─────────────────────────────────────┘
```

**决策理由**：
- **UI层**：多种入口（CLI/GUI），但共享核心逻辑
- **Core层**：业务逻辑核心，编排服务调用
- **Services层**：可复用的技术服务，无业务逻辑
- **Data层**：数据持久化和分析，与业务解耦

### 2.3 依赖方向

```
UI → Core → Services
         ↘ Data
```

- 上层依赖下层，下层不依赖上层
- Services 和 Data 是平级的，互不依赖
- Core 层可以同时使用 Services 和 Data

---

## 3. 核心模块设计

### 3.1 FishingBot 设计

**职责**：
- 编排钓鱼流程（抛竿→等待→遛鱼→处理）
- 管理会话生命周期
- 统计数据汇总
- 提供状态回调（支持 GUI 更新）

**设计决策**：

1. **回调机制**：通过 `on_status_change` 和 `on_stats_change` 回调而非事件总线
   - 理由：简单直接，避免引入复杂的事件系统
   - 适合当前规模，如果未来需要可以扩展

2. **服务懒加载**：在 `start()` 时才初始化服务
   - 理由：避免构造函数中的错误阻止对象创建
   - 允许在测试中不初始化真实服务

3. **优雅停止**：`running` 标志位 + 循环检查
   - 理由：允许在任意阶段安全停止
   - 避免强制终止导致状态不一致

### 3.2 Session 设计

**职责**：
- 跟踪单次钓鱼会话
- 记录开始/结束时间
- 汇总统计数据

**设计决策**：

1. **唯一ID生成**：8位随机十六进制
   - 理由：足够唯一且简短，便于显示和记录
   - 不使用 UUID 是因为太长

2. **时间处理**：使用 `datetime` 而非 Unix 时间戳
   - 理由：更易读，SQLite 原生支持
   - 计算持续时间时用 `total_seconds()`

### 3.3 DataCollector 设计

**职责**：
- 根据游戏事件触发数据采集
- 协调 OCR 服务
- 保存到存储后端

**设计决策**：

1. **事件驱动**：通过 `collect_on_event(event_type, context)` 调用
   - 理由：解耦采集逻辑和 Bot 逻辑
   - 便于扩展新的采集点

2. **分阶段采集**：
   - `ON_FISH_HOOKED`：采集环境数据（天气、时间）
   - `ON_FISH_LANDED`：采集鱼类数据（名称、重量）
   - 理由：不同阶段的数据在不同时机可见

---

## 4. 服务层设计

### 4.1 Window 服务

**来源**：改编自 RF4S 的 `window.py`

**设计决策**：

1. **win32gui 可选**：检测 `win32gui` 是否可用，提供降级方案
   - 理由：便于在非 Windows 环境开发/测试

2. **分辨率适配**：通过偏移量表支持多分辨率
   - 目前支持：2560x1440, 1920x1080, 1600x900, 1280x720
   - 理由：沿用 RF4S 的成熟方案

### 4.2 Detection 服务

**来源**：改编自 RF4S 的 `detection.py`

**功能**：
- 像素颜色检测（鱼咬钩、收线完成等）
- 图像模板匹配（鱼图标、UI元素）
- 状态判断（能量、饥饿、舒适度）

**设计决策**：

1. **按分辨率配置偏移量**：
   - 理由：游戏 UI 位置因分辨率而异
   - 使用字典存储各分辨率的坐标偏移

2. **置信度阈值**：图像匹配默认 0.8
   - 理由：平衡准确性和容错性

### 4.3 OCR 服务

**来源**：改编自 Data Syphon 的 `screen_utils.py`

**设计决策**：

1. **单例模式**：EasyOCR Reader 只初始化一次
   - 理由：初始化耗时且内存开销大
   - 多次创建会导致性能问题

2. **专用解析器**：每种数据类型一个解析器类
   - WeightParser：重量（支持 kg/g 单位）
   - TimeParser：游戏时间
   - TemperatureParser：温度（含验证范围）
   - WeatherParser：天气描述（风向+风速）
   - CoordinatesParser：钓点坐标

3. **Allowlist 预设**：常用字符集预定义
   - 理由：提高 OCR 准确率

### 4.4 Player 服务

**来源**：参考 RF4S 的操作逻辑

**设计决策**：

1. **ClickLock 支持**：可选的 Windows ClickLock 模式
   - 理由：某些用户使用此功能

2. **输入跟踪**：记录当前按下的键和鼠标
   - 理由：确保 cleanup 时正确释放所有输入

3. **人性化随机**：cast 时可选随机鼠标移动
   - 理由：模拟真人操作

---

## 5. 数据层设计

### 5.1 数据模型

**CatchRecord 字段设计**：

| 字段 | 类型 | 来源 | 说明 |
|------|------|------|------|
| timestamp | datetime | 系统 | 真实捕获时间 |
| game_time | str | OCR | 游戏内时间 |
| fish_name | str | OCR | 鱼类名称 |
| fish_weight | int | OCR | 重量（克） |
| temperature | float | OCR | 温度 |
| weather_condition | str | 模板匹配 | 天气图标类型 |
| bait_info | str | OCR | 使用的饵料 |
| map_name | str | OCR | 地图名称 |
| action | str | 用户操作 | kept/released |

**设计决策**：

1. **重量使用整数（克）**：
   - 理由：避免浮点精度问题
   - 显示时转换为 kg

2. **from_dict/to_dict 方法**：
   - 理由：便于序列化和数据库交互

### 5.2 SQLite 存储

**表结构设计**：

```sql
-- sessions 表：会话记录
CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    profile_name TEXT,
    start_time DATETIME,
    end_time DATETIME,
    total_casts INTEGER,
    ...
);

-- catches 表：捕获记录
CREATE TABLE catches (
    id INTEGER PRIMARY KEY,
    session_id TEXT,  -- 外键
    timestamp DATETIME,
    fish_name TEXT,
    fish_weight INTEGER,
    ...
);
```

**设计决策**：

1. **使用 SQLite**：
   - 理由：零配置、文件级数据库、足够性能
   - 单用户场景不需要 MySQL/PostgreSQL

2. **索引策略**：
   - `timestamp`：时间范围查询
   - `fish_name`：鱼类统计
   - `session_id`：会话关联查询

3. **datetime 处理**：
   - 存储：datetime 对象直接插入（SQLite 自动转换）
   - 读取：需要 `fromisoformat()` 解析

### 5.3 Analytics 服务

**功能设计**：

| 方法 | 用途 | 返回值 |
|------|------|--------|
| `get_overall_summary` | 总体统计 | 总捕获数、总会话数等 |
| `get_session_summary` | 单会话统计 | 捕获数、平均重量等 |
| `get_fish_ranking` | 鱼类排名 | 按捕获次数排序 |
| `get_map_statistics` | 地图统计 | 各地图的捕获分布 |
| `get_hourly_distribution` | 时间分布 | 各小时的捕获数 |
| `get_bait_effectiveness` | 饵料效果 | 各饵料的捕获统计 |
| `get_efficiency_metrics` | 效率指标 | 咬钩率、上鱼率等 |

---

## 6. UI 设计决策

### 6.1 技术选型

**决策**：使用 CustomTkinter

**对比考虑**：

| 方案 | 优点 | 缺点 |
|------|------|------|
| Tkinter | 内置、轻量 | 外观老旧 |
| PyQt | 功能强大 | 许可证问题、体积大 |
| **CustomTkinter** | 现代化外观、轻量 | 依赖 |
| Web (Flask) | 跨平台 | 需要浏览器 |

**选择理由**：
- 现代化暗色主题，与游戏风格匹配
- 基于 Tkinter，安装简单
- 组件丰富，满足需求

### 6.2 界面结构

```
┌────────────────────────────────────────────┐
│  RF4 Assistant           [Dark/Light]      │
├──────────┬─────────────────────────────────┤
│          │                                 │
│  🏠 Home │    [ Content Area ]             │
│  🎣 Bot  │                                 │
│  📊 Data │                                 │
│  ⚙️ Set  │                                 │
│          │                                 │
├──────────┴─────────────────────────────────┤
│  Status Bar                                │
└────────────────────────────────────────────┘
```

**决策理由**：
- 左侧固定导航栏：当前页面位置明确
- 内容区域自适应：适应不同分辨率
- 暗色为默认：与游戏画面协调

### 6.3 Bot 控制面板

**状态机设计**：

```
[Stopped] → Start → [Running] → Stop → [Stopped]
              ↑         ↓
              └─ Pause ←┘
```

**UI 反馈**：
- 按钮文字和颜色随状态变化
- 实时日志显示
- 统计数字实时更新

---

## 7. 测试策略

### 7.1 测试分层

| 层级 | 测试类型 | 覆盖范围 |
|------|----------|----------|
| 单元测试 | pytest | 数据模型、解析器、存储 |
| 集成测试 | (待实现) | 服务交互 |
| E2E测试 | (待实现) | GUI 操作 |

### 7.2 Mock 策略

- 窗口服务：在测试中可以不初始化（依赖可选）
- 数据库：使用临时文件数据库
- OCR：跳过（依赖可选）

### 7.3 当前测试覆盖

```
73 passed
- test_bot.py (13) - 核心模块
- test_storage.py (17) - 数据存储
- test_parser.py (25) - OCR解析器
- test_analytics.py (10) - 数据分析
```

---

## 8. 配置管理策略

### 8.1 配置层次

```
1. 默认配置 (config/default.yaml)
2. 用户配置 (config/user.yaml)
3. 配置文件 (--profile xxx)
4. 命令行参数 (--cast-power 80)
```

优先级：命令行 > 配置文件 > 用户配置 > 默认配置

### 8.2 配置项分类

| 类别 | 示例配置项 |
|------|------------|
| 钓鱼 | cast_power, bite_window, retrieval_timeout |
| 功能 | auto_friction_brake, coffee, refill |
| OCR | language, use_gpu |
| 显示 | theme, appearance_mode |
| 存储 | database_path |

---

## 9. 后续演进方向

1. **配置持久化**：实现 YAML 配置读写
2. **多语言 OCR**：支持俄文/中文
3. **数据导出**：CSV/JSON/Excel
4. **远程监控**：Web API + Dashboard
5. **策略优化**：基于数据分析自动调整参数
