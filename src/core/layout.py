"""
布局引擎模块

计算球员、球、路线的精确坐标
"""

from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
from .field import Field


@dataclass
class Player:
    """球员数据"""
    x: float  # 横向位置 (0-100百分比)
    y: float  # 纵向位置 (0-100百分比)
    team: str  # red/blue/yellow
    number: int
    role: Optional[str] = None
    facing: int = 0  # 朝向角度 (0-360度，0为向上/北)


@dataclass
class Ball:
    """球数据"""
    x: float
    y: float
    possession: Optional[str] = None  # 归属球员编号


@dataclass
class Route:
    """路线数据"""
    start: Tuple[float, float]
    end: Tuple[float, float]
    route_type: str  # pass/run/dribble
    label: Optional[str] = None


class LayoutEngine:
    """布局计算引擎"""
    
    def __init__(self, field: Field):
        self.field = field
        self.players: List[Player] = []
        self.ball: Optional[Ball] = None
        self.routes: List[Route] = []
    
    def add_player(self, x: float, y: float, team: str, number: int, role: str = None) -> None:
        """添加球员"""
        self.players.append(Player(x=x, y=y, team=team, number=number, role=role))
    
    def set_ball(self, x: float, y: float, possession: str = None) -> None:
        """设置球位置"""
        self.ball = Ball(x=x, y=y, possession=possession)
    
    def add_route(self, start: Tuple[float, float], end: Tuple[float, float], 
                  route_type: str = "pass", label: str = None) -> None:
        """添加路线"""
        self.routes.append(Route(start=start, end=end, route_type=route_type, label=label))
    
    def check_collisions(self, min_distance: float = 5.0) -> List[Tuple[Player, Player]]:
        """
        检查球员位置是否重叠
        
        Returns:
            重叠的球员对列表
        """
        collisions = []
        for i, p1 in enumerate(self.players):
            for p2 in self.players[i+1:]:
                dist = ((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2) ** 0.5
                if dist < min_distance:
                    collisions.append((p1, p2))
        return collisions
    
    def calculate_formations(self, formation_name: str, team: str) -> List[Player]:
        """
        计算标准阵型站位
        
        Args:
            formation_name: 阵型名称 (diamond/line/triangle)
            team: 球队颜色
        
        Returns:
            球员位置列表
        """
        formations = {
            "diamond": [
                (25, 50), (50, 25), (50, 75), (75, 50)
            ],
            "line": [
                (50, 20), (50, 40), (50, 60), (50, 80)
            ],
            "triangle": [
                (30, 50), (60, 30), (60, 70)
            ],
        }
        
        if formation_name not in formations:
            raise ValueError(f"未知阵型: {formation_name}")
        
        positions = formations[formation_name]
        players = []
        for i, (x, y) in enumerate(positions, 1):
            players.append(Player(x=x, y=y, team=team, number=i))
        
        return players
