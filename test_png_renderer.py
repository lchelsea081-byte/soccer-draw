#!/usr/bin/env python3
"""
PNG渲染器测试 - 专业足球教材图示效果
"""
import os
import sys

# 添加到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.core.field import Field
from src.core.layout import LayoutEngine
from src.renderers.png_renderer import PNGRenderer, COLORS


def test_player_figures():
    """测试球员人形渲染（展示8个朝向）"""
    print("测试1: 球员人形渲染...")
    
    field = Field("4v4")
    layout = LayoutEngine(field)
    
    # 8个方向，红蓝交替
    directions = [0, 45, 90, 135, 180, 225, 270, 315]
    positions = [
        (25, 25), (75, 25),
        (25, 45), (75, 45),
        (25, 65), (75, 65),
        (25, 85), (75, 85),
    ]
    
    for i, (deg, (x, y)) in enumerate(zip(directions, positions)):
        team = "red" if i % 2 == 0 else "blue"
        layout.add_player(x, y, team, i + 1)
        layout.players[-1].facing = deg
    
    renderer = PNGRenderer(field, layout, width=800, height=1000)
    renderer.render_field()
    renderer.draw_players()
    
    output_path = "output/test_players.png"
    renderer.save(output_path)
    print(f"  ✓ 已保存: {output_path}")


def test_field_elements():
    """测试场地元素（条纹、端区、标志桶、小球门）"""
    print("测试2: 场地元素渲染...")
    
    field = Field("4v4")
    layout = LayoutEngine(field)
    
    renderer = PNGRenderer(field, layout, width=800, height=1200)
    
    # 条纹草地
    renderer.draw_field_striped()
    
    # 端区
    renderer.draw_end_zone()
    
    # 场地线条
    renderer.draw_field_lines()
    
    # 标志桶
    cones = [
        (15, 15), (50, 15), (85, 15),  # 顶部
        (15, 85), (50, 85), (85, 85),  # 底部
        (15, 50), (85, 50),            # 两侧
    ]
    renderer.draw_cones(cones)
    
    # 小球门
    renderer.draw_mini_goal(
        renderer._to_pixels(0, 50)[0],
        renderer._to_pixels(0, 50)[1],
        width_meters=3.0,
        facing="right"
    )
    renderer.draw_mini_goal(
        renderer._to_pixels(100, 50)[0],
        renderer._to_pixels(100, 50)[1],
        width_meters=3.0,
        facing="left"
    )
    
    output_path = "output/test_field_elements.png"
    renderer.save(output_path)
    print(f"  ✓ 已保存: {output_path}")


def test_routes():
    """测试路线渲染（实线、虚线、波浪线）"""
    print("测试3: 路线渲染...")
    
    field = Field("4v4")
    layout = LayoutEngine(field)
    
    # 添加球员作为路线的起点/终点
    layout.add_player(20, 30, "red", 1)
    layout.add_player(50, 40, "blue", 2)
    layout.add_player(80, 30, "red", 3)
    layout.add_player(30, 70, "blue", 4)
    layout.add_player(70, 70, "red", 5)
    layout.add_player(50, 85, "blue", 6)
    
    # 传球路线（虚线）
    layout.add_route((20, 30), (50, 40), "pass")
    layout.add_route((50, 40), (80, 30), "pass")
    
    # 跑位路线（实线）
    layout.add_route((30, 70), (50, 60), "run")
    layout.add_route((70, 70), (50, 60), "run")
    
    # 带球路线（波浪线）
    layout.add_route((50, 60), (50, 85), "dribble")
    
    # 添加球
    layout.set_ball(23, 33)
    
    renderer = PNGRenderer(field, layout, width=800, height=1200)
    renderer.render_field()
    renderer.draw_routes()
    renderer.draw_players()
    renderer.draw_ball()
    
    output_path = "output/test_routes.png"
    renderer.save(output_path)
    print(f"  ✓ 已保存: {output_path}")


def test_soccer_ball():
    """测试足球渲染"""
    print("测试4: 足球渲染...")
    
    field = Field("4v4")
    layout = LayoutEngine(field)
    
    renderer = PNGRenderer(field, layout, width=600, height=600)
    
    # 绘制多个不同位置的足球
    positions = [
        (150, 150), (300, 150), (450, 150),
        (150, 300), (300, 300), (450, 300),
        (150, 450), (300, 450), (450, 450),
    ]
    
    for x, y in positions:
        renderer.draw_soccer_ball(x, y)
    
    output_path = "output/test_soccer_ball.png"
    renderer.save(output_path)
    print(f"  ✓ 已保存: {output_path}")


def test_complete_drill():
    """测试完整训练图"""
    print("测试5: 完整训练图...")
    
    field = Field("4v4")
    layout = LayoutEngine(field)
    
    # 设置球员位置和朝向，模拟一次配合进攻
    # 守门员
    layout.add_player(10, 50, "red", 1)
    layout.players[-1].facing = 90
    
    # 后卫
    layout.add_player(30, 30, "red", 2)
    layout.players[-1].facing = 45
    layout.add_player(30, 70, "red", 3)
    layout.players[-1].facing = 135
    
    # 中场
    layout.add_player(50, 40, "red", 6)
    layout.players[-1].facing = 60
    layout.add_player(50, 60, "red", 8)
    layout.players[-1].facing = 120
    
    # 前锋
    layout.add_player(75, 50, "red", 9)
    layout.players[-1].facing = 90
    
    # 防守队员（蓝队）
    defenders = [(40, 35), (40, 65), (60, 50), (80, 40), (80, 60)]
    for i, (x, y) in enumerate(defenders, 1):
        layout.add_player(x, y, "blue", i)
        # 朝向球的方向
        layout.players[-1].facing = 270
    
    # 球在中场脚下
    layout.set_ball(50, 40)
    
    # 传球路线
    layout.add_route((30, 30), (50, 40), "pass")   # 后卫传给中场
    layout.add_route((50, 40), (75, 50), "pass")   # 中场传给前锋
    
    # 跑位路线
    layout.add_route((50, 60), (70, 60), "run")    # 中场插上
    
    # 带球路线
    layout.add_route((75, 50), (85, 50), "dribble")  # 前锋突破
    
    # 标志桶（训练区域标记）
    cones = [(25, 20), (25, 80), (85, 20), (85, 80)]
    for x, y in cones:
        cx, cy = renderer._to_pixels(x, y) if 'renderer' in dir() else (0, 0)
    
    renderer = PNGRenderer(field, layout, width=800, height=1200)
    renderer.render_field()
    renderer.draw_routes()
    renderer.draw_players()
    renderer.draw_ball()
    
    # 添加标志桶
    renderer.draw_cones(cones)
    
    output_path = "output/test_complete_drill.png"
    renderer.save(output_path)
    print(f"  ✓ 已保存: {output_path}")


def test_different_field_sizes():
    """测试不同场地尺寸"""
    print("测试6: 不同场地尺寸...")
    
    for field_type in ["4v4", "7v7", "11v11"]:
        field = Field(field_type)
        layout = LayoutEngine(field)
        
        # 添加一些球员
        layout.add_player(50, 50, "red", 10)
        layout.set_ball(52, 50)
        
        width = 800 if field_type == "4v4" else 1000
        height = int(width * 1.5)
        
        renderer = PNGRenderer(field, layout, width=width, height=height)
        renderer.render()
        
        output_path = f"output/test_field_{field_type}.png"
        renderer.save(output_path)
        print(f"  ✓ 已保存: {output_path}")


def main():
    """运行所有测试"""
    print("=" * 50)
    print("PNG渲染器专业足球教材图示测试")
    print("=" * 50)
    
    # 确保输出目录存在
    os.makedirs("output", exist_ok=True)
    
    # 运行测试
    test_player_figures()
    test_field_elements()
    test_routes()
    test_soccer_ball()
    test_complete_drill()
    test_different_field_sizes()
    
    print("=" * 50)
    print("所有测试完成！")
    print("输出文件在 output/ 目录")
    print("=" * 50)


if __name__ == "__main__":
    main()
