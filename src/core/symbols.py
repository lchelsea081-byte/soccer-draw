"""
足球训练示意图 - 符号库模块
提供完整的符号系统和绘制辅助函数
"""

from dataclasses import dataclass, field
from typing import Tuple, List, Optional, Dict, Any
from enum import Enum, auto


class SymbolType(Enum):
    """符号类型枚举"""
    PLAYER_RED = auto()      # 红色进攻球员
    PLAYER_BLUE = auto()     # 蓝色防守球员
    PLAYER_YELLOW = auto()   # 黄色中立球员
    BALL = auto()            # 足球
    CONE = auto()            # 标志桶
    ROUTE_PASS = auto()      # 传球路线
    ROUTE_RUN = auto()       # 跑位路线
    ROUTE_DRIBBLE = auto()   # 带球路线
    LABEL_TEXT = auto()      # 文字标注
    LABEL_DIMENSION = auto() # 尺寸标注


class PlayerRole(Enum):
    """球员角色"""
    ATTACKER = "attacker"    # 进攻方
    DEFENDER = "defender"    # 防守方
    NEUTRAL = "neutral"      # 中立/教练


@dataclass
class SymbolStyle:
    """
    符号样式数据类
    
    Attributes:
        color: 主要颜色（十六进制）
        secondary_color: 次要颜色（十六进制）
        size: 基础尺寸（相对场地比例，0-1）
        border_color: 边框颜色
        border_width: 边框宽度（像素）
        shape: 形状类型 ('circle', 'triangle', 'icon')
        font_size: 字体大小（相对比例）
        font_color: 字体颜色
        opacity: 透明度 (0-1)
        line_style: 线条样式 ('solid', 'dashed', 'dotted')
        line_width: 线条宽度
        arrow_head_size: 箭头头部大小
    """
    color: str = "#000000"
    secondary_color: str = "#FFFFFF"
    size: float = 0.03
    border_color: str = "#000000"
    border_width: float = 1.0
    shape: str = "circle"
    font_size: float = 0.012
    font_color: str = "#FFFFFF"
    opacity: float = 1.0
    line_style: str = "solid"
    line_width: float = 2.0
    arrow_head_size: float = 0.015


# 预定义颜色方案
COLORS = {
    # 球员颜色
    "player_red": "#E53935",      # 红色进攻
    "player_blue": "#1E88E5",     # 蓝色防守
    "player_yellow": "#FDD835",   # 黄色中立
    
    # 装备颜色
    "ball_black": "#212121",      # 足球黑色
    "ball_white": "#FAFAFA",      # 足球白色
    "cone_orange": "#FB8C00",     # 标志桶橙色
    
    # 路线颜色
    "route_pass": "#2196F3",      # 传球路线蓝色（虚线+箭头）
    "route_run": "#43A047",       # 跑位路线绿色（实线+箭头）
    "route_dribble": "#9C27B0",   # 带球路线紫色（波浪线）
    
    # 标注颜色
    "label_text": "#212121",      # 文字标注
    "label_dimension": "#616161", # 尺寸标注
    
    # 通用颜色
    "white": "#FFFFFF",
    "black": "#000000",
    "transparent": "#00000000",
}


# 符号默认样式配置
DEFAULT_STYLES: Dict[SymbolType, SymbolStyle] = {
    SymbolType.PLAYER_RED: SymbolStyle(
        color=COLORS["player_red"],
        secondary_color=COLORS["white"],
        size=0.035,
        border_color=COLORS["black"],
        border_width=1.5,
        shape="circle",
        font_size=0.018,
        font_color=COLORS["white"],
    ),
    SymbolType.PLAYER_BLUE: SymbolStyle(
        color=COLORS["player_blue"],
        secondary_color=COLORS["white"],
        size=0.035,
        border_color=COLORS["black"],
        border_width=1.5,
        shape="circle",
        font_size=0.018,
        font_color=COLORS["white"],
    ),
    SymbolType.PLAYER_YELLOW: SymbolStyle(
        color=COLORS["player_yellow"],
        secondary_color=COLORS["black"],
        size=0.035,
        border_color=COLORS["black"],
        border_width=1.5,
        shape="circle",
        font_size=0.018,
        font_color=COLORS["black"],
    ),
    SymbolType.BALL: SymbolStyle(
        color=COLORS["ball_white"],
        secondary_color=COLORS["ball_black"],
        size=0.02,
        border_color=COLORS["black"],
        border_width=1.0,
        shape="icon",
        font_size=0.0,
    ),
    SymbolType.CONE: SymbolStyle(
        color=COLORS["cone_orange"],
        secondary_color=COLORS["white"],
        size=0.018,
        border_color=COLORS["black"],
        border_width=1.0,
        shape="triangle",
        font_size=0.0,
    ),
    SymbolType.ROUTE_PASS: SymbolStyle(
        color=COLORS["route_pass"],
        secondary_color=COLORS["white"],
        size=0.0,
        border_color=COLORS["route_pass"],
        border_width=0.0,
        shape="line",
        line_style="dashed",
        line_width=2.5,
        arrow_head_size=0.012,
    ),
    SymbolType.ROUTE_RUN: SymbolStyle(
        color=COLORS["route_run"],
        secondary_color=COLORS["white"],
        size=0.0,
        border_color=COLORS["route_run"],
        border_width=0.0,
        shape="line",
        line_style="solid",
        line_width=3.0,
        arrow_head_size=0.015,
    ),
    SymbolType.ROUTE_DRIBBLE: SymbolStyle(
        color=COLORS["route_dribble"],
        secondary_color=COLORS["white"],
        size=0.0,
        border_color=COLORS["route_dribble"],
        border_width=0.0,
        shape="line",
        line_style="wavy",
        line_width=2.5,
        arrow_head_size=0.0,  # 带球路线无箭头
    ),
    SymbolType.LABEL_TEXT: SymbolStyle(
        color=COLORS["label_text"],
        secondary_color=COLORS["white"],
        size=0.0,
        border_color=COLORS["transparent"],
        border_width=0.0,
        shape="text",
        font_size=0.02,
        font_color=COLORS["label_text"],
    ),
    SymbolType.LABEL_DIMENSION: SymbolStyle(
        color=COLORS["label_dimension"],
        secondary_color=COLORS["white"],
        size=0.0,
        border_color=COLORS["label_dimension"],
        border_width=1.0,
        shape="dimension",
        font_size=0.016,
        font_color=COLORS["label_dimension"],
        line_style="solid",
        line_width=1.5,
    ),
}


def get_symbol_style(symbol_type: SymbolType) -> SymbolStyle:
    """
    获取符号的默认样式
    
    Args:
        symbol_type: 符号类型
        
    Returns:
        SymbolStyle: 符号样式对象
    """
    return DEFAULT_STYLES.get(symbol_type, SymbolStyle())


def scale_symbol_style(style: SymbolStyle, scale_factor: float) -> SymbolStyle:
    """
    按比例缩放符号样式
    
    Args:
        style: 原始样式
        scale_factor: 缩放因子（1.0为原始大小）
        
    Returns:
        SymbolStyle: 缩放后的新样式
    """
    return SymbolStyle(
        color=style.color,
        secondary_color=style.secondary_color,
        size=style.size * scale_factor,
        border_color=style.border_color,
        border_width=style.border_width * scale_factor,
        shape=style.shape,
        font_size=style.font_size * scale_factor,
        font_color=style.font_color,
        opacity=style.opacity,
        line_style=style.line_style,
        line_width=style.line_width * scale_factor,
        arrow_head_size=style.arrow_head_size * scale_factor,
    )


def calculate_field_relative_size(
    field_width: float, 
    field_height: float, 
    relative_size: float
) -> float:
    """
    计算相对于场地的实际像素尺寸
    
    Args:
        field_width: 场地宽度（像素）
        field_height: 场地高度（像素）
        relative_size: 相对尺寸（0-1，基于场地较短边）
        
    Returns:
        float: 实际像素尺寸
    """
    min_dimension = min(field_width, field_height)
    return min_dimension * relative_size


def get_player_draw_params(
    x: float,
    y: float,
    number: int,
    role: PlayerRole = PlayerRole.ATTACKER,
    field_width: float = 1000,
    field_height: float = 700,
    scale: float = 1.0,
) -> Dict[str, Any]:
    """
    获取球员符号的绘制参数
    
    Args:
        x: 中心点X坐标（相对场地，0-1）
        y: 中心点Y坐标（相对场地，0-1）
        number: 球员号码
        role: 球员角色
        field_width: 场地宽度（像素）
        field_height: 场地高度（像素）
        scale: 缩放因子
        
    Returns:
        Dict: 绘制参数字典
    """
    # 根据角色选择符号类型
    symbol_map = {
        PlayerRole.ATTACKER: SymbolType.PLAYER_RED,
        PlayerRole.DEFENDER: SymbolType.PLAYER_BLUE,
        PlayerRole.NEUTRAL: SymbolType.PLAYER_YELLOW,
    }
    
    symbol_type = symbol_map.get(role, SymbolType.PLAYER_RED)
    style = get_symbol_style(symbol_type)
    
    if scale != 1.0:
        style = scale_symbol_style(style, scale)
    
    # 计算实际像素尺寸
    pixel_x = x * field_width
    pixel_y = y * field_height
    pixel_radius = calculate_field_relative_size(field_width, field_height, style.size / 2)
    pixel_font_size = calculate_field_relative_size(field_width, field_height, style.font_size)
    
    return {
        "type": "player",
        "x": pixel_x,
        "y": pixel_y,
        "number": number,
        "radius": pixel_radius,
        "color": style.color,
        "border_color": style.border_color,
        "border_width": style.border_width,
        "font_size": pixel_font_size,
        "font_color": style.font_color,
        "role": role.value,
    }


def get_ball_draw_params(
    x: float,
    y: float,
    field_width: float = 1000,
    field_height: float = 700,
    scale: float = 1.0,
) -> Dict[str, Any]:
    """
    获取足球符号的绘制参数
    
    Args:
        x: 中心点X坐标（相对场地，0-1）
        y: 中心点Y坐标（相对场地，0-1）
        field_width: 场地宽度（像素）
        field_height: 场地高度（像素）
        scale: 缩放因子
        
    Returns:
        Dict: 绘制参数字典
    """
    style = get_symbol_style(SymbolType.BALL)
    
    if scale != 1.0:
        style = scale_symbol_style(style, scale)
    
    pixel_x = x * field_width
    pixel_y = y * field_height
    pixel_radius = calculate_field_relative_size(field_width, field_height, style.size / 2)
    
    return {
        "type": "ball",
        "x": pixel_x,
        "y": pixel_y,
        "radius": pixel_radius,
        "color": style.color,
        "secondary_color": style.secondary_color,
        "border_color": style.border_color,
        "border_width": style.border_width,
        "pattern": "soccer",  # 足球图案类型
    }


def get_cone_draw_params(
    x: float,
    y: float,
    field_width: float = 1000,
    field_height: float = 700,
    scale: float = 1.0,
    rotation: float = 0.0,
) -> Dict[str, Any]:
    """
    获取标志桶符号的绘制参数
    
    Args:
        x: 中心点X坐标（相对场地，0-1）
        y: 中心点Y坐标（相对场地，0-1）
        field_width: 场地宽度（像素）
        field_height: 场地高度（像素）
        scale: 缩放因子
        rotation: 旋转角度（度）
        
    Returns:
        Dict: 绘制参数字典
    """
    style = get_symbol_style(SymbolType.CONE)
    
    if scale != 1.0:
        style = scale_symbol_style(style, scale)
    
    pixel_x = x * field_width
    pixel_y = y * field_height
    pixel_size = calculate_field_relative_size(field_width, field_height, style.size)
    
    return {
        "type": "cone",
        "x": pixel_x,
        "y": pixel_y,
        "size": pixel_size,
        "color": style.color,
        "secondary_color": style.secondary_color,
        "border_color": style.border_color,
        "border_width": style.border_width,
        "rotation": rotation,
        "points": calculate_triangle_points(pixel_x, pixel_y, pixel_size, rotation),
    }


def calculate_triangle_points(
    cx: float, 
    cy: float, 
    size: float, 
    rotation: float = 0.0
) -> List[Tuple[float, float]]:
    """
    计算三角形顶点坐标
    
    Args:
        cx: 中心X坐标
        cy: 中心Y坐标
        size: 三角形大小
        rotation: 旋转角度（度）
        
    Returns:
        List[Tuple[float, float]]: 三个顶点的坐标列表
    """
    import math
    
    angle_rad = math.radians(rotation)
    half_size = size / 2
    height = size * math.sqrt(3) / 2
    
    # 基础三角形顶点（指向上方）
    base_points = [
        (cx, cy - height * 2/3),           # 顶点
        (cx - half_size, cy + height / 3),  # 左下
        (cx + half_size, cy + height / 3),  # 右下
    ]
    
    # 应用旋转
    if rotation != 0:
        rotated_points = []
        for px, py in base_points:
            dx = px - cx
            dy = py - cy
            new_x = cx + dx * math.cos(angle_rad) - dy * math.sin(angle_rad)
            new_y = cy + dx * math.sin(angle_rad) + dy * math.cos(angle_rad)
            rotated_points.append((new_x, new_y))
        return rotated_points
    
    return base_points


def get_route_draw_params(
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float,
    route_type: SymbolType,
    field_width: float = 1000,
    field_height: float = 700,
    scale: float = 1.0,
    curved: bool = False,
    control_point: Optional[Tuple[float, float]] = None,
) -> Dict[str, Any]:
    """
    获取路线符号的绘制参数
    
    Args:
        start_x: 起点X坐标（相对场地，0-1）
        start_y: 起点Y坐标（相对场地，0-1）
        end_x: 终点X坐标（相对场地，0-1）
        end_y: 终点Y坐标（相对场地，0-1）
        route_type: 路线类型（ROUTE_PASS/ROUTE_RUN/ROUTE_DRIBBLE）
        field_width: 场地宽度（像素）
        field_height: 场地高度（像素）
        scale: 缩放因子
        curved: 是否使用曲线
        control_point: 曲线控制点（相对坐标）
        
    Returns:
        Dict: 绘制参数字典
    """
    if route_type not in [
        SymbolType.ROUTE_PASS, 
        SymbolType.ROUTE_RUN, 
        SymbolType.ROUTE_DRIBBLE
    ]:
        raise ValueError(f"Invalid route type: {route_type}")
    
    style = get_symbol_style(route_type)
    
    if scale != 1.0:
        style = scale_symbol_style(style, scale)
    
    pixel_start = (start_x * field_width, start_y * field_height)
    pixel_end = (end_x * field_width, end_y * field_height)
    pixel_line_width = max(1, style.line_width * scale)
    pixel_arrow_size = calculate_field_relative_size(
        field_width, field_height, style.arrow_head_size
    )
    
    result = {
        "type": "route",
        "route_style": route_type.name.lower(),
        "start": pixel_start,
        "end": pixel_end,
        "color": style.color,
        "line_style": style.line_style,
        "line_width": pixel_line_width,
        "arrow_head_size": pixel_arrow_size,
        "curved": curved,
    }
    
    if curved and control_point:
        result["control_point"] = (
            control_point[0] * field_width,
            control_point[1] * field_height
        )
    
    return result


def get_label_draw_params(
    x: float,
    y: float,
    text: str,
    label_type: SymbolType = SymbolType.LABEL_TEXT,
    field_width: float = 1000,
    field_height: float = 700,
    scale: float = 1.0,
    align: str = "center",
    background: bool = False,
) -> Dict[str, Any]:
    """
    获取文字标注的绘制参数
    
    Args:
        x: X坐标（相对场地，0-1）
        y: Y坐标（相对场地，0-1）
        text: 标注文字
        label_type: 标注类型
        field_width: 场地宽度（像素）
        field_height: 场地高度（像素）
        scale: 缩放因子
        align: 对齐方式 ('left', 'center', 'right')
        background: 是否显示背景
        
    Returns:
        Dict: 绘制参数字典
    """
    style = get_symbol_style(label_type)
    
    if scale != 1.0:
        style = scale_symbol_style(style, scale)
    
    pixel_x = x * field_width
    pixel_y = y * field_height
    pixel_font_size = calculate_field_relative_size(field_width, field_height, style.font_size)
    
    return {
        "type": "label",
        "label_style": label_type.name.lower(),
        "x": pixel_x,
        "y": pixel_y,
        "text": text,
        "font_size": pixel_font_size,
        "font_color": style.font_color,
        "align": align,
        "background": background,
        "background_color": style.secondary_color if background else None,
    }


def get_dimension_draw_params(
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float,
    value: Optional[str] = None,
    field_width: float = 1000,
    field_height: float = 700,
    scale: float = 1.0,
    offset: float = 0.05,
) -> Dict[str, Any]:
    """
    获取尺寸标注的绘制参数
    
    Args:
        start_x: 起点X坐标（相对场地，0-1）
        start_y: 起点Y坐标（相对场地，0-1）
        end_x: 终点X坐标（相对场地，0-1）
        end_y: 终点Y坐标（相对场地，0-1）
        value: 标注值（可选，自动计算距离）
        field_width: 场地宽度（像素）
        field_height: 场地高度（像素）
        scale: 缩放因子
        offset: 标注线偏移（相对场地比例）
        
    Returns:
        Dict: 绘制参数字典
    """
    style = get_symbol_style(SymbolType.LABEL_DIMENSION)
    
    if scale != 1.0:
        style = scale_symbol_style(style, scale)
    
    pixel_start = (start_x * field_width, start_y * field_height)
    pixel_end = (end_x * field_width, end_y * field_height)
    pixel_offset = offset * min(field_width, field_height)
    pixel_line_width = max(1, style.line_width * scale)
    pixel_font_size = calculate_field_relative_size(field_width, field_height, style.font_size)
    
    # 计算标注值（如果未提供）
    if value is None:
        import math
        distance = math.sqrt((end_x - start_x) ** 2 + (end_y - start_y) ** 2)
        # 假设场地为105m x 68m的标准足球场
        field_length_m = 105.0
        actual_distance = distance * field_length_m
        value = f"{actual_distance:.1f}m"
    
    # 计算标注线位置（垂直偏移）
    import math
    dx = end_x - start_x
    dy = end_y - start_y
    length = math.sqrt(dx ** 2 + dy ** 2)
    
    if length > 0:
        # 垂直方向偏移
        perp_x = -dy / length * offset
        perp_y = dx / length * offset
        
        label_start = (start_x + perp_x, start_y + perp_y)
        label_end = (end_x + perp_x, end_y + perp_y)
    else:
        label_start = (start_x, start_y)
        label_end = (end_x, end_y)
    
    pixel_label_start = (label_start[0] * field_width, label_start[1] * field_height)
    pixel_label_end = (label_end[0] * field_width, label_end[1] * field_height)
    
    # 标注文字位置
    mid_x = (label_start[0] + label_end[0]) / 2
    mid_y = (label_start[1] + label_end[1]) / 2
    
    return {
        "type": "dimension",
        "start": pixel_start,
        "end": pixel_end,
        "label_start": pixel_label_start,
        "label_end": pixel_label_end,
        "label_x": mid_x * field_width,
        "label_y": mid_y * field_height,
        "value": value,
        "color": style.color,
        "line_width": pixel_line_width,
        "font_size": pixel_font_size,
        "font_color": style.font_color,
        "offset": pixel_offset,
    }


def create_custom_style(
    base_type: SymbolType,
    color: Optional[str] = None,
    size: Optional[float] = None,
    border_color: Optional[str] = None,
    font_color: Optional[str] = None,
    **kwargs
) -> SymbolStyle:
    """
    基于默认样式创建自定义样式
    
    Args:
        base_type: 基础符号类型
        color: 自定义颜色
        size: 自定义大小
        border_color: 自定义边框颜色
        font_color: 自定义字体颜色
        **kwargs: 其他自定义属性
        
    Returns:
        SymbolStyle: 自定义样式对象
    """
    base_style = get_symbol_style(base_type)
    
    # 创建属性字典
    style_dict = {
        "color": color if color is not None else base_style.color,
        "secondary_color": kwargs.get("secondary_color", base_style.secondary_color),
        "size": size if size is not None else base_style.size,
        "border_color": border_color if border_color is not None else base_style.border_color,
        "border_width": kwargs.get("border_width", base_style.border_width),
        "shape": kwargs.get("shape", base_style.shape),
        "font_size": kwargs.get("font_size", base_style.font_size),
        "font_color": font_color if font_color is not None else base_style.font_color,
        "opacity": kwargs.get("opacity", base_style.opacity),
        "line_style": kwargs.get("line_style", base_style.line_style),
        "line_width": kwargs.get("line_width", base_style.line_width),
        "arrow_head_size": kwargs.get("arrow_head_size", base_style.arrow_head_size),
    }
    
    return SymbolStyle(**style_dict)


# 便捷函数
def get_attacker_style(scale: float = 1.0) -> SymbolStyle:
    """获取进攻球员样式"""
    return scale_symbol_style(get_symbol_style(SymbolType.PLAYER_RED), scale)


def get_defender_style(scale: float = 1.0) -> SymbolStyle:
    """获取防守球员样式"""
    return scale_symbol_style(get_symbol_style(SymbolType.PLAYER_BLUE), scale)


def get_neutral_style(scale: float = 1.0) -> SymbolStyle:
    """获取中立球员样式"""
    return scale_symbol_style(get_symbol_style(SymbolType.PLAYER_YELLOW), scale)


def get_pass_route_style(scale: float = 1.0) -> SymbolStyle:
    """获取传球路线样式"""
    return scale_symbol_style(get_symbol_style(SymbolType.ROUTE_PASS), scale)


def get_run_route_style(scale: float = 1.0) -> SymbolStyle:
    """获取跑位路线样式"""
    return scale_symbol_style(get_symbol_style(SymbolType.ROUTE_RUN), scale)


def get_dribble_route_style(scale: float = 1.0) -> SymbolStyle:
    """获取带球路线样式"""
    return scale_symbol_style(get_symbol_style(SymbolType.ROUTE_DRIBBLE), scale)


class SymbolLibrary:
    """符号库管理类（向后兼容）"""
    
    def __init__(self):
        self.styles = DEFAULT_STYLES.copy()
    
    def get_symbol(self, name: str) -> SymbolStyle:
        """获取符号样式"""
        # 名称映射
        name_map = {
            "player_red": SymbolType.PLAYER_RED,
            "player_blue": SymbolType.PLAYER_BLUE,
            "player_yellow": SymbolType.PLAYER_YELLOW,
            "ball": SymbolType.BALL,
            "cone": SymbolType.CONE,
        }
        
        if name in name_map:
            return get_symbol_style(name_map[name])
        
        # 尝试直接解析
        try:
            symbol_type = SymbolType[name.upper()]
            return get_symbol_style(symbol_type)
        except KeyError:
            raise ValueError(f"未知符号: {name}")
    
    def add_symbol(self, name: str, style: SymbolStyle) -> None:
        """添加自定义符号"""
        self.styles[name] = style
    
    def update_symbol(self, name: str, **kwargs) -> None:
        """更新符号属性"""
        if name in self.styles:
            symbol = self.styles[name]
            for key, value in kwargs.items():
                if hasattr(symbol, key):
                    setattr(symbol, key, value)


# 导出列表
__all__ = [
    # 枚举
    "SymbolType",
    "PlayerRole",
    
    # 数据类
    "SymbolStyle",
    
    # 类
    "SymbolLibrary",
    
    # 常量
    "COLORS",
    "DEFAULT_STYLES",
    
    # 核心函数
    "get_symbol_style",
    "scale_symbol_style",
    "calculate_field_relative_size",
    "create_custom_style",
    
    # 绘制参数函数
    "get_player_draw_params",
    "get_ball_draw_params",
    "get_cone_draw_params",
    "get_route_draw_params",
    "get_label_draw_params",
    "get_dimension_draw_params",
    "calculate_triangle_points",
    
    # 便捷函数
    "get_attacker_style",
    "get_defender_style",
    "get_neutral_style",
    "get_pass_route_style",
    "get_run_route_style",
    "get_dribble_route_style",
]
