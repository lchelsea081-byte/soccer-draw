#!/usr/bin/env python3
"""
生成足球训练示意图的人形SVG图标
8个朝向 × 3种颜色 = 24个SVG文件
"""

import os
import math

# 配置
OUTPUT_DIR = "/Users/lchelsea/.openclaw/workspace/soccer-draw/assets/symbols/players"
COLORS = {
    "red": "#E53935",      # 进攻 - 红色
    "blue": "#1E88E5",     # 防守 - 蓝色  
    "yellow": "#FDD835"    # 中立 - 黄色
}
ANGLES = [0, 45, 90, 135, 180, 225, 270, 315]

def rotate_point(x, y, cx, cy, angle_deg):
    """绕中心点旋转坐标"""
    angle_rad = math.radians(angle_deg)
    cos_a = math.cos(angle_rad)
    sin_a = math.sin(angle_rad)
    
    # 平移到原点，旋转，再平移回来
    x_new = cx + (x - cx) * cos_a - (y - cy) * sin_a
    y_new = cy + (x - cx) * sin_a + (y - cy) * cos_a
    
    return x_new, y_new

def create_player_svg(color_name, color_hex, angle):
    """创建人形SVG"""
    
    # 原始坐标（0度朝向，即向上）
    # 头部中心
    head_cx, head_cy = 50, 22
    head_r = 12
    
    # 躯干（从颈部到臀部）
    body_x1, body_y1 = 50, 34  # 颈部
    body_x2, body_y2 = 50, 62  # 臀部
    
    # 左腿
    left_leg_x1, left_leg_y1 = 50, 62   # 臀部
    left_leg_x2, left_leg_y2 = 38, 88   # 左脚
    
    # 右腿
    right_leg_x1, right_leg_y1 = 50, 62  # 臀部
    right_leg_x2, right_leg_y2 = 62, 88  # 右脚
    
    # 旋转中心（身体中心）
    cx, cy = 50, 50
    
    # 旋转所有点
    head_cx_r, head_cy_r = rotate_point(head_cx, head_cy, cx, cy, angle)
    body_x1_r, body_y1_r = rotate_point(body_x1, body_y1, cx, cy, angle)
    body_x2_r, body_y2_r = rotate_point(body_x2, body_y2, cx, cy, angle)
    left_leg_x1_r, left_leg_y1_r = rotate_point(left_leg_x1, left_leg_y1, cx, cy, angle)
    left_leg_x2_r, left_leg_y2_r = rotate_point(left_leg_x2, left_leg_y2, cx, cy, angle)
    right_leg_x1_r, right_leg_y1_r = rotate_point(right_leg_x1, right_leg_y1, cx, cy, angle)
    right_leg_x2_r, right_leg_y2_r = rotate_point(right_leg_x2, right_leg_y2, cx, cy, angle)
    
    # 生成SVG
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
  <!-- 人形图标 - {color_name} - {angle}° -->
  
  <!-- 头部 -->
  <circle cx="{head_cx_r:.1f}" cy="{head_cy_r:.1f}" r="{head_r}" fill="{color_hex}"/>
  
  <!-- 躯干 -->
  <line x1="{body_x1_r:.1f}" y1="{body_y1_r:.1f}" x2="{body_x2_r:.1f}" y2="{body_y2_r:.1f}" 
        stroke="{color_hex}" stroke-width="8" stroke-linecap="round"/>
  
  <!-- 左腿 -->
  <line x1="{left_leg_x1_r:.1f}" y1="{left_leg_y1_r:.1f}" x2="{left_leg_x2_r:.1f}" y2="{left_leg_y2_r:.1f}" 
        stroke="{color_hex}" stroke-width="6" stroke-linecap="round"/>
  
  <!-- 右腿 -->
  <line x1="{right_leg_x1_r:.1f}" y1="{right_leg_y1_r:.1f}" x2="{right_leg_x2_r:.1f}" y2="{right_leg_y2_r:.1f}" 
        stroke="{color_hex}" stroke-width="6" stroke-linecap="round"/>
</svg>'''
    
    return svg

def main():
    # 确保输出目录存在
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 生成所有SVG文件
    for color_name, color_hex in COLORS.items():
        for angle in ANGLES:
            svg_content = create_player_svg(color_name, color_hex, angle)
            filename = f"player_{color_name}_{angle:03d}.svg"
            filepath = os.path.join(OUTPUT_DIR, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(svg_content)
            
            print(f"Created: {filename}")
    
    print(f"\n✅ 已生成 {len(COLORS) * len(ANGLES)} 个SVG文件到 {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
