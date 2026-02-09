# 标准模板库清单 (T-001 ~ T-020)

## 模板统计
- **总计**: 20个模板
- **分类**: 6个类别
- **年龄段**: 3个级别

## 模板清单

### 基础模板 (T-001 ~ T-010)

| 编号 | 名称 | 分类 | 年龄段 | 时长 |
|------|------|------|--------|------|
| T-001 | 4v4标准站位 | tactical | U9-U11 | 15min |
| T-002 | 三角传接球 | technical | U9-U11 | 10min |
| T-003 | 1v1攻防对决 | technical | U9-U11 | 12min |
| T-004 | 2v1进攻配合 | tactical | U9-U11 | 12min |
| T-005 | 3v2抢球 | tactical | U10-U12 | 15min |
| T-006 | 4v4越线比赛 | game | U9-U12 | 20min |
| T-007 | 城市游戏 | warmup | U6-U8 | 15min |
| T-008 | 红绿灯带球 | warmup | U6-U10 | 10min |
| T-009 | 5v2控球练习 | technical | U11-U14 | 15min |
| T-010 | 攻防转换 | tactical | U12-U14 | 18min |

### 进阶模板 (T-011 ~ T-020)

| 编号 | 名称 | 分类 | 年龄段 | 时长 |
|------|------|------|--------|------|
| T-011 | 基础头球练习 | heading | U10-U12 | 12min |
| T-012 | 头球射门练习 | heading | U11-U14 | 15min |
| T-013 | 头球解围练习 | heading | U12-U14 | 12min |
| T-014 | 门将接球扑救 | goalkeeper | U9-U14 | 15min |
| T-015 | 门将出击接球 | goalkeeper | U10-U14 | 15min |
| T-016 | 门将脚下球处理 | goalkeeper | U11-U14 | 12min |
| T-017 | 套边插上配合 | tactical | U11-U14 | 15min |
| T-018 | 撞墙二过一 | tactical | U10-U14 | 12min |
| T-019 | 第三人跑位 | tactical | U12-U14 | 15min |
| T-020 | 快速反击战术 | tactical | U12-U14 | 20min |

## 分类统计

| 分类 | 名称 | 数量 |
|------|------|------|
| warmup | 热身练习 | 2个 |
| technical | 技术练习 | 3个 |
| tactical | 战术练习 | 9个 |
| game | 比赛形式 | 1个 |
| goalkeeper | 门将专项 | 3个 |
| heading | 头球专项 | 3个 |

## 年龄段统计

| 年龄段 | 名称 | 数量 |
|--------|------|------|
| U6-U8 | 6-8岁初学者 | 2个 |
| U9-U11 | 9-11岁进阶 | 6个 |
| U12-U14 | 12-14岁高阶 | 9个 |

## 新增字段

每个模板现在包含以下新字段：

- `detail_description`: 详细练习说明（包含设置、流程、变化）
- `cones`: 标志桶位置列表 `[(x, y), ...]`
- `mini_goals`: 小球门位置 `[(start, end), ...]`
- `end_zone`: 是否有端区 `bool`
- `end_zone_rect`: 端区位置 `(x, y, w, h)`

## TemplateManager 便捷方法

```python
manager = TemplateManager()

# 按分类列出
manager.list_by_category("tactical")

# 按年龄段列出  
manager.list_by_age("U9-U11")

# 获取随机模板
manager.get_random_template()
manager.get_random_template(category="warmup")
manager.get_random_template(age_group="U12-U14")

# 其他辅助方法
manager.get_categories()    # 获取所有分类
manager.get_age_groups()    # 获取所有年龄段
manager.count()             # 获取模板总数
```

## 使用示例

```python
from src.templates.standard import (
    TemplateManager, 
    get_template, 
    get_random_template,
    TEMPLATE_CATEGORIES
)

# 获取特定模板
template = get_template("T-001")

# 获取随机热身模板
warmup = get_random_template(category="warmup")

# 使用管理器
manager = TemplateManager()
tactical_templates = manager.list_by_category("tactical")
```
