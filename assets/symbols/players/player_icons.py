# -*- coding: utf-8 -*-
"""
足球训练示意图 - 球员图标映射
映射 (颜色, 角度) 到 SVG 文件路径

颜色说明：
- red (红色): 进攻方
- blue (蓝色): 防守方
- yellow (黄色): 中立

角度说明（顺时针）：
- 0°: 向上
- 45°: 右上
- 90°: 向右
- 135°: 右下
- 180°: 向下
- 225°: 左下
- 270°: 向左
- 315°: 左上
"""

import os

# 基础路径
ASSETS_DIR = os.path.dirname(os.path.abspath(__file__))

# 图标映射字典: {(颜色, 角度): SVG文件路径}
PLAYER_ICONS = {
    # ========== 红色 (进攻) ==========
    ("red", 0): os.path.join(ASSETS_DIR, "player_red_000.svg"),
    ("red", 45): os.path.join(ASSETS_DIR, "player_red_045.svg"),
    ("red", 90): os.path.join(ASSETS_DIR, "player_red_090.svg"),
    ("red", 135): os.path.join(ASSETS_DIR, "player_red_135.svg"),
    ("red", 180): os.path.join(ASSETS_DIR, "player_red_180.svg"),
    ("red", 225): os.path.join(ASSETS_DIR, "player_red_225.svg"),
    ("red", 270): os.path.join(ASSETS_DIR, "player_red_270.svg"),
    ("red", 315): os.path.join(ASSETS_DIR, "player_red_315.svg"),
    
    # ========== 蓝色 (防守) ==========
    ("blue", 0): os.path.join(ASSETS_DIR, "player_blue_000.svg"),
    ("blue", 45): os.path.join(ASSETS_DIR, "player_blue_045.svg"),
    ("blue", 90): os.path.join(ASSETS_DIR, "player_blue_090.svg"),
    ("blue", 135): os.path.join(ASSETS_DIR, "player_blue_135.svg"),
    ("blue", 180): os.path.join(ASSETS_DIR, "player_blue_180.svg"),
    ("blue", 225): os.path.join(ASSETS_DIR, "player_blue_225.svg"),
    ("blue", 270): os.path.join(ASSETS_DIR, "player_blue_270.svg"),
    ("blue", 315): os.path.join(ASSETS_DIR, "player_blue_315.svg"),
    
    # ========== 黄色 (中立) ==========
    ("yellow", 0): os.path.join(ASSETS_DIR, "player_yellow_000.svg"),
    ("yellow", 45): os.path.join(ASSETS_DIR, "player_yellow_045.svg"),
    ("yellow", 90): os.path.join(ASSETS_DIR, "player_yellow_090.svg"),
    ("yellow", 135): os.path.join(ASSETS_DIR, "player_yellow_135.svg"),
    ("yellow", 180): os.path.join(ASSETS_DIR, "player_yellow_180.svg"),
    ("yellow", 225): os.path.join(ASSETS_DIR, "player_yellow_225.svg"),
    ("yellow", 270): os.path.join(ASSETS_DIR, "player_yellow_270.svg"),
    ("yellow", 315): os.path.join(ASSETS_DIR, "player_yellow_315.svg"),
}

# 颜色常量
COLORS = {
    "red": "#E53935",      # 进攻 - 红色
    "blue": "#1E88E5",     # 防守 - 蓝色
    "yellow": "#FDD835",   # 中立 - 黄色
}

# 角度列表
ANGLES = [0, 45, 90, 135, 180, 225, 270, 315]

# 颜色列表
COLOR_NAMES = ["red", "blue", "yellow"]


def get_player_icon(color: str, angle: int) -> str:
    """
    获取指定颜色和角度的球员图标路径
    
    Args:
        color: 颜色名称 ("red", "blue", "yellow")
        angle: 角度 (0, 45, 90, 135, 180, 225, 270, 315)
    
    Returns:
        SVG文件的绝对路径
    
    Raises:
        ValueError: 如果颜色或角度无效
    """
    # 标准化角度（取最接近的有效角度）
    angle = ((angle + 22) // 45 * 45) % 360
    
    key = (color.lower(), angle)
    if key not in PLAYER_ICONS:
        raise ValueError(f"无效的图标配置: 颜色={color}, 角度={angle}")
    
    return PLAYER_ICONS[key]


def get_all_icons() -> dict:
    """返回所有图标映射的副本"""
    return PLAYER_ICONS.copy()


def get_icons_by_color(color: str) -> dict:
    """
    获取指定颜色的所有角度图标
    
    Returns:
        {角度: 路径} 的字典
    """
    color = color.lower()
    if color not in COLOR_NAMES:
        raise ValueError(f"无效的颜色: {color}，可用: {COLOR_NAMES}")
    
    return {angle: PLAYER_ICONS[(color, angle)] for angle in ANGLES}


def get_icons_by_angle(angle: int) -> dict:
    """
    获取指定角度的所有颜色图标
    
    Returns:
        {颜色: 路径} 的字典
    """
    angle = ((angle + 22) // 45 * 45) % 360
    if angle not in ANGLES:
        raise ValueError(f"无效的角度: {angle}，可用: {ANGLES}")
    
    return {color: PLAYER_ICONS[(color, angle)] for color in COLOR_NAMES}


if __name__ == "__main__":
    # 测试代码
    print("=== 球员图标映射 ===\n")
    
    print(f"总图标数: {len(PLAYER_ICONS)}")
    print(f"颜色: {COLOR_NAMES}")
    print(f"角度: {ANGLES}\n")
    
    # 示例
    print("示例 - 红色0度图标路径:")
    print(get_player_icon("red", 0))
    print()
    
    print("示例 - 获取红色所有角度图标:")
    for angle, path in get_icons_by_color("red").items():
        print(f"  {angle:3d}°: {os.path.basename(path)}")
    print()
    
    print("示例 - 获取90度所有颜色图标:")
    for color, path in get_icons_by_angle(90).items():
        print(f"  {color:6s}: {os.path.basename(path)}")
