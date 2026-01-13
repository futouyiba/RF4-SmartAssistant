# 数据层设计文档

本文档详细说明 RF4 Smart Assistant 数据层的设计决策和实现细节。

## 1. 数据模型设计

### 1.1 设计原则

1. **使用 dataclass**：简化模型定义，自带 `__init__`、`__repr__`
2. **序列化友好**：提供 `to_dict()` 和 `from_dict()` 方法
3. **合理默认值**：减少使用时的参数传递
4. **类型明确**：使用类型提示，便于 IDE 支持

### 1.2 CatchRecord 模型

#### 字段设计决策

| 字段 | 类型 | 决策说明 |
|------|------|----------|
| `timestamp` | datetime | 使用 datetime 而非 Unix timestamp，便于可读性 |
| `fish_weight` | int | 使用克为单位（整数），避免浮点精度问题 |
| `temperature` | float | 保留小数，范围验证在解析器中 |
| `game_time` | str | 保持原始格式 "HH:MM"，便于显示 |
| `action` | str | "kept"/"released"，可扩展 |

#### 来源字段说明

```python
@dataclass
class CatchRecord:
    # 系统自动填充
    timestamp: datetime  # 捕获时的系统时间
    session_id: str      # 所属会话ID
    
    # OCR 识别
    fish_name: str       # 鱼类名称
    fish_weight: int     # 重量（克）
    temperature: float   # 水温
    game_time: str       # 游戏时间
    map_name: str        # 地图名称
    bait_info: str       # 饵料信息
    weather_description: str  # 天气描述
    
    # 模板匹配
    weather_condition: str  # 天气图标类型
    
    # 用户操作
    action: str  # kept/released
```

### 1.3 SessionRecord 模型

#### 字段设计

```python
@dataclass
class SessionRecord:
    id: str              # 8位随机ID
    profile_name: str    # 使用的配置档案
    start_time: datetime
    end_time: Optional[datetime]
    
    # 统计计数
    total_casts: int
    total_bites: int
    total_landed: int
    total_kept: int
    total_released: int
    total_broken: int
```

#### 计算属性

```python
@property
def duration_seconds(self) -> float:
    """会话持续时间（秒）"""
    end = self.end_time or datetime.now()
    return (end - self.start_time).total_seconds()

@property
def bite_rate(self) -> float:
    """咬钩率 = 咬钩次数 / 抛竿次数"""
    return self.total_bites / self.total_casts if self.total_casts > 0 else 0

@property  
def landing_rate(self) -> float:
    """上鱼率 = 上岸次数 / 咬钩次数"""
    return self.total_landed / self.total_bites if self.total_bites > 0 else 0
```

---

## 2. 存储设计

### 2.1 技术选型

**选择 SQLite 的理由**：

| 考虑因素 | SQLite | MySQL/PostgreSQL | JSON 文件 |
|----------|--------|------------------|-----------|
| 安装配置 | 零配置 | 需要安装服务 | 零配置 |
| 性能 | 足够 | 更强 | 差 |
| 并发 | 单用户够用 | 支持多用户 | 差 |
| 查询能力 | SQL | SQL | 需手动实现 |
| 数据量 | 几十GB | 无限 | MB级 |

**结论**：SQLite 是单用户桌面应用的最佳选择

### 2.2 表结构设计

#### sessions 表

```sql
CREATE TABLE sessions (
    id TEXT PRIMARY KEY,           -- 8位随机ID
    profile_name TEXT,             -- 配置档案名
    start_time DATETIME NOT NULL,  -- 开始时间
    end_time DATETIME,             -- 结束时间（可空）
    total_casts INTEGER DEFAULT 0,
    total_bites INTEGER DEFAULT 0,
    total_landed INTEGER DEFAULT 0,
    total_kept INTEGER DEFAULT 0,
    total_released INTEGER DEFAULT 0,
    total_broken INTEGER DEFAULT 0
);
```

#### catches 表

```sql
CREATE TABLE catches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT,               -- 外键
    timestamp DATETIME NOT NULL,
    game_time TEXT,
    map_name TEXT,
    coordinates TEXT,
    fish_name TEXT,
    fish_weight INTEGER,           -- 克
    fish_tagged INTEGER DEFAULT 0, -- 布尔
    temperature REAL,
    weather_condition TEXT,
    weather_description TEXT,
    fishing_type TEXT,
    bait_info TEXT,
    clip_distance INTEGER,
    float_depth REAL,
    action TEXT,
    fight_duration REAL,           -- 秒
    broken INTEGER DEFAULT 0,      -- 布尔
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);
```

### 2.3 索引策略

```sql
-- 时间范围查询优化
CREATE INDEX idx_catches_timestamp ON catches(timestamp);

-- 鱼类统计优化
CREATE INDEX idx_catches_fish_name ON catches(fish_name);

-- 会话关联查询优化
CREATE INDEX idx_catches_session ON catches(session_id);
```

**索引选择理由**：
- 时间查询是最常见的过滤条件
- 鱼类名称用于统计和分析
- session_id 用于关联查询

### 2.4 数据类型转换

#### datetime 处理

**问题**：SQLite 存储 datetime 为字符串，读取时需要解析

**解决方案**：
```python
def _row_to_session(self, row) -> SessionRecord:
    data = dict(row)
    # 解析 datetime 字段
    if isinstance(data.get('start_time'), str):
        data['start_time'] = datetime.fromisoformat(data['start_time'])
    if isinstance(data.get('end_time'), str):
        data['end_time'] = datetime.fromisoformat(data['end_time'])
    return SessionRecord(**data)
```

#### Boolean 处理

**问题**：SQLite 无原生布尔类型

**解决方案**：
```python
# 写入时
cursor.execute(..., (1 if catch.fish_tagged else 0,))

# 读取时
data['fish_tagged'] = bool(data.get('fish_tagged', 0))
```

---

## 3. Analytics 设计

### 3.1 分析功能分类

| 类别 | 方法 | 用途 |
|------|------|------|
| 汇总统计 | `get_overall_summary` | 首页显示 |
| 会话分析 | `get_session_summary` | 会话详情 |
| 鱼类分析 | `get_fish_ranking`, `get_fish_weight_distribution` | 了解收获 |
| 地点分析 | `get_map_statistics` | 选择钓场 |
| 时间分析 | `get_hourly_distribution`, `get_daily_catches` | 找最佳时间 |
| 效率分析 | `get_efficiency_metrics` | 优化策略 |
| 饵料分析 | `get_bait_effectiveness` | 选择饵料 |

### 3.2 设计决策

#### 决策 1：计算在内存还是数据库

**分析**：

| 方式 | 优点 | 缺点 |
|------|------|------|
| SQL 聚合 | 快 | SQL 复杂 |
| Python 计算 | 灵活 | 数据量大时慢 |

**方案**：混合使用
- 简单聚合（COUNT, SUM）用 SQL
- 复杂计算（分布、排名）用 Python

#### 决策 2：数据加载策略

**问题**：大量数据时性能问题

**方案**：
```python
# 使用 limit 限制
catches = self.storage.get_recent_catches(limit=9999)
```

**未来优化**：增量计算、缓存、分页

#### 决策 3：返回值设计

**原则**：返回字典而非自定义对象

**理由**：
- 易于 JSON 序列化
- GUI 可直接使用
- 无需额外数据类

**示例**：
```python
def get_fish_ranking(self, limit=10) -> List[Dict[str, Any]]:
    return [
        {
            "fish_name": "Common Carp",
            "count": 42,
            "avg_weight": 1500,
            "max_weight": 3200,
        },
        ...
    ]
```

### 3.3 分布计算

#### 重量分布算法

```python
def get_fish_weight_distribution(self, fish_name):
    weights = [c.fish_weight for c in catches if c.fish_name == fish_name]
    
    min_w = min(weights)
    max_w = max(weights)
    
    # 创建10个等宽桶
    bucket_size = (max_w - min_w) / 10
    buckets = [0] * 10
    
    for w in weights:
        bucket_idx = min(int((w - min_w) / bucket_size), 9)
        buckets[bucket_idx] += 1
    
    return {
        "min_weight": min_w,
        "max_weight": max_w,
        "weight_buckets": buckets,  # 用于柱状图
        "bucket_size": bucket_size,
    }
```

#### 时间分布算法

```python
def get_hourly_distribution(self):
    hourly = {h: 0 for h in range(24)}
    
    for catch in catches:
        if catch.game_time:
            hour = int(catch.game_time.split(":")[0])
            hourly[hour] += 1
    
    return hourly  # {0: 5, 1: 3, ..., 23: 8}
```

---

## 4. 数据完整性

### 4.1 约束设计

| 约束 | 实现方式 |
|------|----------|
| 非空 | `NOT NULL` |
| 外键 | `FOREIGN KEY` |
| 默认值 | `DEFAULT` |
| 范围验证 | 应用层 |

### 4.2 错误处理

```python
@contextmanager
def _get_connection(self):
    conn = sqlite3.connect(self.db_path)
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        conn.close()
```

### 4.3 数据迁移策略

**当前状态**：无版本管理

**未来计划**：
1. 添加 `schema_version` 表
2. 实现迁移脚本
3. 启动时自动升级

---

## 5. 查询优化

### 5.1 常用查询模式

| 查询 | 索引使用 | 优化建议 |
|------|----------|----------|
| 最近N条 | timestamp | 使用 LIMIT |
| 按鱼类统计 | fish_name | GROUP BY |
| 会话的捕获 | session_id | WHERE + ORDER |

### 5.2 复杂查询示例

#### 最常捕获的鱼

```sql
SELECT fish_name, COUNT(*) as count
FROM catches
GROUP BY fish_name
ORDER BY count DESC
LIMIT 1;
```

#### 各地图的捕获统计

```sql
SELECT 
    map_name,
    COUNT(*) as total,
    AVG(fish_weight) as avg_weight
FROM catches
WHERE map_name IS NOT NULL
GROUP BY map_name
ORDER BY total DESC;
```

---

## 6. 数据导出（规划）

### 6.1 导出格式

| 格式 | 用途 | 状态 |
|------|------|------|
| CSV | 电子表格分析 | 待实现 |
| JSON | 程序处理 | 待实现 |
| Excel | 报表 | 待实现 |

### 6.2 导出 API 设计

```python
class DataExporter:
    def export_catches_csv(self, path: str, filters: Dict = None)
    def export_sessions_csv(self, path: str)
    def export_full_json(self, path: str)
```
