# 测试策略文档

本文档说明 RF4 Smart Assistant 的测试策略和实现。

## 1. 测试概述

### 1.1 测试分层

```
┌─────────────────────────────────────┐
│        E2E Tests (Future)           │  ← GUI 完整流程
├─────────────────────────────────────┤
│     Integration Tests (Future)      │  ← 服务间交互
├─────────────────────────────────────┤
│         Unit Tests (Current)        │  ← 单个模块
└─────────────────────────────────────┘
```

### 1.2 当前测试覆盖

| 测试文件 | 测试数量 | 覆盖模块 |
|----------|----------|----------|
| `test_bot.py` | 13 | Bot, Session, Config, Stats |
| `test_storage.py` | 17 | SQLiteStorage, CatchRecord, SessionRecord |
| `test_parser.py` | 25 | OCR 解析器 |
| `test_analytics.py` | 10 | FishingAnalytics |
| **总计** | **73** | |

---

## 2. 单元测试设计

### 2.1 测试框架

**选择 pytest 的理由**：
- 语法简洁（无需继承类）
- fixture 机制强大
- 参数化测试方便
- 丰富的插件生态

### 2.2 测试组织

```
tests/
├── conftest.py          # 共享 fixtures
└── unit/
    ├── test_bot.py      # 核心模块测试
    ├── test_storage.py  # 存储测试
    ├── test_parser.py   # 解析器测试
    └── test_analytics.py # 分析测试
```

### 2.3 Fixture 设计

```python
# conftest.py
@pytest.fixture
def temp_db():
    """创建临时数据库"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"
        storage = SQLiteStorage(db_path)
        yield storage

@pytest.fixture
def sample_catch():
    """创建示例捕获记录"""
    return CatchRecord(
        fish_name="Common Carp",
        fish_weight=1500,
        ...
    )
```

---

## 3. 测试策略详解

### 3.1 核心模块测试

#### FishingBot 测试策略

**问题**：Bot 依赖外部服务（Window, Detection, Player）

**解决方案**：服务懒加载 + 依赖可选

```python
def test_bot_initialization():
    """测试 Bot 初始化（不启动服务）"""
    bot = FishingBot(profile="default", collect_data=False)
    
    assert bot.config.profile == "default"
    assert bot.running is False
    # 不调用 start()，避免初始化真实服务

def test_bot_stop():
    """测试 Bot 停止逻辑"""
    bot = FishingBot()
    bot.running = True  # 模拟运行状态
    
    bot.stop()
    
    assert bot.running is False
```

#### Session 测试

```python
def test_session_duration():
    """测试会话时长计算"""
    session = Session()
    session.start()
    
    time.sleep(0.1)  # 最小延迟
    
    session.end()
    
    assert session.duration >= 0.1
```

### 3.2 存储测试

#### 使用临时数据库

```python
@pytest.fixture
def storage():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"
        storage = SQLiteStorage(db_path)
        yield storage
    # 自动清理临时目录
```

#### 测试 CRUD 操作

```python
def test_create_and_get_session(storage):
    session = SessionRecord(id="test123", profile_name="default")
    
    # Create
    session_id = storage.create_session(session)
    assert session_id == "test123"
    
    # Get
    retrieved = storage.get_session("test123")
    assert retrieved.id == session.id
    assert retrieved.profile_name == session.profile_name
```

### 3.3 解析器测试

#### 参数化测试

```python
@pytest.mark.parametrize("input_text,expected", [
    ("1.5 kg", 1500),
    ("1.5kg", 1500),
    ("500 g", 500),
    ("500g", 500),
    ("2 kg", 2000),
    ("1,5 kg", 1500),  # 欧洲格式
])
def test_weight_parser(input_text, expected):
    parser = WeightParser()
    assert parser.parse(input_text) == expected
```

#### 边界条件测试

```python
def test_temperature_out_of_range():
    """超出合理范围应返回 None"""
    parser = TemperatureParser()
    
    assert parser.parse("100°C") is None  # 太热
    assert parser.parse("-50°C") is None  # 太冷
```

### 3.4 分析功能测试

#### Sample Data Fixture

```python
@pytest.fixture
def sample_data(storage):
    """填充测试数据"""
    session = SessionRecord(id="test123", ...)
    storage.create_session(session)
    
    catches = [
        CatchRecord(fish_name="Common Carp", fish_weight=1500, ...),
        CatchRecord(fish_name="Common Carp", fish_weight=2000, ...),
        CatchRecord(fish_name="Crucian Carp", fish_weight=500, ...),
    ]
    for catch in catches:
        storage.add_catch(catch)
    
    return session, catches
```

#### 统计正确性验证

```python
def test_fish_ranking(analytics, sample_data):
    ranking = analytics.get_fish_ranking()
    
    assert ranking[0]["fish_name"] == "Common Carp"  # 最多
    assert ranking[0]["count"] == 2
```

---

## 4. Mock 策略

### 4.1 不需要 Mock 的场景

| 模块 | 理由 |
|------|------|
| 数据模型 | 纯 Python，无外部依赖 |
| 解析器 | 纯逻辑，无 IO |
| 存储 | 使用临时文件数据库 |

### 4.2 需要 Mock 的场景（未来）

| 模块 | Mock 内容 |
|------|-----------|
| Window | win32gui 调用 |
| Detection | pyautogui 截图 |
| OCR | EasyOCR reader |
| Player | 键鼠输入 |

### 4.3 Mock 示例

```python
from unittest.mock import Mock, patch

def test_detection_with_mock():
    with patch('rf4_assistant.services.detection.pag') as mock_pag:
        # 模拟像素颜色
        mock_pag.pixel.return_value = (255, 0, 0)
        
        detection = Detection()
        result = detection.is_fish_hooked()
        
        assert result is True
```

---

## 5. 测试运行

### 5.1 运行所有测试

```bash
# 激活虚拟环境
.\venv\Scripts\activate

# 运行测试
pytest tests/ -v
```

### 5.2 运行特定测试

```bash
# 单个文件
pytest tests/unit/test_bot.py -v

# 单个测试类
pytest tests/unit/test_bot.py::TestFishingBot -v

# 单个测试方法
pytest tests/unit/test_bot.py::TestFishingBot::test_bot_stop -v
```

### 5.3 覆盖率报告

```bash
pytest tests/ --cov=rf4_assistant --cov-report=html
```

---

## 6. 测试命名规范

### 6.1 文件命名

- 前缀：`test_`
- 示例：`test_bot.py`, `test_storage.py`

### 6.2 类命名

- 前缀：`Test`
- 按被测模块分组
- 示例：`TestFishingBot`, `TestBotConfig`

### 6.3 方法命名

```
test_<被测方法>_<场景>_<预期结果>
```

示例：
- `test_parse_valid_weight` - 解析有效重量
- `test_parse_invalid_returns_none` - 无效输入返回 None
- `test_session_duration_after_end` - 结束后的持续时间

---

## 7. 持续集成（规划）

### 7.1 GitHub Actions 配置

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -e .
          pip install pytest pytest-cov
      - name: Run tests
        run: pytest tests/ -v --cov
```

### 7.2 质量门禁

| 指标 | 阈值 |
|------|------|
| 测试通过率 | 100% |
| 代码覆盖率 | ≥70% |
| 新代码覆盖率 | ≥80% |
