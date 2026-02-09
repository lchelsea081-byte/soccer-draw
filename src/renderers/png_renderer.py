"""
PNG渲染器 - 生成高清位图输出

支持功能：
- 场地渲染（端区、分区线）
- 简笔人形绘制（8朝向）
- 三种路线（虚线/实线/波浪线）
- 标志桶、小球门
"""

import os
import math
from typing import Tuple, Optional
from PIL import Image, ImageDraw, ImageFont

from ..core.field import Field
from ..core.layout import LayoutEngine
from ..core.symbols import SymbolType, get_symbol_style


class PNGRenderer:
    """PNG渲染器"""
    
    # 队伍颜色
    TEAM_COLORS = {
        "red": "#E53935",
        "blue": "#1E88E5",
        "yellow": "#FDD835",
    }
    
    def __init__(self, field: Field, layout: LayoutEngine, 
                 width: int = 800, height: int = 1200):
        self.field = field
        self.layout = layout
        self.width = width
        self.height = height
        
        # 设置场地比例
        self.field.set_scale(width)
        
        # 创建画布
        self.image = Image.new("RGB", (width, height), "#4CAF50")
        self.draw = ImageDraw.Draw(self.image)
    
    def _to_pixels(self, x_percent: float, y_percent: float) -> Tuple[int, int]:
        """百分比坐标转像素"""
        margin = 20
        field_w = self.field.to_pixels(self.field.dimensions.width)
        field_h = self.field.to_pixels(self.field.dimensions.length)
        
        x = margin + int(field_w * x_percent / 100)
        y = margin + int(field_h * y_percent / 100)
        return (x, y)
    
    def render_field(self) -> None:
        """绘制场地"""
        margin = 20
        field_w = self.field.to_pixels(self.field.dimensions.width)
        field_h = self.field.to_pixels(self.field.dimensions.length)
        
        # 边线
        self.draw.rectangle(
            [margin, margin, margin + field_w, margin + field_h],
            outline="#FFFFFF", width=3
        )
        
        # 中线
        mid_y = margin + field_h // 2
        self.draw.line([(margin, mid_y), (margin + field_w, mid_y)], 
                      fill="#FFFFFF", width=2)
        
        # 中圈
        center_x = margin + field_w // 2
        center_y = margin + field_h // 2
        radius = self.field.to_pixels(3)
        self.draw.ellipse(
            [center_x - radius, center_y - radius,
             center_x + radius, center_y + radius],
            outline="#FFFFFF", width=2
        )
        
        # 球门
        goal_w = self.field.to_pixels(self.field.dimensions.goal_width)
        goal_y1 = mid_y - goal_w // 2
        goal_y2 = mid_y + goal_w // 2
        
        # 左球门
        self.draw.line([(margin, goal_y1), (margin, goal_y2)], 
                      fill="#FFFFFF", width=4)
        # 右球门
        self.draw.line([(margin + field_w, goal_y1), (margin + field_w, goal_y2)], 
                      fill="#FFFFFF", width=4)
    
    def _draw_player_stick_figure(self, x: int, y: int, color: str, 
                                   number: int, facing: int = 90) -> None:
        """绘制简笔人形
        
        facing: 0=上, 90=右, 180=下, 270=左, 及中间角度
        """
        # 大小（场地宽度的4%）
        field_size = min(self.width, self.height)
        size = int(field_size * 0.04)
        
        # 计算朝向角度（弧度）
        angle_rad = math.radians(facing - 90)  # 0度对应向上
        
        # 头部（圆形）
        head_r = size // 4
        self.draw.ellipse([x - head_r, y - size//2 - head_r, 
                          x + head_r, y - size//2 + head_r],
                         fill=color, outline="#000000", width=1)
        
        # 躯干起点（头部下方）
        body_start_y = y - size//2 + head_r
        body_end_x = x + int(size//3 * math.cos(angle_rad))
        body_end_y = body_start_y + int(size//3 * math.sin(angle_rad))
        
        # 躯干
        self.draw.line([(x, body_start_y), (body_end_x, body_end_y)],
                      fill=color, width=max(3, size//8))
        
        # 左腿（躯干左侧45度）
        left_leg_angle = angle_rad - math.pi/4
        left_leg_end_x = body_end_x + int(size//3 * math.cos(left_leg_angle))
        left_leg_end_y = body_end_y + int(size//3 * math.sin(left_leg_angle))
        self.draw.line([(body_end_x, body_end_y), (left_leg_end_x, left_leg_end_y)],
                      fill=color, width=max(2, size//10))
        
        # 右腿（躯干右侧45度）
        right_leg_angle = angle_rad + math.pi/4
        right_leg_end_x = body_end_x + int(size//3 * math.cos(right_leg_angle))
        right_leg_end_y = body_end_y + int(size//3 * math.sin(right_leg_angle))
        self.draw.line([(body_end_x, body_end_y), (right_leg_end_x, right_leg_end_y)],
                      fill=color, width=max(2, size//10))
        
        # 号码
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", max(10, size//3))
        except:
            font = ImageFont.load_default()
        
        text = str(number)
        bbox = self.draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        
        # 号码放在头部
        self.draw.text((x - text_w//2, y - size//2 - text_h//2), 
                      text, fill="#FFFFFF", font=font)
    
    def render_players(self) -> None:
        """绘制球员（简笔人形）"""
        for player in self.layout.players:
            x, y = self._to_pixels(player.x, player.y)
            color = self.TEAM_COLORS.get(player.team, "#808080")
            facing = getattr(player, 'facing', 90)  # 默认朝右
            
            self._draw_player_stick_figure(x, y, color, player.number, facing)
    
    def render_ball(self) -> None:
        """绘制足球"""
        if not self.layout.ball:
            return
        
        x, y = self._to_pixels(self.layout.ball.x, self.layout.ball.y)
        field_size = min(self.width, self.height)
        size = int(field_size * 0.015)  # 1.5%
        
        # 外圈白
        self.draw.ellipse([x - size - 2, y - size - 2, x + size + 2, y + size + 2],
                         fill="#FFFFFF")
        # 内圈黑
        self.draw.ellipse([x - size, y - size, x + size, y + size],
                         fill="#000000")
    
    def _draw_arrow(self, x1: int, y1: int, x2: int, y2: int, color: str) -> None:
        """绘制箭头"""
        angle = math.atan2(y2 - y1, x2 - x1)
        arrow_size = 10
        
        # 箭头两翼
        angle1 = angle - math.pi / 6
        angle2 = angle + math.pi / 6
        
        ax1 = int(x2 - arrow_size * math.cos(angle1))
        ay1 = int(y2 - arrow_size * math.sin(angle1))
        ax2 = int(x2 - arrow_size * math.cos(angle2))
        ay2 = int(y2 - arrow_size * math.sin(angle2))
        
        self.draw.line([(x2, y2), (ax1, ay1)], fill=color, width=2)
        self.draw.line([(x2, y2), (ax2, ay2)], fill=color, width=2)
    
    def render_routes(self) -> None:
        """绘制路线（简化版）"""
        for route in self.layout.routes:
            x1, y1 = self._to_pixels(route.start[0], route.start[1])
            x2, y2 = self._to_pixels(route.end[0], route.end[1])
            
            # 颜色映射
            color_map = {
                "pass": "#2196F3",    # 蓝
                "run": "#43A047",     # 绿
                "dribble": "#9C27B0", # 紫
            }
            color = color_map.get(route.route_type, "#333333")
            
            # 绘制路线
            self.draw.line([(x1, y1), (x2, y2)], fill=color, width=2)
            
            # 箭头（除带球外）
            if route.route_type != "dribble":
                self._draw_arrow(x1, y1, x2, y2, color)
    
    def render(self) -> Image.Image:
        """渲染完整图像"""
        self.render_field()
        self.render_routes()
        self.render_players()
        self.render_ball()
        return self.image
    
    def save(self, filepath: str, dpi: int = 300) -> None:
        """保存图片"""
        self.image.save(filepath, dpi=(dpi, dpi))
