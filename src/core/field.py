"""
场地渲染模块 - 足球训练示意图工具

支持场地类型：
- 4v4: 20x30米（简化场地）
- 7v7: 40x60米（青少年比赛）
- 11v11: 68x105米（标准全场）
- half: 68x52.5米（标准半场）

绘制内容：
- 边线、中线
- 中圈、中点
- 球门（含横梁、立柱、球网示意）
- 禁区（大禁区、小禁区，11v11/half）
- 角球区（1/4圆弧）
- 罚球点

线条规格：
- 边线：3px
- 中线/禁区：2px  
- 辅助线（中圈、角球弧）：1px
"""

from typing import Tuple, Dict, Optional, Literal
from dataclasses import dataclass
from PIL import Image, ImageDraw
import math


@dataclass
class FieldDimensions:
    """场地尺寸数据类（单位：米）"""
    width: float          # 场地宽度（短边）
    length: float         # 场地长度（长边）
    goal_width: float     # 球门宽度
    goal_depth: float = 2.0  # 球门深度
    
    # 禁区相关（11v11标准，其他按比例）
    penalty_area_width: float = 40.32   # 大禁区宽度
    penalty_area_depth: float = 16.5    # 大禁区深度（距底线）
    goal_area_width: float = 18.32      # 小禁区宽度
    goal_area_depth: float = 5.5        # 小禁区深度（距底线）
    penalty_spot_distance: float = 11.0 # 点球点距底线距离
    center_circle_radius: float = 9.15  # 中圈半径
    corner_arc_radius: float = 1.0      # 角球弧半径
    
    @property
    def aspect_ratio(self) -> float:
        """长宽比"""
        return self.length / self.width
    
    def scale_to(self, base_width: float, base_penalty_width: float = 40.32) -> 'FieldDimensions':
        """按比例缩放尺寸"""
        scale = base_width / self.width
        return FieldDimensions(
            width=self.width,
            length=self.length,
            goal_width=self.goal_width,
            goal_depth=self.goal_depth,
            penalty_area_width=self.penalty_area_width * scale if self.penalty_area_width else 0,
            penalty_area_depth=self.penalty_area_depth * scale if self.penalty_area_depth else 0,
            goal_area_width=self.goal_area_width * scale if self.goal_area_width else 0,
            goal_area_depth=self.goal_area_depth * scale if self.goal_area_depth else 0,
            penalty_spot_distance=self.penalty_spot_distance * scale if self.penalty_spot_distance else 0,
            center_circle_radius=self.center_circle_radius,
            corner_arc_radius=self.corner_arc_radius
        )


# ==================== 标准场地定义 ====================

# 11v11 标准场地（FIFA标准）
FIELD_11V11 = FieldDimensions(
    width=68.0,
    length=105.0,
    goal_width=7.32,
    goal_depth=2.44,
    penalty_area_width=40.32,
    penalty_area_depth=16.5,
    goal_area_width=18.32,
    goal_area_depth=5.5,
    penalty_spot_distance=11.0,
    center_circle_radius=9.15,
    corner_arc_radius=1.0
)

# 7v7 场地（通常用于U12以下，约40x60米）
# 按11v11比例缩放
FIELD_7V7 = FieldDimensions(
    width=40.0,
    length=60.0,
    goal_width=5.0,
    goal_depth=2.0,
    penalty_area_width=24.0,      # 按比例约缩
    penalty_area_depth=10.0,      # 按比例约缩
    goal_area_width=11.0,         # 按比例约缩
    goal_area_depth=3.0,          # 按比例约缩
    penalty_spot_distance=7.0,    # 按比例约缩
    center_circle_radius=6.0,     # 适当缩小
    corner_arc_radius=1.0
)

# 4v4 场地（简化，通常20x30米，无禁区）
FIELD_4V4 = FieldDimensions(
    width=20.0,
    length=30.0,
    goal_width=3.0,
    goal_depth=1.5,
    penalty_area_width=0,         # 无大禁区
    penalty_area_depth=0,
    goal_area_width=0,            # 无小禁区
    goal_area_depth=0,
    penalty_spot_distance=0,      # 无点球点
    center_circle_radius=4.0,     # 简化的中圈
    corner_arc_radius=0.5
)

# 半场（11v11半场，52.5米长）
FIELD_HALF = FieldDimensions(
    width=68.0,
    length=52.5,
    goal_width=7.32,
    goal_depth=2.44,
    penalty_area_width=40.32,
    penalty_area_depth=16.5,
    goal_area_width=18.32,
    goal_area_depth=5.5,
    penalty_spot_distance=11.0,
    center_circle_radius=9.15,
    corner_arc_radius=1.0
)

STANDARD_FIELDS: Dict[str, FieldDimensions] = {
    "4v4": FIELD_4V4,
    "7v7": FIELD_7V7,
    "11v11": FIELD_11V11,
    "half": FIELD_HALF,
}

FieldType = Literal["4v4", "7v7", "11v11", "half"]


# ==================== 颜色定义 ====================

COLOR_GRASS = "#4CAF50"      # 草地绿色
COLOR_LINES = "#FFFFFF"      # 线条白色
COLOR_GOAL_NET = "#DDDDDD"   # 球网浅灰
COLOR_GOAL_FRAME = "#FFFFFF" # 球门白色
COLOR_END_ZONE = "#81C784"   # 端区浅绿色
COLOR_CONE = "#FF9800"       # 标志桶橙色
COLOR_MINI_GOAL = "#FFFFFF"  # 小球门白色
COLOR_ZONE_LINE = "#FFFFFF"  # 分区线白色

# 线条粗细（像素）
LINE_WIDTH_BOUNDARY = 3      # 边线
LINE_WIDTH_MAIN = 2          # 中线、禁区
LINE_WIDTH_AUX = 1           # 辅助线（中圈、角球弧）
LINE_WIDTH_ZONE = 1          # 分区虚线


class Field:
    """
    足球场地渲染类
    
    支持多种场地类型的渲染，包含完整的场地标记和坐标转换功能。
    """
    
    def __init__(self, field_type: FieldType = "4v4", 
                 dimensions: Optional[FieldDimensions] = None,
                 padding: int = 20,
                 end_zone_depth: float = 5.0,
                 zones: int = 0,
                 cones: Optional[list] = None,
                 mini_goals: Optional[list] = None):
        """
        初始化场地
        
        Args:
            field_type: 场地类型 (4v4/7v7/11v11/half)
            dimensions: 自定义尺寸（可选，覆盖默认）
            padding: 边距（像素）
            end_zone_depth: 端区深度（米），默认5米
            zones: 分区数量（0表示不绘制分区线）
            cones: 标志桶列表，格式为 [{"x": 10, "y": 10}, ...]
            mini_goals: 小球门列表，格式为 [{"x": 0, "y": 50, "width": 3}, ...]
        """
        if dimensions:
            self.dimensions = dimensions
        elif field_type in STANDARD_FIELDS:
            self.dimensions = STANDARD_FIELDS[field_type]
        else:
            raise ValueError(f"未知场地类型: {field_type}，可用类型: {list(STANDARD_FIELDS.keys())}")
        
        self.field_type = field_type
        self.pixels_per_meter = 20.0  # 默认比例
        self.padding = padding
        self.end_zone_depth = end_zone_depth
        self.zones = zones
        self.cones = cones or []
        self.mini_goals = mini_goals or []
        self._image: Optional[Image.Image] = None
        self._draw: Optional[ImageDraw.Draw] = None
    
    def set_scale(self, target_width: int, target_height: Optional[int] = None) -> None:
        """
        根据目标尺寸设置缩放比例
        
        Args:
            target_width: 目标图片宽度（像素）
            target_height: 目标图片高度（可选，自动计算保持比例）
        """
        available_width = target_width - 2 * self.padding
        self.pixels_per_meter = available_width / self.dimensions.width
    
    def meters_to_pixels(self, meters: float) -> int:
        """
        米转换为像素
        
        Args:
            meters: 米数
            
        Returns:
            像素数（取整）
        """
        return int(round(meters * self.pixels_per_meter))
    
    # 别名，用于向后兼容
    to_pixels = meters_to_pixels
    
    def pixels_to_meters(self, pixels: int) -> float:
        """
        像素转换为米
        
        Args:
            pixels: 像素数
            
        Returns:
            米数
        """
        return pixels / self.pixels_per_meter
    
    def percent_to_pixels(self, x_percent: float, y_percent: float) -> Tuple[int, int]:
        """
        百分比坐标转换为像素坐标
        
        坐标系：
        - 原点在左上角 (0%, 0%)
        - X轴向右（宽度方向）
        - Y轴向下（长度方向）
        - (100%, 100%) 为右下角
        
        Args:
            x_percent: X位置百分比 (0-100)
            y_percent: Y位置百分比 (0-100)
            
        Returns:
            (x_pixel, y_pixel) 像素坐标
        """
        x = self.padding + int(self.meters_to_pixels(self.dimensions.width) * x_percent / 100)
        y = self.padding + int(self.meters_to_pixels(self.dimensions.length) * y_percent / 100)
        return (x, y)
    
    def meters_to_coords(self, x_meters: float, y_meters: float) -> Tuple[int, int]:
        """
        米坐标转换为像素坐标
        
        坐标系原点在场地的左下角(0,0)
        - X轴：0 ~ width（从左到右）
        - Y轴：0 ~ length（从下到上，转换为像素时Y轴向下）
        
        Args:
            x_meters: X位置（米，从左边界起）
            y_meters: Y位置（米，从底部边界起）
            
        Returns:
            (x_pixel, y_pixel) 像素坐标
        """
        x = self.padding + self.meters_to_pixels(x_meters)
        y = self.padding + self.meters_to_pixels(self.dimensions.length - y_meters)
        return (x, y)
    
    def get_field_size_pixels(self) -> Tuple[int, int]:
        """
        获取场地尺寸（像素）
        
        Returns:
            (width_px, length_px) 场地宽高（不含边距）
        """
        return (
            self.meters_to_pixels(self.dimensions.width),
            self.meters_to_pixels(self.dimensions.length)
        )
    
    def get_image_size(self) -> Tuple[int, int]:
        """
        获取完整图片尺寸（含边距）
        
        Returns:
            (width, height) 图片尺寸
        """
        field_w, field_h = self.get_field_size_pixels()
        return (field_w + 2 * self.padding, field_h + 2 * self.padding)
    
    def _init_canvas(self, bg_color: str = COLOR_GRASS) -> None:
        """初始化画布"""
        img_size = self.get_image_size()
        self._image = Image.new("RGB", img_size, bg_color)
        self._draw = ImageDraw.Draw(self._image)
    
    def _field_to_image(self, x: int, y: int) -> Tuple[int, int]:
        """将场地内坐标（相对场地左上角）转换为图片坐标"""
        return (self.padding + x, self.padding + y)
    
    # ==================== 绘制辅助方法 ====================
    
    def _draw_line(self, x1: int, y1: int, x2: int, y2: int, 
                   width: int = LINE_WIDTH_MAIN, color: str = COLOR_LINES) -> None:
        """绘制线条（场地坐标）"""
        if self._draw is None:
            return
        x1_img, y1_img = self._field_to_image(x1, y1)
        x2_img, y2_img = self._field_to_image(x2, y2)
        self._draw.line([(x1_img, y1_img), (x2_img, y2_img)], fill=color, width=width)
    
    def _draw_rect(self, x: int, y: int, w: int, h: int, 
                   outline: str = COLOR_LINES, width: int = LINE_WIDTH_MAIN) -> None:
        """绘制矩形（场地坐标）"""
        if self._draw is None:
            return
        x_img, y_img = self._field_to_image(x, y)
        self._draw.rectangle(
            [(x_img, y_img), (x_img + w, y_img + h)],
            outline=outline,
            width=width
        )
    
    def _draw_arc(self, x: int, y: int, radius: int, 
                  start: int, end: int, width: int = LINE_WIDTH_AUX) -> None:
        """绘制圆弧（场地坐标，圆心在场地内）"""
        if self._draw is None:
            return
        x_img, y_img = self._field_to_image(x, y)
        # PIL的arc使用外接矩形定义
        bbox = [(x_img - radius, y_img - radius), 
                (x_img + radius, y_img + radius)]
        self._draw.arc(bbox, start=start, end=end, fill=COLOR_LINES, width=width)
    
    def _draw_ellipse(self, x: int, y: int, radius: int, 
                      width: int = LINE_WIDTH_AUX) -> None:
        """绘制椭圆/圆（场地坐标，圆心在场地内）"""
        if self._draw is None:
            return
        x_img, y_img = self._field_to_image(x, y)
        bbox = [(x_img - radius, y_img - radius), 
                (x_img + radius, y_img + radius)]
        self._draw.ellipse(bbox, outline=COLOR_LINES, width=width)
    
    def _draw_dot(self, x: int, y: int, radius: int = 3, 
                  color: str = COLOR_LINES) -> None:
        """绘制圆点（场地坐标）"""
        if self._draw is None:
            return
        x_img, y_img = self._field_to_image(x, y)
        bbox = [(x_img - radius, y_img - radius), 
                (x_img + radius, y_img + radius)]
        self._draw.ellipse(bbox, fill=color)
    
    def _draw_polygon(self, points: list, fill: Optional[str] = None, 
                      outline: Optional[str] = None, width: int = 1) -> None:
        """绘制多边形（场地坐标）"""
        if self._draw is None:
            return
        img_points = [self._field_to_image(p[0], p[1]) for p in points]
        self._draw.polygon(img_points, fill=fill, outline=outline)
    
    def _draw_text(self, x: int, y: int, text: str, 
                   fill: str = COLOR_LINES, font_size: int = 12) -> None:
        """绘制文字（场地坐标）"""
        if self._draw is None:
            return
        # 使用 PIL 的默认字体
        x_img, y_img = self._field_to_image(x, y)
        try:
            from PIL import ImageFont
            font = ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", font_size)
        except:
            font = ImageFont.load_default()
        self._draw.text((x_img, y_img), text, fill=fill, font=font)
    
    def _draw_dashed_line(self, x1: int, y1: int, x2: int, y2: int,
                          dash_length: int = 10, gap_length: int = 5,
                          width: int = LINE_WIDTH_ZONE, color: str = COLOR_ZONE_LINE) -> None:
        """绘制虚线（场地坐标）"""
        if self._draw is None:
            return
        
        # 计算线段总长度
        dx = x2 - x1
        dy = y2 - y1
        length = math.sqrt(dx * dx + dy * dy)
        
        if length == 0:
            return
        
        # 计算单位向量
        ux = dx / length
        uy = dy / length
        
        # 绘制虚线
        current_dist = 0
        drawing = True
        while current_dist < length:
            segment_length = dash_length if drawing else gap_length
            if current_dist + segment_length > length:
                segment_length = length - current_dist
            
            if drawing:
                start_x = x1 + ux * current_dist
                start_y = y1 + uy * current_dist
                end_x = x1 + ux * (current_dist + segment_length)
                end_y = y1 + uy * (current_dist + segment_length)
                self._draw_line(int(start_x), int(start_y), 
                               int(end_x), int(end_y), width, color)
            
            current_dist += segment_length
            drawing = not drawing
    
    # ==================== 场地元素绘制 ====================
    
    def _draw_boundary(self) -> None:
        """绘制边线（外边界）"""
        w, l = self.get_field_size_pixels()
        # 使用矩形绘制外边框
        self._draw_rect(0, 0, w, l, width=LINE_WIDTH_BOUNDARY)
    
    def _draw_center_line(self) -> None:
        """绘制中线（横向中线）"""
        w, l = self.get_field_size_pixels()
        mid_y = l // 2
        self._draw_line(0, mid_y, w, mid_y, width=LINE_WIDTH_MAIN)
    
    def _draw_center_circle(self) -> None:
        """绘制中圈和中点"""
        w, l = self.get_field_size_pixels()
        center_x = w // 2
        center_y = l // 2
        
        # 中圈
        radius = self.meters_to_pixels(self.dimensions.center_circle_radius)
        self._draw_ellipse(center_x, center_y, radius, width=LINE_WIDTH_AUX)
        
        # 中点
        self._draw_dot(center_x, center_y, radius=2)
    
    def _draw_goals(self) -> None:
        """绘制球门"""
        w, l = self.get_field_size_pixels()
        goal_width_px = self.meters_to_pixels(self.dimensions.goal_width)
        goal_depth_px = self.meters_to_pixels(self.dimensions.goal_depth)
        
        center_x = w // 2
        half_goal = goal_width_px // 2
        
        # 左球门（底部）
        goal_left_x = center_x - half_goal
        # 绘制球门柱和横梁
        # 左立柱
        self._draw_line(goal_left_x, l, goal_left_x, l + goal_depth_px, 
                       width=LINE_WIDTH_MAIN)
        # 右立柱
        self._draw_line(goal_left_x + goal_width_px, l, 
                       goal_left_x + goal_width_px, l + goal_depth_px, 
                       width=LINE_WIDTH_MAIN)
        # 横梁
        self._draw_line(goal_left_x, l + goal_depth_px,
                       goal_left_x + goal_width_px, l + goal_depth_px,
                       width=LINE_WIDTH_MAIN)
        
        # 右球门（顶部）
        # 左立柱
        self._draw_line(goal_left_x, 0, goal_left_x, -goal_depth_px, 
                       width=LINE_WIDTH_MAIN)
        # 右立柱
        self._draw_line(goal_left_x + goal_width_px, 0, 
                       goal_left_x + goal_width_px, -goal_depth_px, 
                       width=LINE_WIDTH_MAIN)
        # 横梁
        self._draw_line(goal_left_x, -goal_depth_px,
                       goal_left_x + goal_width_px, -goal_depth_px,
                       width=LINE_WIDTH_MAIN)
        
        # 简化的球网示意
        # 左球门球网
        for i in range(1, 4):
            offset = goal_depth_px * i // 4
            # 斜线示意球网
            self._draw_line(goal_left_x, l + offset, 
                           goal_left_x + goal_width_px, l + goal_depth_px,
                           width=LINE_WIDTH_AUX, color=COLOR_GOAL_NET)
        
        # 右球门球网
        for i in range(1, 4):
            offset = goal_depth_px * i // 4
            self._draw_line(goal_left_x, -goal_depth_px + offset,
                           goal_left_x + goal_width_px, -offset,
                           width=LINE_WIDTH_AUX, color=COLOR_GOAL_NET)
    
    def _draw_penalty_areas(self) -> None:
        """绘制禁区（大禁区、小禁区、点球点）"""
        if self.dimensions.penalty_area_width <= 0:
            return  # 无禁区配置
        
        w, l = self.get_field_size_pixels()
        center_x = w // 2
        
        # 大禁区尺寸
        pa_width = self.meters_to_pixels(self.dimensions.penalty_area_width)
        pa_depth = self.meters_to_pixels(self.dimensions.penalty_area_depth)
        
        # 小禁区尺寸
        ga_width = self.meters_to_pixels(self.dimensions.goal_area_width)
        ga_depth = self.meters_to_pixels(self.dimensions.goal_area_depth)
        
        half_pa = pa_width // 2
        half_ga = ga_width // 2
        
        # ===== 底部禁区（左侧球门区域） =====
        # 大禁区
        pa_left_x = center_x - half_pa
        self._draw_rect(pa_left_x, l - pa_depth, pa_width, pa_depth, 
                       width=LINE_WIDTH_MAIN)
        
        # 小禁区
        ga_left_x = center_x - half_ga
        self._draw_rect(ga_left_x, l - ga_depth, ga_width, ga_depth,
                       width=LINE_WIDTH_MAIN)
        
        # 点球点
        ps_dist = self.meters_to_pixels(self.dimensions.penalty_spot_distance)
        self._draw_dot(center_x, l - ps_dist, radius=3)
        
        # ===== 顶部禁区（右侧球门区域） =====
        # 大禁区
        self._draw_rect(pa_left_x, 0, pa_width, pa_depth,
                       width=LINE_WIDTH_MAIN)
        
        # 小禁区
        self._draw_rect(ga_left_x, 0, ga_width, ga_depth,
                       width=LINE_WIDTH_MAIN)
        
        # 点球点
        self._draw_dot(center_x, ps_dist, radius=3)
    
    def _draw_half_penalty_areas(self) -> None:
        """绘制半场禁区（仅底部）"""
        if self.dimensions.penalty_area_width <= 0:
            return
        
        w, l = self.get_field_size_pixels()
        center_x = w // 2
        
        # 大禁区
        pa_width = self.meters_to_pixels(self.dimensions.penalty_area_width)
        pa_depth = self.meters_to_pixels(self.dimensions.penalty_area_depth)
        
        # 小禁区
        ga_width = self.meters_to_pixels(self.dimensions.goal_area_width)
        ga_depth = self.meters_to_pixels(self.dimensions.goal_area_depth)
        
        half_pa = pa_width // 2
        half_ga = ga_width // 2
        
        # 仅绘制底部禁区
        pa_left_x = center_x - half_pa
        self._draw_rect(pa_left_x, l - pa_depth, pa_width, pa_depth,
                       width=LINE_WIDTH_MAIN)
        
        ga_left_x = center_x - half_ga
        self._draw_rect(ga_left_x, l - ga_depth, ga_width, ga_depth,
                       width=LINE_WIDTH_MAIN)
        
        # 点球点
        ps_dist = self.meters_to_pixels(self.dimensions.penalty_spot_distance)
        self._draw_dot(center_x, l - ps_dist, radius=3)
    
    def _draw_corner_arcs(self) -> None:
        """绘制角球区（1/4圆弧）"""
        radius = self.meters_to_pixels(self.dimensions.corner_arc_radius)
        w, l = self.get_field_size_pixels()
        
        # 左上角
        self._draw_arc(0, 0, radius, start=0, end=90, width=LINE_WIDTH_AUX)
        # 右上角
        self._draw_arc(w, 0, radius, start=90, end=180, width=LINE_WIDTH_AUX)
        # 左下角
        self._draw_arc(0, l, radius, start=270, end=360, width=LINE_WIDTH_AUX)
        # 右下角
        self._draw_arc(w, l, radius, start=180, end=270, width=LINE_WIDTH_AUX)
    
    def _draw_half_field_elements(self) -> None:
        """绘制半场特有元素（半场只有中圈的一部分等）"""
        w, l = self.get_field_size_pixels()
        center_x = w // 2
        
        # 中圈（显示一半）
        radius = self.meters_to_pixels(self.dimensions.center_circle_radius)
        # 只绘制上半部分的中圈（位于场地顶部）
        self._draw_arc(center_x, l, radius, start=180, end=360, width=LINE_WIDTH_AUX)
        
        # 中点
        self._draw_dot(center_x, l, radius=2)
    
    # ==================== 新场地分区元素 ====================
    
    def _draw_end_zones(self) -> None:
        """绘制端区（场地两端的浅色矩形区域）"""
        if self.end_zone_depth <= 0:
            return
        
        w, l = self.get_field_size_pixels()
        end_zone_px = self.meters_to_pixels(self.end_zone_depth)
        
        # 确保端区深度不超过场地长度的一半
        if end_zone_px * 2 >= l:
            return
        
        # 绘制顶部端区（使用填充矩形）
        if self._draw:
            x_img, y_img = self._field_to_image(0, 0)
            self._draw.rectangle(
                [(x_img, y_img), (x_img + w, y_img + end_zone_px)],
                fill=COLOR_END_ZONE
            )
            # 添加标签
            label_x = w // 2
            label_y = end_zone_px // 2
            self._draw_text(label_x, label_y - 8, "端区", fill="#FFFFFF", font_size=14)
            self._draw_text(label_x, label_y + 8, "End Zone", fill="#FFFFFF", font_size=10)
        
        # 绘制底部端区
        if self._draw:
            x_img, y_img = self._field_to_image(0, l - end_zone_px)
            self._draw.rectangle(
                [(x_img, y_img), (x_img + w, y_img + end_zone_px)],
                fill=COLOR_END_ZONE
            )
            # 添加标签
            label_x = w // 2
            label_y = l - end_zone_px // 2
            self._draw_text(label_x, label_y - 8, "端区", fill="#FFFFFF", font_size=14)
            self._draw_text(label_x, label_y + 8, "End Zone", fill="#FFFFFF", font_size=10)
    
    def _draw_cones(self) -> None:
        """绘制标志桶（橙色三角形）"""
        if not self.cones:
            return
        
        for cone in self.cones:
            x = cone.get("x", 0)
            y = cone.get("y", 0)
            
            # 将米坐标转换为像素坐标
            x_px = self.meters_to_pixels(x)
            y_px = self.meters_to_pixels(self.dimensions.length - y)
            
            # 三角形大小（固定像素大小）
            size = 8
            
            # 绘制三角形（倒置）
            points = [
                (x_px, y_px - size),      # 顶点
                (x_px - size, y_px + size),  # 左下
                (x_px + size, y_px + size),  # 右下
            ]
            self._draw_polygon(points, fill=COLOR_CONE, outline="#E65100", width=1)
    
    def _draw_mini_goals(self) -> None:
        """绘制小球门（简化图标，适合4v4场地）"""
        if not self.mini_goals:
            return
        
        for goal in self.mini_goals:
            x = goal.get("x", 0)
            y = goal.get("y", 50)  # 默认在中间
            width_m = goal.get("width", 3)
            
            # 转换为像素
            x_px = self.meters_to_pixels(x)
            y_px = self.meters_to_pixels(self.dimensions.length - y)
            width_px = self.meters_to_pixels(width_m)
            height_px = self.meters_to_pixels(1.0)  # 固定高度1米
            
            half_width = width_px // 2
            
            # 根据位置决定球门朝向
            if x <= 0 or x <= self.dimensions.width * 0.1:  # 左侧
                # 向右开放的球门
                self._draw_line(x_px, y_px - half_width, x_px, y_px + half_width, 
                               width=LINE_WIDTH_MAIN, color=COLOR_MINI_GOAL)
                self._draw_line(x_px, y_px - half_width, x_px + height_px, y_px - half_width,
                               width=LINE_WIDTH_MAIN, color=COLOR_MINI_GOAL)
                self._draw_line(x_px, y_px + half_width, x_px + height_px, y_px + half_width,
                               width=LINE_WIDTH_MAIN, color=COLOR_MINI_GOAL)
            elif x >= self.dimensions.width or x >= self.dimensions.width * 0.9:  # 右侧
                # 向左开放的球门
                self._draw_line(x_px, y_px - half_width, x_px, y_px + half_width,
                               width=LINE_WIDTH_MAIN, color=COLOR_MINI_GOAL)
                self._draw_line(x_px, y_px - half_width, x_px - height_px, y_px - half_width,
                               width=LINE_WIDTH_MAIN, color=COLOR_MINI_GOAL)
                self._draw_line(x_px, y_px + half_width, x_px - height_px, y_px + half_width,
                               width=LINE_WIDTH_MAIN, color=COLOR_MINI_GOAL)
            else:  # 中间位置，绘制完整的小球门框
                half_height = height_px // 2
                self._draw_rect(x_px - half_height, y_px - half_width, 
                               height_px, width_px,
                               outline=COLOR_MINI_GOAL, width=LINE_WIDTH_MAIN)
    
    def _draw_zone_dividers(self) -> None:
        """绘制分区虚线（将场地分为2-3个区域）"""
        if self.zones < 2:
            return
        
        w, l = self.get_field_size_pixels()
        
        # 根据分区数量计算分割位置
        for i in range(1, self.zones):
            y = l * i // self.zones
            self._draw_dashed_line(0, y, w, y, dash_length=15, gap_length=10,
                                   width=LINE_WIDTH_ZONE, color=COLOR_ZONE_LINE)
    
    # ==================== 主渲染方法 ====================
    
    def render(self, width: int = 800) -> Image.Image:
        """
        渲染场地图片
        
        Args:
            width: 输出图片宽度（像素）
            
        Returns:
            PIL Image对象
        """
        # 设置比例
        self.set_scale(width)
        
        # 初始化画布
        self._init_canvas()
        
        # 绘制端区（在底层）
        self._draw_end_zones()
        
        # 通用元素
        self._draw_boundary()
        self._draw_goals()
        self._draw_corner_arcs()
        
        # 根据场地类型绘制特定元素
        if self.field_type == "4v4":
            self._draw_center_line()
            self._draw_center_circle()
            # 4v4简化，无禁区
            
        elif self.field_type == "7v7":
            self._draw_center_line()
            self._draw_center_circle()
            self._draw_penalty_areas()
            
        elif self.field_type == "11v11":
            self._draw_center_line()
            self._draw_center_circle()
            self._draw_penalty_areas()
            
        elif self.field_type == "half":
            # 半场无中线，中圈只画一半
            self._draw_half_field_elements()
            self._draw_half_penalty_areas()
        
        # 绘制分区虚线
        self._draw_zone_dividers()
        
        # 绘制标志桶和小球门
        self._draw_cones()
        self._draw_mini_goals()
        
        return self._image
    
    def save(self, path: str, width: int = 800, format: str = "PNG") -> None:
        """
        渲染并保存场地图片
        
        Args:
            path: 保存路径
            width: 图片宽度
            format: 图片格式
        """
        img = self.render(width)
        img.save(path, format=format)
    
    def get_image(self) -> Optional[Image.Image]:
        """获取当前渲染的图片（如已渲染）"""
        return self._image


# ==================== 便捷函数 ====================

def create_field(field_type: FieldType = "4v4", width: int = 800) -> Image.Image:
    """
    快速创建场地图片
    
    Args:
        field_type: 场地类型
        width: 图片宽度
        
    Returns:
        PIL Image对象
    """
    field = Field(field_type)
    return field.render(width)


def get_field_info() -> Dict[str, Dict]:
    """
    获取所有支持的场地类型信息
    
    Returns:
        场地类型信息的字典
    """
    info = {}
    for name, dims in STANDARD_FIELDS.items():
        info[name] = {
            "width": dims.width,
            "length": dims.length,
            "goal_width": dims.goal_width,
            "aspect_ratio": dims.aspect_ratio,
            "has_penalty_area": dims.penalty_area_width > 0,
        }
    return info


# ==================== 测试代码 ====================

if __name__ == "__main__":
    import os
    
    # 测试输出目录
    test_dir = "/tmp/soccer_fields"
    os.makedirs(test_dir, exist_ok=True)
    
    # 测试所有场地类型
    for field_type in ["4v4", "7v7", "11v11", "half"]:
        print(f"生成 {field_type} 场地...")
        field = Field(field_type)
        img = field.render(width=800)
        path = os.path.join(test_dir, f"field_{field_type}.png")
        img.save(path)
        print(f"  已保存: {path} ({img.size[0]}x{img.size[1]})")
        
        # 测试坐标转换
        px, py = field.percent_to_pixels(50, 50)
        print(f"  中心点坐标: ({px}, {py})")
        mx, my = field.meters_to_coords(34, 52.5)
        print(f"  34x52.5米坐标: ({mx}, {my})")
    
    # 测试新功能：场地分区
    print("\n测试场地分区功能...")
    
    # 测试端区 + 分区虚线
    field_with_zones = Field(
        "4v4",
        end_zone_depth=5,
        zones=3,
        cones=[
            {"x": 5, "y": 5},
            {"x": 15, "y": 5},
            {"x": 5, "y": 25},
            {"x": 15, "y": 25},
        ],
        mini_goals=[
            {"x": 0, "y": 15, "width": 3},
            {"x": 20, "y": 15, "width": 3},
        ]
    )
    img = field_with_zones.render(width=800)
    path = os.path.join(test_dir, "field_with_zones.png")
    img.save(path)
    print(f"  已保存: {path} (含端区、分区线、标志桶、小球门)")
    
    # 测试端区（标准11v11）
    field_end_zones = Field(
        "11v11",
        end_zone_depth=10,
        zones=2
    )
    img = field_end_zones.render(width=800)
    path = os.path.join(test_dir, "field_end_zones.png")
    img.save(path)
    print(f"  已保存: {path} (11v11场地，含10米端区，2分区)")
    
    print(f"\n测试图片已保存到: {test_dir}")
