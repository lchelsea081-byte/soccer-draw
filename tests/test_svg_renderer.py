#!/usr/bin/env python3
"""
测试PNG渲染器的SVG功能
"""
import sys
import os

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from core.field import Field
from core.layout import LayoutEngine
from renderers.png_renderer import PNGRenderer


def test_svg_renderer():
    """测试SVG渲染器"""
    print("=== 测试PNG SVG渲染器 ===")
    
    # 创建场地和布局
    field = Field("4v4")
    layout = LayoutEngine(field)
    
    # 添加球员（带朝向）
    layout.add_player(30, 40, "red", 7, facing=0)    # 向上
    layout.add_player(50, 50, "red", 10, facing=90)  # 向右
    layout.add_player(70, 40, "red", 9, facing=180)  # 向下
    
    layout.add_player(30, 60, "blue", 4, facing=270) # 向左
    layout.add_player(50, 70, "blue", 5, facing=45)  # 右上
    layout.add_player(70, 60, "blue", 6, facing=135) # 右下
    
    layout.add_player(50, 30, "yellow", 1, facing=225) # 左下
    
    # 添加球
    layout.set_ball(50, 45)
    
    # 添加路线
    layout.add_route((30, 40), (50, 50), "pass")
    layout.add_route((50, 50), (70, 40), "run")
    
    # 测试SVG渲染
    print("\n1. 测试SVG渲染...")
    renderer_svg = PNGRenderer(field, layout, width=800, height=600, use_svg=True)
    img_svg = renderer_svg.render()
    
    output_dir = os.path.join(os.path.dirname(__file__), "..", "output")
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, "test_svg_players.png")
    renderer_svg.save(output_path)
    print(f"   ✓ SVG渲染结果已保存: {output_path}")
    
    # 测试圆形备选渲染
    print("\n2. 测试圆形备选渲染...")
    renderer_circle = PNGRenderer(field, layout, width=800, height=600, use_svg=False)
    img_circle = renderer_circle.render()
    
    output_path_circle = os.path.join(output_dir, "test_circle_players.png")
    renderer_circle.save(output_path_circle)
    print(f"   ✓ 圆形渲染结果已保存: {output_path_circle}")
    
    print("\n=== 测试完成 ===")
    print(f"图像尺寸: {img_svg.size}")
    print(f"球员像素大小: {renderer_svg.player_size}px")
    print(f"SVG可用: {renderer_svg.use_svg}")
    
    return True


def test_facing_angles():
    """测试朝向角度旋转"""
    print("\n=== 测试朝向角度 ===")
    
    field = Field("4v4")
    layout = LayoutEngine(field)
    
    # 测试所有8个方向
    angles = [0, 45, 90, 135, 180, 225, 270, 315]
    positions = [
        (20, 20), (40, 20), (60, 20), (80, 20),
        (20, 50), (40, 50), (60, 50), (80, 50)
    ]
    
    for i, (angle, pos) in enumerate(zip(angles, positions)):
        layout.add_player(pos[0], pos[1], "red" if i % 2 == 0 else "blue", 
                         i + 1, facing=angle)
    
    renderer = PNGRenderer(field, layout, width=1000, height=600, use_svg=True)
    img = renderer.render()
    
    output_dir = os.path.join(os.path.dirname(__file__), "..", "output")
    output_path = os.path.join(output_dir, "test_facing_angles.png")
    renderer.save(output_path)
    print(f"   ✓ 朝向测试已保存: {output_path}")
    
    return True


if __name__ == "__main__":
    try:
        test_svg_renderer()
        test_facing_angles()
        print("\n✓ 所有测试通过!")
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
