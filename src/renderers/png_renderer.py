"""
PNG渲染器 - 专业足球教材图示效果

支持功能：
- 深浅条纹草地
- 端区标记
- 完整人形球员（头+躯干+四肢，红/蓝上衣+白短裤+黑鞋）
- 8方向朝向计算
- 标志桶（橙色三角形锥桶）
- 三种路线样式：
  - 传球：虚线+箭头
  - 跑位：实线+箭头  
  - 带球：波浪线
- 标准足球（黑白五边形图案）
- 小球门
"""

import os
import math
from typing import Tuple, Optional, List
from PIL import Image, ImageDraw, ImageFont

from ..core.field import Field
from ..core.layout import LayoutEngine, Player, Ball, Route


# ============== 配色方案 ==============
COLORS = {
    # 草地
    "grass_dark": "#4CAF50",   # 草地深绿
    "grass_light": "#66BB6A",  # 草地浅绿
    "end_zone": "#81C784",     # 端区
    
    # 球员
    "jersey_red": "#E53935",   # 红队上衣
    "jersey_blue": "#1E88E5",  # 蓝队上衣
    "shorts_white": "#FFFFFF", # 白短裤
    "shoes_black": "#212121",  # 黑鞋
    "skin_tone": "#FFCC80",    # 肤色
    
    # 装备
    "cone_orange": "#FF9800",  # 标志桶
    "cone_border": "#E65100",  # 标志桶边框
    
    # 场地线条
    "line_white": "#FFFFFF",   # 白线
    "line_yellow": "#FFEB3B",  # 黄线（备用）
    
    # 路线
    "route_pass": "#2196F3",   # 传球线（虚线）
    "route_run": "#43A047",    # 跑位线（实线）
    "route_dribble": "#9C27B0", # 带球线（波浪线）
    
    # 足球
    "ball_white": "#FAFAFA",   # 足球白色
    "ball_black": "#212121",   # 足球黑色
}


class PNGRenderer:
    """专业足球训练图 PNG 渲染器"""
    
    def __init__(self, field: Field, layout: LayoutEngine, 
                 width: int = 800, height: int = 1200):
        self.field = field
        self.layout = layout
        self.width = width
        self.height = height
        
        # 设置场地比例
        self.field.set_scale(width)
        
        # 计算实际场地尺寸（像素）
        self.margin = 20
        self.field_w = self.field.meters_to_pixels(self.field.dimensions.width)
        self.field_h = self.field.meters_to_pixels(self.field.dimensions.length)
        
        # 创建画布
        self.image = Image.new("RGB", (width, height), COLORS["grass_dark"])
        self.draw = ImageDraw.Draw(self.image)
        
        # 字体缓存
        self._font_cache = {}
    
    def _get_font(self, size: int) -> ImageFont.FreeTypeFont:
        """获取字体（带缓存）"""
        if size not in self._font_cache:
            try:
                # 尝试使用系统字体
                font_paths = [
                    "/System/Library/Fonts/Helvetica.ttc",
                    "/System/Library/Fonts/PingFang.ttc",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                    "/Windows/Fonts/arial.ttf",
                ]
                for path in font_paths:
                    if os.path.exists(path):
                        self._font_cache[size] = ImageFont.truetype(path, size)
                        break
                else:
                    self._font_cache[size] = ImageFont.load_default()
            except:
                self._font_cache[size] = ImageFont.load_default()
        return self._font_cache[size]
    
    def _to_pixels(self, x_percent: float, y_percent: float) -> Tuple[int, int]:
        """百分比坐标转像素坐标"""
        x = self.margin + int(self.field_w * x_percent / 100)
        y = self.margin + int(self.field_h * y_percent / 100)
        return (x, y)
    
    def _meters_to_pixels(self, x_meters: float, y_meters: float) -> Tuple[int, int]:
        """米坐标转像素坐标（原点在左下角）"""
        x = self.margin + self.field.meters_to_pixels(x_meters)
        y = self.margin + self.field_h - self.field.meters_to_pixels(y_meters)
        return (x, y)
    
    # ============== 场地绘制 ==============
    
    def draw_field_striped(self, stripe_width_meters: float = 5.0) -> None:
        """绘制深浅交替的绿色条纹草地"""
        stripe_px = self.field.meters_to_pixels(stripe_width_meters)
        
        for i in range(0, self.field_h + stripe_px, stripe_px * 2):
            # 浅色条纹
            y1 = self.margin + i
            y2 = min(self.margin + i + stripe_px, self.margin + self.field_h)
            
            self.draw.rectangle(
                [(self.margin, y1), (self.margin + self.field_w, y2)],
                fill=COLORS["grass_light"]
            )
    
    def draw_end_zone(self, depth_meters: float = 5.0) -> None:
        """绘制上下两端的端区（浅色区域）"""
        depth_px = self.field.meters_to_pixels(depth_meters)
        
        # 顶部端区
        self.draw.rectangle(
            [(self.margin, self.margin), 
             (self.margin + self.field_w, self.margin + depth_px)],
            fill=COLORS["end_zone"]
        )
        
        # 底部端区
        self.draw.rectangle(
            [(self.margin, self.margin + self.field_h - depth_px),
             (self.margin + self.field_w, self.margin + self.field_h)],
            fill=COLORS["end_zone"]
        )
        
        # 端区标签
        font = self._get_font(14)
        label_y_top = self.margin + depth_px // 2
        label_y_bottom = self.margin + self.field_h - depth_px // 2
        
        # 顶部标签
        bbox = self.draw.textbbox((0, 0), "END ZONE", font=font)
        text_w = bbox[2] - bbox[0]
        self.draw.text(
            (self.margin + self.field_w // 2 - text_w // 2, label_y_top - 7),
            "END ZONE", fill="#FFFFFF", font=font
        )
        
        # 底部标签
        self.draw.text(
            (self.margin + self.field_w // 2 - text_w // 2, label_y_bottom - 7),
            "END ZONE", fill="#FFFFFF", font=font
        )
    
    def draw_field_lines(self) -> None:
        """绘制场地线条（边线、中线、中圈、球门等）"""
        # 边线
        self.draw.rectangle(
            [(self.margin, self.margin), 
             (self.margin + self.field_w, self.margin + self.field_h)],
            outline=COLORS["line_white"], width=3
        )
        
        # 中线
        mid_y = self.margin + self.field_h // 2
        self.draw.line(
            [(self.margin, mid_y), (self.margin + self.field_w, mid_y)],
            fill=COLORS["line_white"], width=2
        )
        
        # 中圈
        center_x = self.margin + self.field_w // 2
        center_y = mid_y
        radius = self.field.meters_to_pixels(self.field.dimensions.center_circle_radius)
        self.draw.ellipse(
            [(center_x - radius, center_y - radius),
             (center_x + radius, center_y + radius)],
            outline=COLORS["line_white"], width=2
        )
        
        # 中点
        self.draw.ellipse(
            [(center_x - 3, center_y - 3), (center_x + 3, center_y + 3)],
            fill=COLORS["line_white"]
        )
        
        # 球门
        goal_w = self.field.meters_to_pixels(self.field.dimensions.goal_width)
        goal_d = self.field.meters_to_pixels(self.field.dimensions.goal_depth)
        half_goal = goal_w // 2
        goal_x1 = center_x - half_goal
        goal_x2 = center_x + half_goal
        
        # 底部球门
        goal_y = self.margin + self.field_h
        self.draw.line([(goal_x1, goal_y), (goal_x1, goal_y + goal_d)], 
                      fill=COLORS["line_white"], width=4)
        self.draw.line([(goal_x2, goal_y), (goal_x2, goal_y + goal_d)], 
                      fill=COLORS["line_white"], width=4)
        self.draw.line([(goal_x1, goal_y + goal_d), (goal_x2, goal_y + goal_d)], 
                      fill=COLORS["line_white"], width=4)
        
        # 顶部球门
        goal_y = self.margin
        self.draw.line([(goal_x1, goal_y), (goal_x1, goal_y - goal_d)], 
                      fill=COLORS["line_white"], width=4)
        self.draw.line([(goal_x2, goal_y), (goal_x2, goal_y - goal_d)], 
                      fill=COLORS["line_white"], width=4)
        self.draw.line([(goal_x1, goal_y - goal_d), (goal_x2, goal_y - goal_d)], 
                      fill=COLORS["line_white"], width=4)
        
        # 禁区（如果有）
        if self.field.dimensions.penalty_area_width > 0:
            self._draw_penalty_areas(center_x)
    
    def _draw_penalty_areas(self, center_x: int) -> None:
        """绘制禁区"""
        pa_w = self.field.meters_to_pixels(self.field.dimensions.penalty_area_width)
        pa_d = self.field.meters_to_pixels(self.field.dimensions.penalty_area_depth)
        ga_w = self.field.meters_to_pixels(self.field.dimensions.goal_area_width)
        ga_d = self.field.meters_to_pixels(self.field.dimensions.goal_area_depth)
        
        half_pa = pa_w // 2
        half_ga = ga_w // 2
        
        # 底部大禁区
        y = self.margin + self.field_h - pa_d
        self.draw.rectangle(
            [(center_x - half_pa, y), (center_x + half_pa, y + pa_d)],
            outline=COLORS["line_white"], width=2
        )
        
        # 底部小禁区
        y = self.margin + self.field_h - ga_d
        self.draw.rectangle(
            [(center_x - half_ga, y), (center_x + half_ga, y + ga_d)],
            outline=COLORS["line_white"], width=2
        )
        
        # 底部点球点
        ps_d = self.field.meters_to_pixels(self.field.dimensions.penalty_spot_distance)
        ps_y = self.margin + self.field_h - ps_d
        self.draw.ellipse(
            [(center_x - 3, ps_y - 3), (center_x + 3, ps_y + 3)],
            fill=COLORS["line_white"]
        )
        
        # 顶部大禁区
        self.draw.rectangle(
            [(center_x - half_pa, self.margin), 
             (center_x + half_pa, self.margin + pa_d)],
            outline=COLORS["line_white"], width=2
        )
        
        # 顶部小禁区
        self.draw.rectangle(
            [(center_x - half_ga, self.margin),
             (center_x + half_ga, self.margin + ga_d)],
            outline=COLORS["line_white"], width=2
        )
        
        # 顶部点球点
        ps_y = self.margin + ps_d
        self.draw.ellipse(
            [(center_x - 3, ps_y - 3), (center_x + 3, ps_y + 3)],
            fill=COLORS["line_white"]
        )
    
    # ============== 球员绘制 ==============
    
    def draw_player_figure(self, x: int, y: int, team: str, number: int, 
                           facing: int = 90, scale: float = 1.0) -> None:
        """
        绘制完整人形球员
        
        Args:
            x, y: 中心位置（像素）
            team: 'red' 或 'blue'
            number: 球员号码
            facing: 朝向角度（0=上, 90=右, 180=下, 270=左）
            scale: 缩放比例
        """
        # 基础尺寸
        base_size = int(min(self.width, self.height) * 0.035 * scale)
        
        # 颜色选择
        jersey_color = COLORS["jersey_red"] if team == "red" else COLORS["jersey_blue"]
        shorts_color = COLORS["shorts_white"]
        shoes_color = COLORS["shoes_black"]
        skin_color = COLORS["skin_tone"]
        
        # 朝向角度（弧度）- 0度是向上（北）
        angle_rad = math.radians(facing)
        
        # 计算方向向量
        dx = math.sin(angle_rad)   # 水平分量
        dy = -math.cos(angle_rad)  # 垂直分量（Y轴向下）
        
        # ========== 头部 ==========
        head_r = int(base_size * 0.22)
        head_y = y - int(base_size * 0.55)
        
        # 绘制头部（圆形）
        self.draw.ellipse(
            [(x - head_r, head_y - head_r), (x + head_r, head_y + head_r)],
            fill=skin_color, outline="#000000", width=1
        )
        
        # ========== 躯干（上衣）==========
        # 椭圆形的躯干
        body_w = int(base_size * 0.45)
        body_h = int(base_size * 0.50)
        body_top = head_y + head_r + 2
        
        # 根据朝向调整躯干绘制
        if abs(dx) < 0.3:  # 基本垂直朝向（上下）
            # 绘制椭圆躯干
            self.draw.ellipse(
                [(x - body_w//2, body_top), (x + body_w//2, body_top + body_h)],
                fill=jersey_color, outline="#000000", width=1
            )
            
            # 躯干中心位置（用于连接四肢）
            chest_x = x
            chest_y = body_top + body_h // 2
            waist_x = x
            waist_y = body_top + body_h
            
        else:  # 侧向朝向
            # 透视效果的椭圆
            persp_w = int(body_w * (0.6 + 0.4 * abs(dx)))
            offset_x = int(body_w * 0.15 * dx)
            
            self.draw.ellipse(
                [(x - persp_w//2 + offset_x, body_top), 
                 (x + persp_w//2 + offset_x, body_top + body_h)],
                fill=jersey_color, outline="#000000", width=1
            )
            
            chest_x = x + offset_x
            chest_y = body_top + body_h // 3
            waist_x = x + offset_x
            waist_y = body_top + body_h
        
        # 在躯干上绘制号码
        font = self._get_font(max(10, int(base_size * 0.25)))
        num_str = str(number)
        bbox = self.draw.textbbox((0, 0), num_str, font=font)
        num_w = bbox[2] - bbox[0]
        num_h = bbox[3] - bbox[1]
        
        # 号码阴影（增加可读性）
        self.draw.text(
            (chest_x - num_w//2 + 1, chest_y - num_h//2 + 1),
            num_str, fill="#000000", font=font
        )
        self.draw.text(
            (chest_x - num_w//2, chest_y - num_h//2),
            num_str, fill="#FFFFFF", font=font
        )
        
        # ========== 短裤 ==========
        shorts_w = int(base_size * 0.48)
        shorts_h = int(base_size * 0.25)
        shorts_top = waist_y - 2
        
        # 短裤主体
        self.draw.rounded_rectangle(
            [(x - shorts_w//2, shorts_top), (x + shorts_w//2, shorts_top + shorts_h)],
            radius=3, fill=shorts_color, outline="#000000", width=1
        )
        
        # 裤腿分割线
        self.draw.line([(x, shorts_top), (x, shorts_top + shorts_h)],
                      fill="#CCCCCC", width=1)
        
        hips_y = shorts_top + shorts_h // 2
        groin_y = shorts_top + shorts_h
        
        # ========== 手臂 ==========
        arm_w = int(base_size * 0.12)
        arm_len = int(base_size * 0.45)
        
        # 左臂（自然摆动）
        left_shoulder_x = chest_x - body_w//3
        left_shoulder_y = chest_y
        
        # 根据朝向计算手臂角度
        left_arm_angle = angle_rad - math.pi/6  # 稍微向后
        left_hand_x = left_shoulder_x + int(arm_len * math.sin(left_arm_angle))
        left_hand_y = left_shoulder_y - int(arm_len * math.cos(left_arm_angle))
        
        self.draw.line([(left_shoulder_x, left_shoulder_y), (left_hand_x, left_hand_y)],
                      fill=skin_color, width=arm_w)
        self.draw.ellipse(
            [(left_hand_x - arm_w//2, left_hand_y - arm_w//2),
             (left_hand_x + arm_w//2, left_hand_y + arm_w//2)],
            fill=skin_color
        )
        
        # 右臂
        right_shoulder_x = chest_x + body_w//3
        right_shoulder_y = chest_y
        
        right_arm_angle = angle_rad + math.pi/6  # 稍微向前
        right_hand_x = right_shoulder_x + int(arm_len * math.sin(right_arm_angle))
        right_hand_y = right_shoulder_y - int(arm_len * math.cos(right_arm_angle))
        
        self.draw.line([(right_shoulder_x, right_shoulder_y), (right_hand_x, right_hand_y)],
                      fill=skin_color, width=arm_w)
        self.draw.ellipse(
            [(right_hand_x - arm_w//2, right_hand_y - arm_w//2),
             (right_hand_x + arm_w//2, right_hand_y + arm_w//2)],
            fill=skin_color
        )
        
        # ========== 腿部 ==========
        leg_w = int(base_size * 0.14)
        thigh_len = int(base_size * 0.40)
        calf_len = int(base_size * 0.40)
        
        # 左腿
        left_hip_x = x - shorts_w//4
        left_hip_y = groin_y
        
        # 大腿角度
        left_thigh_angle = angle_rad - math.pi/8
        left_knee_x = left_hip_x + int(thigh_len * math.sin(left_thigh_angle))
        left_knee_y = left_hip_y - int(thigh_len * math.cos(left_thigh_angle))
        
        self.draw.line([(left_hip_x, left_hip_y), (left_knee_x, left_knee_y)],
                      fill=skin_color, width=leg_w)
        
        # 小腿
        left_calf_angle = left_thigh_angle - math.pi/10
        left_foot_x = left_knee_x + int(calf_len * math.sin(left_calf_angle))
        left_foot_y = left_knee_y - int(calf_len * math.cos(left_calf_angle))
        
        self.draw.line([(left_knee_x, left_knee_y), (left_foot_x, left_foot_y)],
                      fill=skin_color, width=leg_w - 2)
        
        # 左鞋
        shoe_w = int(base_size * 0.18)
        shoe_h = int(base_size * 0.10)
        self.draw.ellipse(
            [(left_foot_x - shoe_w//2, left_foot_y - shoe_h//2),
             (left_foot_x + shoe_w//2, left_foot_y + shoe_h//2)],
            fill=shoes_color, outline="#000000", width=1
        )
        
        # 右腿
        right_hip_x = x + shorts_w//4
        right_hip_y = groin_y
        
        # 大腿角度
        right_thigh_angle = angle_rad + math.pi/8
        right_knee_x = right_hip_x + int(thigh_len * math.sin(right_thigh_angle))
        right_knee_y = right_hip_y - int(thigh_len * math.cos(right_thigh_angle))
        
        self.draw.line([(right_hip_x, right_hip_y), (right_knee_x, right_knee_y)],
                      fill=skin_color, width=leg_w)
        
        # 小腿
        right_calf_angle = right_thigh_angle + math.pi/10
        right_foot_x = right_knee_x + int(calf_len * math.sin(right_calf_angle))
        right_foot_y = right_knee_y - int(calf_len * math.cos(right_calf_angle))
        
        self.draw.line([(right_knee_x, right_knee_y), (right_foot_x, right_foot_y)],
                      fill=skin_color, width=leg_w - 2)
        
        # 右鞋
        self.draw.ellipse(
            [(right_foot_x - shoe_w//2, right_foot_y - shoe_h//2),
             (right_foot_x + shoe_w//2, right_foot_y + shoe_h//2)],
            fill=shoes_color, outline="#000000", width=1
        )
    
    def draw_players(self) -> None:
        """绘制所有球员"""
        for player in self.layout.players:
            x, y = self._to_pixels(player.x, player.y)
            facing = getattr(player, 'facing', 90)  # 默认朝右
            self.draw_player_figure(x, y, player.team, player.number, facing)
    
    # ============== 标志桶绘制 ==============
    
    def draw_cone(self, x: int, y: int, scale: float = 1.0) -> None:
        """
        绘制标志桶（橙色三角形锥桶）
        
        Args:
            x, y: 中心底部位置
            scale: 缩放比例
        """
        base_size = int(min(self.width, self.height) * 0.025 * scale)
        
        # 锥桶尺寸
        cone_h = int(base_size * 1.2)
        cone_w = int(base_size * 1.0)
        
        # 三角形顶点（倒三角）
        top = (x, y - cone_h)
        left = (x - cone_w//2, y)
        right = (x + cone_w//2, y)
        
        # 绘制主体
        self.draw.polygon([top, left, right], fill=COLORS["cone_orange"])
        
        # 边框
        self.draw.line([top, left], fill=COLORS["cone_border"], width=2)
        self.draw.line([left, right], fill=COLORS["cone_border"], width=2)
        self.draw.line([right, top], fill=COLORS["cone_border"], width=2)
        
        # 高光（增加立体感）
        highlight_x = x - cone_w//6
        self.draw.line([(highlight_x, y - cone_h + 4), (highlight_x - 2, y - 4)],
                      fill="#FFCC80", width=2)
    
    def draw_cones(self, cones: List[Tuple[float, float]]) -> None:
        """绘制多个标志桶（使用百分比坐标）"""
        for x_pct, y_pct in cones:
            x, y = self._to_pixels(x_pct, y_pct)
            self.draw_cone(x, y)
    
    # ============== 路线绘制 ==============
    
    def draw_route_curved(self, start: Tuple[int, int], end: Tuple[int, int],
                          route_type: str = "run", 
                          control_point: Optional[Tuple[int, int]] = None) -> None:
        """
        绘制曲线路线
        
        Args:
            start: 起点坐标
            end: 终点坐标
            route_type: 'pass'(虚线)/'run'(实线)/'dribble'(波浪线)
            control_point: 贝塞尔曲线控制点（可选，默认中点偏移）
        """
        x1, y1 = start
        x2, y2 = end
        
        # 颜色选择
        color_map = {
            "pass": COLORS["route_pass"],
            "run": COLORS["route_run"],
            "dribble": COLORS["route_dribble"]
        }
        color = color_map.get(route_type, COLORS["route_run"])
        
        # 如果没有控制点，计算默认曲线控制点（略微弯曲）
        if control_point is None:
            mid_x = (x1 + x2) // 2
            mid_y = (y1 + y2) // 2
            # 垂直于路线的偏移
            dx = x2 - x1
            dy = y2 - y1
            length = math.sqrt(dx*dx + dy*dy)
            if length > 0:
                # 偏移量为路线长度的 20%
                offset = int(length * 0.2)
                perp_x = -dy / length * offset
                perp_y = dx / length * offset
                control_point = (int(mid_x + perp_x), int(mid_y + perp_y))
            else:
                control_point = (mid_x, mid_y)
        
        cx, cy = control_point
        
        # 根据路线类型绘制
        if route_type == "pass":
            self._draw_dashed_bezier(x1, y1, cx, cy, x2, y2, color, width=2)
            self._draw_arrow_on_bezier(x1, y1, cx, cy, x2, y2, color)
        elif route_type == "dribble":
            self._draw_wavy_bezier(x1, y1, cx, cy, x2, y2, color, width=2)
        else:  # run
            self._draw_solid_bezier(x1, y1, cx, cy, x2, y2, color, width=3)
            self._draw_arrow_on_bezier(x1, y1, cx, cy, x2, y2, color)
    
    def _draw_solid_bezier(self, x1: int, y1: int, cx: int, cy: int, 
                           x2: int, y2: int, color: str, width: int = 2) -> None:
        """绘制实线贝塞尔曲线"""
        points = self._calculate_bezier_points(x1, y1, cx, cy, x2, y2, steps=50)
        for i in range(len(points) - 1):
            self.draw.line([points[i], points[i+1]], fill=color, width=width)
    
    def _draw_dashed_bezier(self, x1: int, y1: int, cx: int, cy: int,
                            x2: int, y2: int, color: str, width: int = 2,
                            dash_len: int = 10, gap_len: int = 5) -> None:
        """绘制虚线贝塞尔曲线"""
        points = self._calculate_bezier_points(x1, y1, cx, cy, x2, y2, steps=100)
        
        # 沿曲线绘制虚线
        total_dist = 0
        drawing = True
        segment_start = points[0]
        
        for i in range(1, len(points)):
            dist = math.sqrt((points[i][0] - points[i-1][0])**2 + 
                           (points[i][1] - points[i-1][1])**2)
            total_dist += dist
            
            target = dash_len if drawing else gap_len
            
            if total_dist >= target:
                if drawing:
                    self.draw.line([segment_start, points[i]], fill=color, width=width)
                total_dist = 0
                drawing = not drawing
                segment_start = points[i]
        
        # 绘制最后一段
        if drawing:
            self.draw.line([segment_start, points[-1]], fill=color, width=width)
    
    def _draw_wavy_bezier(self, x1: int, y1: int, cx: int, cy: int,
                          x2: int, y2: int, color: str, width: int = 2,
                          wave_amp: int = 4, wave_freq: float = 0.3) -> None:
        """绘制波浪线贝塞尔曲线"""
        # 获取贝塞尔曲线上的点
        base_points = self._calculate_bezier_points(x1, y1, cx, cy, x2, y2, steps=100)
        
        # 沿曲线生成波浪
        wave_points = []
        for i, (bx, by) in enumerate(base_points):
            if i == 0 or i == len(base_points) - 1:
                wave_points.append((bx, by))
                continue
            
            # 计算切线方向
            if i < len(base_points) - 1:
                dx = base_points[i+1][0] - base_points[i-1][0]
                dy = base_points[i+1][1] - base_points[i-1][1]
                length = math.sqrt(dx*dx + dy*dy)
                if length > 0:
                    # 垂直方向
                    perp_x = -dy / length
                    perp_y = dx / length
                    # 波浪偏移
                    offset = wave_amp * math.sin(i * wave_freq)
                    wave_points.append((int(bx + perp_x * offset), int(by + perp_y * offset)))
                else:
                    wave_points.append((bx, by))
        
        # 绘制波浪线
        for i in range(len(wave_points) - 1):
            self.draw.line([wave_points[i], wave_points[i+1]], fill=color, width=width)
    
    def _calculate_bezier_points(self, x1: int, y1: int, cx: int, cy: int,
                                  x2: int, y2: int, steps: int = 50) -> List[Tuple[int, int]]:
        """计算贝塞尔曲线上的点"""
        points = []
        for i in range(steps + 1):
            t = i / steps
            # 二次贝塞尔公式
            x = int((1-t)**2 * x1 + 2*(1-t)*t * cx + t**2 * x2)
            y = int((1-t)**2 * y1 + 2*(1-t)*t * cy + t**2 * y2)
            points.append((x, y))
        return points
    
    def _draw_arrow_on_bezier(self, x1: int, y1: int, cx: int, cy: int,
                               x2: int, y2: int, color: str, size: int = 10) -> None:
        """在贝塞尔曲线末端绘制箭头"""
        # 计算终点处的切线方向
        t = 0.95  # 稍微在终点前
        x_near = int((1-t)**2 * x1 + 2*(1-t)*t * cx + t**2 * x2)
        y_near = int((1-t)**2 * y1 + 2*(1-t)*t * cy + t**2 * y2)
        
        angle = math.atan2(y2 - y_near, x2 - x_near)
        
        # 箭头两翼
        angle1 = angle - math.pi / 6
        angle2 = angle + math.pi / 6
        
        ax1 = int(x2 - size * math.cos(angle1))
        ay1 = int(y2 - size * math.sin(angle1))
        ax2 = int(x2 - size * math.cos(angle2))
        ay2 = int(y2 - size * math.sin(angle2))
        
        self.draw.line([(x2, y2), (ax1, ay1)], fill=color, width=2)
        self.draw.line([(x2, y2), (ax2, ay2)], fill=color, width=2)
    
    def draw_routes(self) -> None:
        """绘制所有路线"""
        for route in self.layout.routes:
            x1, y1 = self._to_pixels(route.start[0], route.start[1])
            x2, y2 = self._to_pixels(route.end[0], route.end[1])
            self.draw_route_curved((x1, y1), (x2, y2), route.route_type)
    
    # ============== 足球绘制 ==============
    
    def draw_soccer_ball(self, x: int, y: int, scale: float = 1.0) -> None:
        """
        绘制标准足球（黑白五边形图案）
        
        Args:
            x, y: 中心位置
            scale: 缩放比例
        """
        base_size = int(min(self.width, self.height) * 0.018 * scale)
        r = base_size
        
        # 白色外圈
        self.draw.ellipse(
            [(x - r - 1, y - r - 1), (x + r + 1, y + r + 1)],
            fill=COLORS["ball_white"], outline="#000000", width=1
        )
        
        # 内部黑色五边形（简化版）
        pent_r = int(r * 0.45)
        
        # 中心五边形
        pent_points = []
        for i in range(5):
            angle = math.radians(90 + i * 72)  # 从顶部开始
            px = x + int(pent_r * math.cos(angle))
            py = y - int(pent_r * math.sin(angle))
            pent_points.append((px, py))
        
        self.draw.polygon(pent_points, fill=COLORS["ball_black"])
        
        # 连接五边形的黑色线条（简化）
        for i in range(5):
            angle = math.radians(90 + i * 72)
            px = x + int(r * 0.85 * math.cos(angle))
            py = y - int(r * 0.85 * math.sin(angle))
            self.draw.line([pent_points[i], (px, py)], fill=COLORS["ball_black"], width=1)
        
        # 高光效果
        highlight_x = x - r//3
        highlight_y = y - r//3
        self.draw.ellipse(
            [(highlight_x - 2, highlight_y - 2), (highlight_x + 2, highlight_y + 2)],
            fill="#FFFFFF"
        )
    
    def draw_ball(self) -> None:
        """绘制足球"""
        if not self.layout.ball:
            return
        x, y = self._to_pixels(self.layout.ball.x, self.layout.ball.y)
        self.draw_soccer_ball(x, y)
    
    # ============== 小球门绘制 ==============
    
    def draw_mini_goal(self, x: int, y: int, width_meters: float = 3.0,
                       facing: str = "right", scale: float = 1.0) -> None:
        """
        绘制小球门
        
        Args:
            x, y: 球门中心位置
            width_meters: 球门宽度（米）
            facing: 朝向 ('left', 'right', 'up', 'down')
            scale: 缩放比例
        """
        width_px = int(self.field.meters_to_pixels(width_meters) * scale)
        height_px = int(width_px * 0.4)  # 高度为宽度的 40%
        
        half_w = width_px // 2
        color = COLORS["line_white"]
        
        if facing == "right":
            # 向左开放
            posts = [
                (x, y - half_w),      # 上柱
                (x, y + half_w),      # 下柱
            ]
            self.draw.line([(x, y - half_w), (x, y + half_w)], fill=color, width=3)
            self.draw.line([(x, y - half_w), (x + height_px, y - half_w)], fill=color, width=3)
            self.draw.line([(x, y + half_w), (x + height_px, y + half_w)], fill=color, width=3)
            
        elif facing == "left":
            # 向右开放
            self.draw.line([(x, y - half_w), (x, y + half_w)], fill=color, width=3)
            self.draw.line([(x, y - half_w), (x - height_px, y - half_w)], fill=color, width=3)
            self.draw.line([(x, y + half_w), (x - height_px, y + half_w)], fill=color, width=3)
            
        elif facing == "down":
            # 向上开放
            self.draw.line([(x - half_w, y), (x + half_w, y)], fill=color, width=3)
            self.draw.line([(x - half_w, y), (x - half_w, y - height_px)], fill=color, width=3)
            self.draw.line([(x + half_w, y), (x + half_w, y - height_px)], fill=color, width=3)
            
        else:  # up
            # 向下开放
            self.draw.line([(x - half_w, y), (x + half_w, y)], fill=color, width=3)
            self.draw.line([(x - half_w, y), (x - half_w, y + height_px)], fill=color, width=3)
            self.draw.line([(x + half_w, y), (x + half_w, y + height_px)], fill=color, width=3)
        
        # 绘制简单的球网（斜线）
        self._draw_goal_net(x, y, half_w, height_px, facing, color)
    
    def _draw_goal_net(self, x: int, y: int, half_w: int, height: int,
                       facing: str, color: str) -> None:
        """绘制简化的球网"""
        net_color = "#CCCCCC"
        
        if facing == "right":
            for i in range(1, 4):
                offset = height * i // 4
                self.draw.line([(x + offset, y - half_w), (x + height, y - half_w + half_w * i // 4)],
                              fill=net_color, width=1)
                self.draw.line([(x + offset, y + half_w), (x + height, y + half_w - half_w * i // 4)],
                              fill=net_color, width=1)
        elif facing == "left":
            for i in range(1, 4):
                offset = height * i // 4
                self.draw.line([(x - offset, y - half_w), (x - height, y - half_w + half_w * i // 4)],
                              fill=net_color, width=1)
                self.draw.line([(x - offset, y + half_w), (x - height, y + half_w - half_w * i // 4)],
                              fill=net_color, width=1)
        elif facing == "down":
            for i in range(1, 4):
                offset = height * i // 4
                self.draw.line([(x - half_w, y + offset), (x - half_w + half_w * i // 4, y + height)],
                              fill=net_color, width=1)
                self.draw.line([(x + half_w, y + offset), (x + half_w - half_w * i // 4, y + height)],
                              fill=net_color, width=1)
        else:  # up
            for i in range(1, 4):
                offset = height * i // 4
                self.draw.line([(x - half_w, y - offset), (x - half_w + half_w * i // 4, y - height)],
                              fill=net_color, width=1)
                self.draw.line([(x + half_w, y - offset), (x + half_w - half_w * i // 4, y - height)],
                              fill=net_color, width=1)
    
    def draw_mini_goals(self, goals: List[dict]) -> None:
        """绘制多个小球门"""
        for goal in goals:
            x_pct = goal.get("x", 50)
            y_pct = goal.get("y", 50)
            width = goal.get("width", 3.0)
            facing = goal.get("facing", "right")
            
            x, y = self._to_pixels(x_pct, y_pct)
            self.draw_mini_goal(x, y, width, facing)
    
    # ============== 主渲染方法 ==============
    
    def render_field(self) -> None:
        """渲染完整场地"""
        self.draw_field_striped()
        self.draw_end_zone()
        self.draw_field_lines()
    
    def draw_players(self) -> None:
        """绘制所有球员（新API）"""
        for player in self.layout.players:
            x, y = self._to_pixels(player.x, player.y)
            facing = getattr(player, 'facing', 90)  # 默认朝右
            self.draw_player_figure(x, y, player.team, player.number, facing)
    
    def draw_ball(self) -> None:
        """绘制足球（新API）"""
        if not self.layout.ball:
            return
        x, y = self._to_pixels(self.layout.ball.x, self.layout.ball.y)
        self.draw_soccer_ball(x, y)
    
    def draw_routes(self) -> None:
        """绘制所有路线（新API）"""
        for route in self.layout.routes:
            x1, y1 = self._to_pixels(route.start[0], route.start[1])
            x2, y2 = self._to_pixels(route.end[0], route.end[1])
            self.draw_route_curved((x1, y1), (x2, y2), route.route_type)
    
    def render(self) -> Image.Image:
        """渲染完整图像"""
        self.render_field()
        self.draw_routes()
        self.draw_players()
        self.draw_ball()
        return self.image
    
    def save(self, filepath: str, dpi: int = 300) -> None:
        """保存图片"""
        self.image.save(filepath, dpi=(dpi, dpi))
    
    # ============== 向后兼容的别名 ==============
    
    def render_players(self) -> None:
        """绘制球员（向后兼容，旧API使用）"""
        self.draw_players()
    
    def render_ball(self) -> None:
        """绘制球（向后兼容，旧API使用）"""
        self.draw_ball()
    
    def render_routes(self) -> None:
        """绘制路线（向后兼容，旧API使用）"""
        self.draw_routes()


# ============== 便捷函数 ==============

def create_test_image(output_path: str = "test_output.png") -> None:
    """创建测试图片，展示所有功能"""
    from ..core.field import Field
    from ..core.layout import LayoutEngine
    
    # 创建场地
    field = Field("4v4")
    layout = LayoutEngine(field)
    
    # 添加球员（展示不同朝向）
    directions = [0, 45, 90, 135, 180, 225, 270, 315]
    for i, deg in enumerate(directions):
        x = 15 + (i % 4) * 23
        y = 25 + (i // 4) * 45
        team = "red" if i < 4 else "blue"
        layout.add_player(x, y, team, i + 1)
        # 设置朝向
        layout.players[-1].facing = deg
    
    # 添加球
    layout.set_ball(50, 50)
    
    # 添加路线
    layout.add_route((20, 30), (40, 50), "pass")
    layout.add_route((60, 30), (80, 50), "run")
    layout.add_route((40, 70), (60, 70), "dribble")
    
    # 渲染
    renderer = PNGRenderer(field, layout, width=800, height=1200)
    
    # 绘制条纹草地
    renderer.draw_field_striped()
    
    # 绘制端区
    renderer.draw_end_zone()
    
    # 绘制场地线条
    renderer.draw_field_lines()
    
    # 绘制路线
    renderer.draw_routes()
    
    # 绘制球员
    renderer.draw_players()
    
    # 绘制球
    renderer.draw_ball()
    
    # 绘制标志桶
    cones = [(10, 10), (90, 10), (10, 90), (90, 90), (50, 15)]
    renderer.draw_cones(cones)
    
    # 绘制小球门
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
    
    # 保存
    renderer.save(output_path)
    print(f"测试图片已保存: {output_path}")


if __name__ == "__main__":
    create_test_image()
