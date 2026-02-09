# Soccer Draw 🏟️

足球训练示意图自动生成工具

## 📖 简介

基于荷兰足协（KNVB）青训体系，自动生成风格统一、符号统一的足球训练示意图。

## 🎯 核心功能

- ✅ 标准场地绘制（4v4/7v7/11v11）
- ✅ 统一符号系统（球员、球、路线、标志桶）
- ✅ 模板库（20+标准训练练习）
- ✅ 批量生成（一次生成50+张图）
- ✅ 高清输出（PNG 300dpi / SVG矢量）

## 📁 项目结构

```
soccer-draw/
├── docs/                    # 文档
│   ├── 开发文档.md
│   └── 快速开始.md         # 使用指南
├── src/                     # 源代码
│   ├── core/               # 核心引擎
│   │   ├── field.py        # 场地绘制
│   │   ├── layout.py       # 布局计算
│   │   └── symbols.py      # 符号库
│   ├── templates/          # 模板库
│   │   └── standard/       # 标准模板
│   ├── nlp/                # 自然语言解析
│   │   └── parser.py
│   ├── renderers/          # 渲染器
│   │   ├── png_renderer.py
│   │   └── svg_renderer.py
│   └── utils/              # 工具函数
├── assets/                 # 资源文件
│   └── symbols/           # 符号图标
├── tests/                  # 测试
│   ├── test_field.py      # 场地测试
│   ├── test_layout.py     # 布局测试
│   └── test_renderer.py   # 渲染器测试
├── examples/              # 示例配置
│   └── example_4v4.yaml   # 4v4示例
├── output/                # 生成的图片
└── scripts/               # 脚本工具
```

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行测试

```bash
pytest tests/ -v
```

### 使用模板生成

```bash
python -m src.main --template T-001 --output output/drill.png
```

### 使用配置文件生成

```bash
python -m src.main --config examples/example_4v4.yaml --output output/drill.png
```

---

## 💡 使用示例

### 示例 1：基本使用

最简单的用法，生成默认的4v4训练图：

```bash
python -m src.main --output output/drill1.png
```

### 示例 2：Python API 调用

```python
from src.core.field import Field
from src.core.layout import LayoutEngine
from src.renderers.png_renderer import PNGRenderer

# 创建场地
field = Field("4v4")

# 创建布局
layout = LayoutEngine(field)

# 添加球员（菱形站位）
layout.add_player(25, 50, "red", 1)   # 后卫
layout.add_player(50, 25, "red", 2)   # 左前卫
layout.add_player(50, 75, "red", 3)   # 右前卫
layout.add_player(75, 50, "red", 4)   # 前锋

# 设置球位置
layout.set_ball(50, 50, "red-2")      # 2号球员持球

# 添加传球路线
layout.add_route((50, 25), (75, 50), "pass", label="直塞")

# 渲染并保存
renderer = PNGRenderer(field, layout, width=800, height=1200)
renderer.render()
renderer.save("output/diamond_drill.png", dpi=300)
```

### 示例 3：YAML 配置文件

创建 `my_drill.yaml`：

```yaml
field:
  type: "4v4"

players:
  - number: 1
    team: "red"
    x: 25
    y: 50
  - number: 2
    team: "red"
    x: 50
    y: 25
  - number: 3
    team: "red"
    x: 50
    y: 75
  - number: 4
    team: "red"
    x: 75
    y: 50

ball:
  x: 50
  y: 50

routes:
  - type: "pass"
    start: [50, 25]
    end: [75, 50]
    label: "直塞"
```

然后运行：

```bash
python -m src.main --config my_drill.yaml --output output/my_drill.png
```

---

## 📚 文档

- [快速开始指南](docs/快速开始.md) - 完整的使用教程
- [开发文档](docs/开发文档.md) - 架构和开发说明

## 🎨 符号规范

| 元素 | 符号 | 颜色 |
|------|------|------|
| 进攻球员 | ● | 红色 #FF6B6B |
| 防守球员 | ● | 蓝色 #4ECDC4 |
| 中立球员 | ● | 黄色 #FFE66D |
| 足球 | ◎ | 黑白相间 |
| 传球路线 | → | 黑色虚线 |
| 跑动路线 | ⤏ | 灰色实线 |

## 🛠️ 开发计划

- [x] 项目结构搭建
- [x] 核心功能实现
- [x] 单元测试覆盖
- [x] 使用文档编写
- [ ] 自然语言增强
- [ ] 可视化编辑器

## 🧪 测试

项目使用 pytest 进行单元测试：

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试文件
pytest tests/test_field.py -v

# 生成覆盖率报告
pytest tests/ --cov=src --cov-report=html
```

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
