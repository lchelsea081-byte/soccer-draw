"""
标准训练模板库 (T-001 ~ T-020)

基于荷兰足协青训教材 (KNVB VoetbalTechniekCoaching) 设计
涵盖U6-U14年龄段常用训练练习

模板分类：
- warmup: 热身练习
- technical: 技术练习
- tactical: 战术练习
- game: 比赛形式
- goalkeeper: 门将专项
- heading: 头球专项
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from ..core.layout import Player, Ball, Route
import random


@dataclass
class DrillTemplate:
    """训练模板定义"""
    id: str
    name: str
    description: str  # 简短描述
    field_type: str
    category: str  # warmup/technical/tactical/game/goalkeeper/heading
    age_group: str  # U6-U8/U9-U11/U12-U14
    duration: int  # 建议时长（分钟）
    
    # 新增字段
    detail_description: str = ""  # 详细练习说明
    cones: List[Tuple[float, float]] = field(default_factory=list)  # 标志桶位置 [(x, y), ...]
    mini_goals: List[Tuple[Tuple[float, float], Tuple[float, float]]] = field(default_factory=list)  # 小球门 [(start, end), ...]
    end_zone: bool = False  # 是否有端区
    end_zone_rect: Optional[Tuple[float, float, float, float]] = None  # 端区位置 (x, y, w, h)
    
    players: List[Player] = field(default_factory=list)
    ball: Optional[Ball] = None
    routes: List[Route] = field(default_factory=list)
    annotations: List[Dict] = field(default_factory=list)
    coaching_points: List[str] = field(default_factory=list)  # 教练话术要点
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "detail_description": self.detail_description,
            "field_type": self.field_type,
            "category": self.category,
            "age_group": self.age_group,
            "duration": self.duration,
            "cones": self.cones,
            "mini_goals": self.mini_goals,
            "end_zone": self.end_zone,
            "end_zone_rect": self.end_zone_rect,
            "players": [
                {"x": p.x, "y": p.y, "team": p.team, "number": p.number, "role": p.role}
                for p in self.players
            ],
            "ball": {"x": self.ball.x, "y": self.ball.y, "possession": self.ball.possession} if self.ball else None,
            "routes": [
                {"start": r.start, "end": r.end, "type": r.route_type, "label": r.label}
                for r in self.routes
            ],
            "annotations": self.annotations,
            "coaching_points": self.coaching_points,
        }


# ==================== 基础模板 (T-001 ~ T-010) ====================

STANDARD_TEMPLATES = {
    # ------------------------------------------------------------------------
    # T-001: 4v4标准站位
    # ------------------------------------------------------------------------
    "T-001": DrillTemplate(
        id="T-001",
        name="4v4标准站位",
        description="基础4v4小场地攻防站位，培养菱形阵型理解和空间意识",
        detail_description="""
        练习设置：
        - 场地：30x20米小场地
        - 人数：4v4
        - 目标：理解菱形站位，保持队形紧凑
        
        练习流程：
        1. 红队从门将开始组织进攻
        2. 边锋拉开宽度，前锋前插压迫
        3. 蓝队形成防守菱形，延缓进攻
        4. 丢球后立即转换角色
        
        变化：
        - 限制触球次数（最多3脚）
        - 必须完成5脚传球才能射门
        """,
        field_type="4v4",
        category="tactical",
        age_group="U9-U11",
        duration=15,
        cones=[(10, 50), (90, 50), (50, 10), (50, 90)],
        mini_goals=[((5, 40), (5, 60)), ((95, 40), (95, 60))],
        end_zone=False,
        players=[
            Player(x=20, y=50, team="red", number=1, role="门将/后卫"),
            Player(x=40, y=25, team="red", number=2, role="左边锋"),
            Player(x=40, y=75, team="red", number=3, role="右边锋"),
            Player(x=55, y=50, team="red", number=4, role="前锋"),
            Player(x=80, y=50, team="blue", number=5, role="门将/后卫"),
            Player(x=60, y=25, team="blue", number=6, role="左边锋"),
            Player(x=60, y=75, team="blue", number=7, role="右边锋"),
            Player(x=45, y=50, team="blue", number=8, role="前锋"),
        ],
        ball=Ball(x=50, y=50, possession="red-4"),
        routes=[
            Route(start=(55, 50), end=(40, 25), route_type="pass", label="斜传"),
            Route(start=(40, 25), end=(20, 50), route_type="pass", label="回传"),
            Route(start=(60, 25), end=(45, 50), route_type="run", label="前插"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "4v4 菱形站位"},
            {"type": "area", "x": 30, "y": 40, "w": 40, "h": 20, "label": "中场区域"},
        ],
        coaching_points=[
            "保持菱形站位，确保传球线路畅通",
            "球到哪，阵型就到哪，保持队形紧凑",
            "前锋拉边创造空间，中场跟进支援",
            "丢球后立即压迫，延缓对方进攻",
            "Verdedigen begint bij de aanval (防守从进攻开始)",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-002: 三角传接球
    # ------------------------------------------------------------------------
    "T-002": DrillTemplate(
        id="T-002",
        name="三角传接球",
        description="三人三角站位传球练习，强化第一脚触球和移动接应",
        detail_description="""
        练习设置：
        - 场地：15x15米三角形区域
        - 人数：3人一组，可设多组
        - 器材：每组3个标志桶形成三角形
        
        练习流程：
        1. 球员分别站在三角形三个顶点
        2. 顺时针传球，接球后移动至下一顶点
        3. 逐渐加快节奏，要求一脚或两脚出球
        4. 熟练后可改变传球方向
        
        变化：
        - 限制触球次数（一脚或两脚）
        - 增加移动距离（接球后跑向对角）
        - 加入防守人（2v1三角传球）
        """,
        field_type="4v4",
        category="technical",
        age_group="U9-U11",
        duration=10,
        cones=[(30, 30), (70, 30), (50, 70)],
        mini_goals=[],
        end_zone=False,
        players=[
            Player(x=30, y=30, team="red", number=1, role="传球手"),
            Player(x=70, y=30, team="red", number=2, role="接应点"),
            Player(x=50, y=70, team="red", number=3, role="枢纽点"),
        ],
        ball=Ball(x=30, y=30, possession="red-1"),
        routes=[
            Route(start=(30, 30), end=(70, 30), route_type="pass", label="地面传球"),
            Route(start=(70, 30), end=(50, 70), route_type="pass", label="斜传"),
            Route(start=(50, 70), end=(30, 30), route_type="pass", label="回传"),
            Route(start=(30, 30), end=(50, 45), route_type="run", label="三角移动"),
            Route(start=(70, 30), end=(50, 45), route_type="run", label="三角移动"),
            Route(start=(50, 70), end=(50, 45), route_type="run", label="三角移动"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "三角传球 - 一脚或两脚出球"},
            {"type": "circle", "x": 50, "y": 45, "r": 8, "label": "中央区域"},
        ],
        coaching_points=[
            "传球后立刻移动，始终保持三角形状",
            "第一脚触球朝向目标方向",
            "提前观察，传球前抬头看人",
            "传跑结合，Pass and Move",
            "保持节奏变化，快慢结合",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-003: 1v1攻防
    # ------------------------------------------------------------------------
    "T-003": DrillTemplate(
        id="T-003",
        name="1v1攻防对决",
        description="一对一攻防练习，培养过人技巧和防守姿态",
        detail_description="""
        练习设置：
        - 场地：15x10米狭长区域
        - 人数：1v1，排队轮换
        - 目标：进攻方带球过终点线得分
        
        练习流程：
        1. 进攻方从起点带球，目标是突破防守过终点线
        2. 防守方在区域内尝试抢断
        3. 抢到球或球出界则回合结束
        4. 轮换角色，每人3-5次进攻机会
        
        变化：
        - 缩小区域增加难度
        - 限时15秒完成进攻
        - 增加小球门，可射可带
        """,
        field_type="4v4",
        category="technical",
        age_group="U9-U11",
        duration=12,
        cones=[(15, 30), (15, 70), (85, 30), (85, 70)],
        mini_goals=[],
        end_zone=True,
        end_zone_rect=(80, 30, 10, 40),
        players=[
            Player(x=20, y=50, team="red", number=1, role="进攻方"),
            Player(x=50, y=50, team="blue", number=2, role="防守方"),
        ],
        ball=Ball(x=20, y=50, possession="red-1"),
        routes=[
            Route(start=(20, 50), end=(80, 50), route_type="dribble", label="突破路线"),
            Route(start=(50, 50), end=(45, 50), route_type="run", label="封堵路线"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "1v1攻防 - 进攻方过线得分"},
            {"type": "line", "x1": 85, "y1": 30, "x2": 85, "y2": 70, "label": "终点线"},
        ],
        coaching_points=[
            "进攻：变速变向，用假动作骗过防守人",
            "进攻：护球时用身体隔开球和防守人",
            "防守：降低重心，侧身站位，延缓进攻",
            "防守：耐心等待，看准时机再出脚",
            "'Dribbelen met een doel' - 有目的的盘带",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-004: 2v1进攻
    # ------------------------------------------------------------------------
    "T-004": DrillTemplate(
        id="T-004",
        name="2v1进攻配合",
        description="二过一进攻练习，培养人数优势下的决策能力",
        detail_description="""
        练习设置：
        - 场地：20x15米
        - 人数：2v1，排队轮换
        - 器材：2个小球门或端区
        
        练习流程：
        1. 两名进攻方对抗一名防守方
        2. 进攻方利用人数优势创造射门或越线机会
        3. 防守方抢到球则转换进攻
        4. 轮换防守人，保持高强度
        
        关键技术：
        - Wall Pass（墙式二过一）
        - Overlap（套边插上）
        - 吸引防守后转移
        """,
        field_type="4v4",
        category="tactical",
        age_group="U9-U11",
        duration=12,
        cones=[(20, 20), (20, 80), (80, 20), (80, 80)],
        mini_goals=[((90, 40), (90, 60))],
        end_zone=True,
        end_zone_rect=(85, 35, 10, 30),
        players=[
            Player(x=20, y=35, team="red", number=1, role="持球人"),
            Player(x=20, y=65, team="red", number=2, role="支援者"),
            Player(x=50, y=50, team="blue", number=3, role="防守人"),
        ],
        ball=Ball(x=20, y=35, possession="red-1"),
        routes=[
            Route(start=(20, 35), end=(40, 50), route_type="pass", label="直传"),
            Route(start=(40, 50), end=(60, 50), route_type="pass", label="二过一"),
            Route(start=(20, 35), end=(35, 50), route_type="run", label="前插"),
            Route(start=(20, 65), end=(40, 50), route_type="run", label="接应"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "2v1 - 利用人数优势"},
            {"type": "arrow", "x": 35, "y": 50, "angle": 0, "label": "Wall Pass"},
        ],
        coaching_points=[
            "持球人带球接近防守人，吸引防守",
            "支援者站在防守人视线盲区",
            "传球后立刻前插，保持移动",
            "支援者一脚出球，节奏要快",
            "'Twee tegen een' - 利用人数优势",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-005: 3v2抢球
    # ------------------------------------------------------------------------
    "T-005": DrillTemplate(
        id="T-005",
        name="3v2抢球",
        description="三对二攻防练习，培养快速决策和压迫防守",
        detail_description="""
        练习设置：
        - 场地：25x20米
        - 人数：3v2，可分多组轮换
        - 目标：进攻方完成5脚传球或射门得分
        
        练习流程：
        1. 三名进攻方在区域内控球
        2. 两名防守方积极抢球
        3. 防守方抢到球则转换角色
        4. 统计成功传球次数，设定目标
        
        变化：
        - 限制进攻方触球次数
        - 增加防守人数（3v3）
        - 设定目标区域必须完成传球
        """,
        field_type="4v4",
        category="tactical",
        age_group="U10-U12",
        duration=15,
        cones=[(15, 20), (15, 80), (85, 20), (85, 80), (50, 35), (50, 65)],
        mini_goals=[((90, 40), (90, 60)), ((10, 40), (10, 60))],
        end_zone=False,
        players=[
            Player(x=30, y=30, team="red", number=1, role="后卫"),
            Player(x=30, y=50, team="red", number=2, role="中场"),
            Player(x=30, y=70, team="red", number=3, role="前锋"),
            Player(x=60, y=40, team="blue", number=4, role="压迫者"),
            Player(x=60, y=60, team="blue", number=5, role="压迫者"),
        ],
        ball=Ball(x=30, y=50, possession="red-2"),
        routes=[
            Route(start=(30, 50), end=(50, 30), route_type="pass", label="转移"),
            Route(start=(30, 30), end=(55, 45), route_type="pass", label="穿透"),
            Route(start=(60, 40), end=(45, 50), route_type="run", label="压迫"),
            Route(start=(60, 60), end=(45, 50), route_type="run", label="压迫"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "3v2 - 人数优势下的进攻决策"},
            {"type": "area", "x": 45, "y": 35, "w": 20, "h": 30, "label": "防守压迫区"},
        ],
        coaching_points=[
            "保持三角站位，创造传球角度",
            "吸引防守后快速转移",
            "寻找防守空隙，直塞穿透",
            "防守方：延缓进攻，等待支援",
            "'Overtal spelen' - 人数优势下冷静处理",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-006: 4v4越线比赛
    # ------------------------------------------------------------------------
    "T-006": DrillTemplate(
        id="T-006",
        name="4v4越线比赛",
        description="带球过线得分的小场地比赛，培养纵向突破意识",
        detail_description="""
        练习设置：
        - 场地：30x20米
        - 人数：4v4
        - 得分方式：带球过对方端线
        
        练习流程：
        1. 正常4v4比赛，不设球门
        2. 带球过对方端线得1分
        3. 鼓励纵向突破和快速反击
        4. 轮换阵容，保持比赛强度
        
        教学重点：
        - 培养纵向进攻意识
        - 快速转换攻防
        - 利用空间创造突破机会
        """,
        field_type="4v4",
        category="game",
        age_group="U9-U12",
        duration=20,
        cones=[(10, 20), (10, 80), (90, 20), (90, 80)],
        mini_goals=[],
        end_zone=True,
        end_zone_rect=(85, 20, 10, 60),
        players=[
            Player(x=25, y=30, team="red", number=1, role="后卫"),
            Player(x=40, y=20, team="red", number=2, role="边锋"),
            Player(x=40, y=80, team="red", number=3, role="边锋"),
            Player(x=55, y=50, team="red", number=4, role="前锋"),
            Player(x=75, y=30, team="blue", number=5, role="后卫"),
            Player(x=60, y=20, team="blue", number=6, role="边锋"),
            Player(x=60, y=80, team="blue", number=7, role="边锋"),
            Player(x=45, y=50, team="blue", number=8, role="前锋"),
        ],
        ball=Ball(x=50, y=50, possession="red-4"),
        routes=[
            Route(start=(55, 50), end=(80, 50), route_type="dribble", label="突破得分"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "越线比赛 - 带球过端线得分"},
            {"type": "line", "x1": 90, "y1": 20, "x2": 90, "y2": 80, "label": "得分线"},
            {"type": "line", "x1": 10, "y1": 20, "x2": 10, "y2": 80, "label": "得分线"},
        ],
        coaching_points=[
            "鼓励纵向突破，敢于带球过人",
            "创造宽度，拉开防守空间",
            "快速转换，丢球后立即反抢",
            "利用人数优势，形成局部突破",
            "'Door de lijn' - 过线得分！",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-007: 城市游戏 (U6-U8)
    # ------------------------------------------------------------------------
    "T-007": DrillTemplate(
        id="T-007",
        name="城市游戏",
        description="趣味控球游戏，培养基础球感和空间意识（适合U6-U8初学者）",
        detail_description="""
        练习设置：
        - 场地：30x20米，分成3个街区
        - 人数：6-12人，每人一球
        - 器材：标志桶划分街区，不同颜色代表不同区域
        
        练习流程：
        1. 球员在各自街区带球游走
        2. 听教练口令：
           - "换街区"：带球进入其他街区
           - "红灯"：原地踩球
           - "撞车"：两人一组传球
        3. 市中心是安全区，可以休息
        
        变式：
        - 增加"警察抓小偷"元素
        - 街区之间设置检查站必须完成动作
        """,
        field_type="4v4",
        category="warmup",
        age_group="U6-U8",
        duration=15,
        cones=[(33, 10), (33, 90), (66, 10), (66, 90), (50, 35), (50, 65)],
        mini_goals=[],
        end_zone=False,
        players=[
            Player(x=25, y=30, team="red", number=1, role="居民"),
            Player(x=25, y=50, team="red", number=2, role="居民"),
            Player(x=25, y=70, team="red", number=3, role="居民"),
            Player(x=50, y=30, team="blue", number=4, role="居民"),
            Player(x=50, y=70, team="blue", number=5, role="居民"),
            Player(x=75, y=30, team="yellow", number=6, role="居民"),
            Player(x=75, y=50, team="yellow", number=7, role="居民"),
            Player(x=75, y=70, team="yellow", number=8, role="居民"),
        ],
        ball=Ball(x=50, y=50, possession=None),
        routes=[
            Route(start=(50, 30), end=(50, 70), route_type="run", label="穿过城市"),
            Route(start=(25, 50), end=(75, 50), route_type="run", label="穿过城市"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "城市游戏 - 带球穿越街区"},
            {"type": "rect", "x": 35, "y": 35, "w": 30, "h": 30, "label": "市中心"},
            {"type": "rect", "x": 10, "y": 35, "w": 20, "h": 30, "label": "街区A"},
            {"type": "rect", "x": 70, "y": 35, "w": 20, "h": 30, "label": "街区B"},
        ],
        coaching_points=[
            "带球时抬头观察，不要只看球",
            "在街区之间穿梭，控制好球",
            "市中心是安全区，可以休息",
            "听教练口令：红灯停、绿灯行",
            "'Stadsspel' - 像开车一样控球！",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-008: 红绿灯带球（热身）
    # ------------------------------------------------------------------------
    "T-008": DrillTemplate(
        id="T-008",
        name="红绿灯带球",
        description="听指令带球热身游戏，培养反应速度和控球基础",
        detail_description="""
        练习设置：
        - 场地：30x20米长方形区域
        - 人数：全员参与，每人一球
        - 起点和终点各一条线
        
        练习流程：
        1. 球员在起点线后准备
        2. 教练喊出指令：
           - 绿灯：带球前进（中速）
           - 红灯：立即停球（脚底拉球）
           - 黄灯：原地踩球/拉球
           - 紫灯：快速变向（180度转身）
        3. 最先过终点线者获胜
        
        变化：
        - 增加手势指令
        - 双人比赛增加竞争
        - 失误者回到起点
        """,
        field_type="4v4",
        category="warmup",
        age_group="U6-U10",
        duration=10,
        cones=[(10, 10), (10, 90), (90, 10), (90, 90)],
        mini_goals=[],
        end_zone=True,
        end_zone_rect=(85, 10, 10, 80),
        players=[
            Player(x=15, y=20, team="red", number=1, role="球员"),
            Player(x=15, y=40, team="blue", number=2, role="球员"),
            Player(x=15, y=60, team="red", number=3, role="球员"),
            Player(x=15, y=80, team="blue", number=4, role="球员"),
            Player(x=85, y=20, team="red", number=5, role="球员"),
            Player(x=85, y=40, team="blue", number=6, role="球员"),
            Player(x=85, y=60, team="red", number=7, role="球员"),
            Player(x=85, y=80, team="blue", number=8, role="球员"),
        ],
        ball=Ball(x=15, y=20, possession="red-1"),
        routes=[
            Route(start=(15, 20), end=(85, 20), route_type="dribble", label="前进"),
            Route(start=(15, 40), end=(85, 40), route_type="dribble", label="前进"),
            Route(start=(15, 60), end=(85, 60), route_type="dribble", label="前进"),
            Route(start=(15, 80), end=(85, 80), route_type="dribble", label="前进"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "红绿灯 - 听指令带球"},
            {"type": "rect", "x": 10, "y": 10, "w": 80, "h": 80, "label": "带球区域"},
        ],
        coaching_points=[
            "绿灯 = 带球前进（中速）",
            "红灯 = 立即停球（脚底拉球）",
            "黄灯 = 原地踩球/拉球",
            "紫灯 = 快速变向（180度转身）",
            "保持球在控制范围内，抬头看信号！",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-009: 5v2控球
    # ------------------------------------------------------------------------
    "T-009": DrillTemplate(
        id="T-009",
        name="5v2控球练习",
        description="五人控球两人抢，培养快速传接球和移动支援",
        detail_description="""
        练习设置：
        - 场地：圆形或方形区域 15x15米
        - 人数：5v2
        - 器材：标志桶划定边界
        
        练习流程：
        1. 5名进攻方在外围，2名防守方在中央
        2. 进攻方快速传球，防守方积极抢球
        3. 传球失误或抢断成功则轮换
        4. 统计连续传球次数，追求纪录
        
        变化：
        - 增加防守人数（5v3）
        - 限制触球次数
        - 加入小球门可射门得分
        """,
        field_type="7v7",
        category="technical",
        age_group="U11-U14",
        duration=15,
        cones=[(25, 25), (25, 75), (75, 25), (75, 75), (50, 15), (50, 85), (15, 50), (85, 50)],
        mini_goals=[],
        end_zone=False,
        players=[
            Player(x=30, y=25, team="red", number=1, role="角点"),
            Player(x=30, y=75, team="red", number=2, role="角点"),
            Player(x=70, y=25, team="red", number=3, role="角点"),
            Player(x=70, y=75, team="red", number=4, role="角点"),
            Player(x=50, y=50, team="red", number=5, role="中央"),
            Player(x=50, y=35, team="blue", number=6, role="抢球者"),
            Player(x=50, y=65, team="blue", number=7, role="抢球者"),
        ],
        ball=Ball(x=50, y=50, possession="red-5"),
        routes=[
            Route(start=(50, 50), end=(30, 25), route_type="pass", label="转移"),
            Route(start=(30, 25), end=(70, 75), route_type="pass", label="对角"),
            Route(start=(50, 35), end=(60, 50), route_type="run", label="压迫"),
            Route(start=(50, 65), end=(40, 50), route_type="run", label="压迫"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "5v2控球 - 快速传接"},
            {"type": "circle", "x": 50, "y": 50, "r": 25, "label": "控制区"},
        ],
        coaching_points=[
            "快速传球，最多两脚触球",
            "不断移动，创造传球角度",
            "抢球方丢球后立即换位到外围",
            "中央球员是枢纽，多跑位接应",
            "'Rondje spelen' - 耐心控球",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-010: 攻防转换
    # ------------------------------------------------------------------------
    "T-010": DrillTemplate(
        id="T-010",
        name="攻防转换",
        description="模拟快速攻防转换场景，培养反应速度和转换意识",
        detail_description="""
        练习设置：
        - 场地：半场或3/4场
        - 人数：5v2或6v3
        - 重点：丢球后的立即反应
        
        练习流程：
        1. 进攻方控球组织进攻
        2. 教练发出信号"转换"或随机丢球
        3. 原进攻方立即转为防守（反抢）
        4. 原防守方快速组织反击
        
        训练要点：
        - 丢球后3秒内必须压迫
        - 回防时延缓对方，等待队友
        - 抢到球后快速向前
        """,
        field_type="7v7",
        category="tactical",
        age_group="U12-U14",
        duration=18,
        cones=[(20, 20), (20, 80), (80, 20), (80, 80)],
        mini_goals=[((90, 40), (90, 60)), ((10, 40), (10, 60))],
        end_zone=False,
        players=[
            Player(x=25, y=30, team="red", number=1, role="后卫"),
            Player(x=25, y=50, team="red", number=2, role="后卫"),
            Player(x=25, y=70, team="red", number=3, role="后卫"),
            Player(x=50, y=40, team="red", number=4, role="中场"),
            Player(x=50, y=60, team="red", number=5, role="中场"),
            Player(x=75, y=40, team="blue", number=6, role="前锋"),
            Player(x=75, y=60, team="blue", number=7, role="前锋"),
        ],
        ball=Ball(x=50, y=50, possession="red-4"),
        routes=[
            Route(start=(50, 50), end=(80, 50), route_type="pass", label="失误/丢球"),
            Route(start=(75, 40), end=(55, 50), route_type="run", label="反抢"),
            Route(start=(25, 30), end=(35, 40), route_type="run", label="回防"),
            Route(start=(25, 50), end=(35, 50), route_type="run", label="回防"),
            Route(start=(25, 70), end=(35, 60), route_type="run", label="回防"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "攻防转换 - 快速反应"},
            {"type": "arrow", "x": 40, "y": 50, "angle": 180, "label": "快速回防"},
            {"type": "arrow", "x": 65, "y": 50, "angle": 0, "label": "快速反击"},
        ],
        coaching_points=[
            "丢球后立即压迫，延缓对方反击",
            "回防要快，阻断传球线路",
            "抢到球后快速向前，利用人数优势",
            "'Verdedigen, veroveren, aanvallen'",
            "沟通是关键：'Mijn bal!' 'Dekken!'",
        ],
    ),
    
    # ==================== 进阶模板 (T-011 ~ T-020) ====================
    
    # ------------------------------------------------------------------------
    # T-011: 头球训练 - 基础头球
    # ------------------------------------------------------------------------
    "T-011": DrillTemplate(
        id="T-011",
        name="基础头球练习",
        description="两人一组进行头球传接，培养头球基本技术",
        detail_description="""
        练习设置：
        - 场地：10x10米区域
        - 人数：两人一组
        - 器材：标志桶划定区域
        
        练习流程：
        1. 两人相距3-5米面对面站立
        2. 手抛球或轻踢球给同伴
        3. 用前额将球顶回
        4. 保持节奏，控制力度
        
        技术要点：
        - 眼睛看球
        - 颈部发力，不是用头顶
        - 身体后仰→前摆
        - 接触球时颈部固定
        """,
        field_type="4v4",
        category="heading",
        age_group="U10-U12",
        duration=12,
        cones=[(30, 30), (30, 70), (70, 30), (70, 70)],
        mini_goals=[],
        end_zone=False,
        players=[
            Player(x=35, y=50, team="red", number=1, role="头球手"),
            Player(x=65, y=50, team="blue", number=2, role="头球手"),
        ],
        ball=Ball(x=50, y=50, possession=None),
        routes=[
            Route(start=(35, 50), end=(65, 50), route_type="pass", label="头球传球"),
            Route(start=(65, 50), end=(35, 50), route_type="pass", label="头球传球"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "基础头球 - 前额触球"},
            {"type": "line", "x1": 50, "y1": 30, "x2": 50, "y2": 70, "label": "中线"},
        ],
        coaching_points=[
            "眼睛始终盯着球",
            "用前额（发际线处）触球",
            "颈部发力控制方向和力度",
            "身体协调，先仰后摆",
            "'Koppen met voorhoofd' - 用前额顶",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-012: 头球训练 - 头球射门
    # ------------------------------------------------------------------------
    "T-012": DrillTemplate(
        id="T-012",
        name="头球射门练习",
        description="传中后头球射门练习，培养头球进攻能力",
        detail_description="""
        练习设置：
        - 场地：禁区附近
        - 人数：3-4人一组
        - 角色：传中手、头球射手、防守人
        
        练习流程：
        1. 传中手从边路传中
        2. 射手跑动抢点头球射门
        3. 防守人干扰但不起跳
        4. 轮换角色
        
        变化：
        - 地面传中/高空传中
        - 前点/中点/后点
        - 增加防守压力
        """,
        field_type="7v7",
        category="heading",
        age_group="U11-U14",
        duration=15,
        cones=[(20, 30), (20, 70), (40, 30), (40, 70)],
        mini_goals=[((90, 40), (90, 60))],
        end_zone=False,
        players=[
            Player(x=20, y=20, team="red", number=1, role="传中手"),
            Player(x=50, y=50, team="red", number=2, role="射手"),
            Player(x=60, y=40, team="blue", number=3, role="防守人"),
            Player(x=60, y=60, team="blue", number=4, role="防守人"),
        ],
        ball=Ball(x=20, y=20, possession="red-1"),
        routes=[
            Route(start=(20, 20), end=(50, 50), route_type="pass", label="传中"),
            Route(start=(50, 50), end=(90, 50), route_type="pass", label="头球射门"),
            Route(start=(50, 80), end=(50, 50), route_type="run", label="抢点跑位"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "头球射门 - 抢点攻门"},
            {"type": "area", "x": 40, "y": 35, "w": 30, "h": 30, "label": "射门区域"},
        ],
        coaching_points=[
            "判断落点，提前移动",
            "起跳时机要恰当",
            "头球时眼睛看球",
            "方向：向地面顶或顶向远角",
            "'Doelgericht koppen' - 有目标的头球",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-013: 头球训练 - 头球解围
    # ------------------------------------------------------------------------
    "T-013": DrillTemplate(
        id="T-013",
        name="头球解围练习",
        description="防守头球解围练习，培养防守头球能力",
        detail_description="""
        练习设置：
        - 场地：禁区前区域
        - 人数：3v2或4v3
        - 重点：防守方将球顶出危险区
        
        练习流程：
        1. 进攻方传中或挑传禁区
        2. 防守方判断落点进行头球解围
        3. 解围目标：边线或底线外
        4. 进攻方可以尝试抢第二点
        
        教学重点：
        - 优先将球顶向边线
        - 不要向中路顶
        - 解围要远要狠
        """,
        field_type="7v7",
        category="heading",
        age_group="U12-U14",
        duration=12,
        cones=[(30, 20), (30, 80), (50, 20), (50, 80)],
        mini_goals=[],
        end_zone=False,
        players=[
            Player(x=20, y=30, team="red", number=1, role="传中手"),
            Player(x=20, y=70, team="red", number=2, role="传中手"),
            Player(x=45, y=40, team="blue", number=3, role="后卫"),
            Player(x=45, y=60, team="blue", number=4, role="后卫"),
            Player(x=40, y=50, team="blue", number=5, role="门将"),
        ],
        ball=Ball(x=20, y=30, possession="red-1"),
        routes=[
            Route(start=(20, 30), end=(45, 45), route_type="pass", label="传中"),
            Route(start=(45, 45), end=(10, 50), route_type="pass", label="头球解围"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "头球解围 - 安全第一"},
            {"type": "area", "x": 35, "y": 30, "w": 20, "h": 40, "label": "危险区"},
        ],
        coaching_points=[
            "优先顶向边线，不要向中路顶",
            "解围要远要狠，不要顶给对方",
            "判断落点，抢占位置",
            "起跳时卡位，用身体护住球",
            "'Wegkoppen naar de zijkant' - 向边路解围",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-014: 门将训练 - 接球扑救
    # ------------------------------------------------------------------------
    "T-014": DrillTemplate(
        id="T-014",
        name="门将接球扑救",
        description="门将基础接球和扑救练习",
        detail_description="""
        练习设置：
        - 场地：球门前区域
        - 人数：门将1人，辅助2-3人
        - 器材：多个球轮流射门
        
        练习流程：
        1. 教练或队友从不同角度射门
        2. 门将根据来球选择接球或扑救
        3. 低球：双手抱球
        4. 高球：单拳击出或双手托出
        5. 地滚球：倒地扑救
        
        要点：
        - 始终盯着球
        - 手型正确（W型或钻石型）
        - 倒地时身体舒展
        """,
        field_type="7v7",
        category="goalkeeper",
        age_group="U9-U14",
        duration=15,
        cones=[(70, 30), (70, 70), (90, 30), (90, 70)],
        mini_goals=[((95, 35), (95, 65))],
        end_zone=False,
        players=[
            Player(x=80, y=50, team="blue", number=1, role="门将"),
            Player(x=50, y=30, team="red", number=2, role="射手A"),
            Player(x=50, y=50, team="red", number=3, role="射手B"),
            Player(x=50, y=70, team="red", number=4, role="射手C"),
        ],
        ball=Ball(x=50, y=50, possession="red-3"),
        routes=[
            Route(start=(50, 30), end=(80, 50), route_type="pass", label="射门"),
            Route(start=(50, 50), end=(82, 50), route_type="pass", label="射门"),
            Route(start=(50, 70), end=(80, 50), route_type="pass", label="射门"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "门将扑救 - 基础技术"},
            {"type": "area", "x": 75, "y": 35, "w": 20, "h": 30, "label": "门将区"},
        ],
        coaching_points=[
            "始终保持准备姿势，重心在前",
            "眼睛盯着球，手型正确",
            "低球：W型手型抱球",
            "高球：判断落点，果断出击",
            "倒地时身体舒展，双手前伸",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-015: 门将训练 - 出击接球
    # ------------------------------------------------------------------------
    "T-015": DrillTemplate(
        id="T-015",
        name="门将出击接球",
        description="门将出击接传中或直塞球练习",
        detail_description="""
        练习设置：
        - 场地：禁区及禁区前
        - 人数：门将1人，传中手1人，前锋1人
        - 重点：判断时机，果断出击
        
        练习流程：
        1. 传中手传中或挑传禁区
        2. 前锋尝试抢点
        3. 门将判断落点，选择出击或留守
        4. 出击时用膝盖护球，双手抱紧
        
        要点：
        - 大喊"我的"让队友让开
        - 出击要果断，不要犹豫
        - 接到球后立即组织反击
        """,
        field_type="7v7",
        category="goalkeeper",
        age_group="U10-U14",
        duration=15,
        cones=[(50, 30), (50, 70), (80, 30), (80, 70)],
        mini_goals=[((95, 35), (95, 65))],
        end_zone=False,
        players=[
            Player(x=85, y=50, team="blue", number=1, role="门将"),
            Player(x=40, y=30, team="red", number=2, role="传中手"),
            Player(x=70, y=40, team="red", number=3, role="前锋"),
            Player(x=70, y=60, team="blue", number=4, role="后卫"),
        ],
        ball=Ball(x=40, y=30, possession="red-2"),
        routes=[
            Route(start=(40, 30), end=(70, 50), route_type="pass", label="传中"),
            Route(start=(85, 50), end=(65, 50), route_type="run", label="出击"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "门将出击 - 判断与果断"},
            {"type": "area", "x": 70, "y": 35, "w": 25, "h": 30, "label": "出击区域"},
        ],
        coaching_points=[
            "大喊'我的'或'Keeper'提醒队友",
            "出击要果断，犹豫就会失球",
            "双手抱球，膝盖护住",
            "落地时保护好球",
            "拿到球后立即找队友发动反击",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-016: 门将训练 - 脚下球处理
    # ------------------------------------------------------------------------
    "T-016": DrillTemplate(
        id="T-016",
        name="门将脚下球处理",
        description="门将接回传球和脚下球处理练习",
        detail_description="""
        练习设置：
        - 场地：禁区
        - 人数：门将1人，后卫2人，前锋1人施压
        - 重点：第一脚触球和传球
        
        练习流程：
        1. 后卫回传门将
        2. 门将停球调整
        3. 选择开大脚或传给空位队友
        4. 前锋施加压力
        
        技术要点：
        - 第一脚触球远离施压方向
        - 快速观察找空位
        - 果断出球，不拖延
        """,
        field_type="7v7",
        category="goalkeeper",
        age_group="U11-U14",
        duration=12,
        cones=[(70, 25), (70, 75), (90, 25), (90, 75)],
        mini_goals=[],
        end_zone=False,
        players=[
            Player(x=85, y=50, team="blue", number=1, role="门将"),
            Player(x=65, y=35, team="blue", number=2, role="后卫A"),
            Player(x=65, y=65, team="blue", number=3, role="后卫B"),
            Player(x=55, y=50, team="red", number=4, role="前锋"),
        ],
        ball=Ball(x=65, y=35, possession="blue-2"),
        routes=[
            Route(start=(65, 35), end=(85, 50), route_type="pass", label="回传"),
            Route(start=(85, 50), end=(65, 65), route_type="pass", label="转移"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "门将脚下球 - 现代门将必备"},
            {"type": "area", "x": 75, "y": 30, "w": 20, "h": 40, "label": "门将活动区"},
        ],
        coaching_points=[
            "第一脚触球远离逼抢方向",
            "抬头观察，快速决策",
            "不要拖延，果断出球",
            "大脚解围也是好选择",
            "现代门将要从后场组织进攻",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-017: 战术配合 - 套边插上
    # ------------------------------------------------------------------------
    "T-017": DrillTemplate(
        id="T-017",
        name="套边插上配合",
        description="边后卫套边插上配合练习",
        detail_description="""
        练习设置：
        - 场地：右侧边路区域
        - 人数：4v2或5v3
        - 重点：Overlap配合时机
        
        练习流程：
        1. 边锋持球向内切入
        2. 边后卫从身后快速套上
        3. 边锋分球给套边后卫
        4. 套边后卫下底传中
        
        变化：
        - 边锋可以选择自己射门
        - 套边后倒三角回传
        - 转移到另一侧
        """,
        field_type="7v7",
        category="tactical",
        age_group="U11-U14",
        duration=15,
        cones=[(30, 70), (50, 70), (70, 70), (30, 90), (50, 90), (70, 90)],
        mini_goals=[((90, 40), (90, 60))],
        end_zone=False,
        players=[
            Player(x=40, y=80, team="red", number=1, role="边锋"),
            Player(x=30, y=85, team="red", number=2, role="边后卫"),
            Player(x=50, y=75, team="red", number=3, role="中场"),
            Player(x=60, y=70, team="blue", number=4, role="防守人"),
            Player(x=70, y=75, team="blue", number=5, role="防守人"),
        ],
        ball=Ball(x=40, y=80, possession="red-1"),
        routes=[
            Route(start=(40, 80), end=(50, 75), route_type="pass", label="内切"),
            Route(start=(30, 85), end=(60, 80), route_type="run", label="套边插上"),
            Route(start=(50, 75), end=(60, 80), route_type="pass", label="分球"),
            Route(start=(60, 80), end=(85, 50), route_type="pass", label="传中"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "套边插上 - Overlap配合"},
            {"type": "arrow", "x": 45, "y": 82, "angle": 45, "label": "套上路线"},
        ],
        coaching_points=[
            "边锋内切吸引防守",
            "边后卫快速套上，时机很重要",
            "分球要到位，提前量恰当",
            "套边后可传中或回做",
            "'Overlappen' - 套边创造人数优势",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-018: 战术配合 - 撞墙二过一
    # ------------------------------------------------------------------------
    "T-018": DrillTemplate(
        id="T-018",
        name="撞墙二过一",
        description="经典的撞墙式二过一配合练习",
        detail_description="""
        练习设置：
        - 场地：20x15米区域
        - 人数：3v1或4v2
        - 重点：传球时机和跑位时机
        
        练习流程：
        1. 持球人带球接近防守人
        2. 将球传给墙（支援队友）
        3. 墙一脚回传
        4. 持球人绕过防守人接球
        
        变化：
        - 改变撞墙角度
        - 增加防守人数
        - 撞墙后直接射门
        """,
        field_type="4v4",
        category="tactical",
        age_group="U10-U14",
        duration=12,
        cones=[(20, 30), (20, 70), (80, 30), (80, 70)],
        mini_goals=[((90, 40), (90, 60))],
        end_zone=False,
        players=[
            Player(x=25, y=50, team="red", number=1, role="持球人"),
            Player(x=50, y=35, team="red", number=2, role="墙"),
            Player(x=50, y=65, team="red", number=3, role="支援"),
            Player(x=45, y=50, team="blue", number=4, role="防守人"),
        ],
        ball=Ball(x=25, y=50, possession="red-1"),
        routes=[
            Route(start=(25, 50), end=(50, 35), route_type="pass", label="给墙"),
            Route(start=(50, 35), end=(65, 50), route_type="pass", label="回传"),
            Route(start=(25, 50), end=(55, 50), route_type="run", label="前插"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "撞墙二过一 - Wall Pass"},
            {"type": "circle", "x": 50, "y": 35, "r": 5, "label": "墙"},
        ],
        coaching_points=[
            "持球人带球接近防守人，吸引防守",
            "墙要站在防守人盲区",
            "传球力度要适中，方便一脚回传",
            "墙传球后也要移动，准备接应",
            "'Een-tweetje' - 经典的撞墙配合",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-019: 战术配合 - 第三人跑位
    # ------------------------------------------------------------------------
    "T-019": DrillTemplate(
        id="T-019",
        name="第三人跑位",
        description="利用第三人跑位创造传球线路",
        detail_description="""
        练习设置：
        - 场地：半场
        - 人数：4v3或5v4
        - 重点：观察第三人跑位
        
        练习流程：
        1. 进攻方传递吸引防守
        2. 第三人隐蔽跑位
        3. 在适当时机直塞给第三人
        4. 第三人接球射门或传中
        
        关键：
        - 第三人跑位要隐蔽
        - 传球时机要精准
        - 需要良好的空间意识
        """,
        field_type="7v7",
        category="tactical",
        age_group="U12-U14",
        duration=15,
        cones=[(30, 30), (30, 70), (60, 30), (60, 70)],
        mini_goals=[((90, 40), (90, 60))],
        end_zone=False,
        players=[
            Player(x=30, y=50, team="red", number=1, role="组织者"),
            Player(x=45, y=35, team="red", number=2, role="牵制者"),
            Player(x=45, y=65, team="red", number=3, role="牵制者"),
            Player(x=70, y=50, team="red", number=4, role="第三人"),
            Player(x=55, y=50, team="blue", number=5, role="防守人"),
        ],
        ball=Ball(x=30, y=50, possession="red-1"),
        routes=[
            Route(start=(30, 50), end=(45, 35), route_type="pass", label="吸引"),
            Route(start=(45, 35), end=(70, 50), route_type="pass", label="直塞第三人"),
            Route(start=(60, 80), end=(70, 50), route_type="run", label="第三人跑位"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "第三人跑位 - Derde Man"},
            {"type": "arrow", "x": 60, "y": 65, "angle": -45, "label": "隐蔽跑位"},
        ],
        coaching_points=[
            "第三人跑位要隐蔽，不要暴露意图",
            "组织者要观察跑位时机",
            "直塞球要避开防守人",
            "跑位和传球时机要配合好",
            "'Derde man' - 经典的第三人跑位",
        ],
    ),
    
    # ------------------------------------------------------------------------
    # T-020: 综合战术 - 快速反击
    # ------------------------------------------------------------------------
    "T-020": DrillTemplate(
        id="T-020",
        name="快速反击战术",
        description="抢断后的快速反击整体配合",
        detail_description="""
        练习设置：
        - 场地：3/4场
        - 人数：4v4或5v5
        - 重点：快速向前，利用人数优势
        
        练习流程：
        1. 教练将球传给进攻方
        2. 防守方组织防守
        3. 防守方抢断后立即反击
        4. 3秒内必须向前传球
        
        原则：
        - 向前比安全更重要
        - 纵向快速传球
        - 分散跑位拉开空间
        - 抢点队员前插要果断
        """,
        field_type="7v7",
        category="tactical",
        age_group="U12-U14",
        duration=20,
        cones=[(20, 20), (20, 80), (50, 20), (50, 80), (80, 20), (80, 80)],
        mini_goals=[((90, 40), (90, 60)), ((10, 40), (10, 60))],
        end_zone=False,
        players=[
            Player(x=30, y=30, team="red", number=1, role="后卫"),
            Player(x=30, y=70, team="red", number=2, role="后卫"),
            Player(x=50, y=50, team="red", number=3, role="中场"),
            Player(x=70, y=40, team="red", number=4, role="前锋"),
            Player(x=40, y=50, team="blue", number=5, role="前锋"),
            Player(x=60, y=35, team="blue", number=6, role="中场"),
            Player(x=60, y=65, team="blue", number=7, role="中场"),
        ],
        ball=Ball(x=50, y=50, possession="red-3"),
        routes=[
            Route(start=(50, 50), end=(75, 40), route_type="pass", label="直塞"),
            Route(start=(75, 40), end=(90, 50), route_type="run", label="射门"),
            Route(start=(50, 50), end=(70, 70), route_type="pass", label="转移"),
        ],
        annotations=[
            {"type": "text", "x": 50, "y": 5, "text": "快速反击 - Counter Attack"},
            {"type": "arrow", "x": 60, "y": 50, "angle": 0, "label": "快速向前"},
        ],
        coaching_points=[
            "抢到球后3秒内必须向前传球",
            "纵向传球优先于横向安全球",
            "分散跑位拉开防守",
            "支援队员快速跟进",
            "'Snel omschakelen' - 快速转换是致命武器",
        ],
    ),
}


class TemplateManager:
    """模板管理器"""
    
    def __init__(self):
        self.templates = STANDARD_TEMPLATES.copy()
    
    def get_template(self, template_id: str) -> DrillTemplate:
        """获取模板"""
        if template_id not in self.templates:
            raise ValueError(f"未知模板: {template_id}")
        return self.templates[template_id]
    
    def list_templates(self, category: str = None, age_group: str = None) -> List[DrillTemplate]:
        """列出模板（支持筛选）"""
        templates = list(self.templates.values())
        if category:
            templates = [t for t in templates if t.category == category]
        if age_group:
            templates = [t for t in templates if t.age_group == age_group]
        return templates
    
    def add_template(self, template: DrillTemplate) -> None:
        """添加自定义模板"""
        self.templates[template.id] = template
    
    def save_template(self, template_id: str, filepath: str) -> None:
        """保存模板到YAML文件"""
        import yaml
        template = self.get_template(template_id)
        with open(filepath, "w", encoding="utf-8") as f:
            yaml.dump(template.to_dict(), f, allow_unicode=True)
    
    # ============ 新增便捷方法 ============
    
    def list_by_category(self, category: str) -> List[DrillTemplate]:
        """按分类列出模板
        
        Args:
            category: 分类名称 (warmup/technical/tactical/game/goalkeeper/heading)
            
        Returns:
            该分类下的所有模板列表
        """
        return [t for t in self.templates.values() if t.category == category]
    
    def list_by_age(self, age_group: str) -> List[DrillTemplate]:
        """按年龄段列出模板
        
        Args:
            age_group: 年龄段 (U6-U8/U9-U11/U12-U14)
            
        Returns:
            该年龄段的所有模板列表
        """
        return [t for t in self.templates.values() if t.age_group == age_group]
    
    def get_random_template(self, category: str = None, age_group: str = None) -> DrillTemplate:
        """获取随机模板
        
        Args:
            category: 可选，指定分类
            age_group: 可选，指定年龄段
            
        Returns:
            随机选择的模板
        """
        templates = list(self.templates.values())
        
        if category:
            templates = [t for t in templates if t.category == category]
        if age_group:
            templates = [t for t in templates if t.age_group == age_group]
            
        if not templates:
            raise ValueError("没有符合条件的模板")
            
        return random.choice(templates)
    
    def get_categories(self) -> List[str]:
        """获取所有可用分类"""
        return list(set(t.category for t in self.templates.values()))
    
    def get_age_groups(self) -> List[str]:
        """获取所有可用年龄段"""
        return list(set(t.age_group for t in self.templates.values()))
    
    def count(self) -> int:
        """获取模板总数"""
        return len(self.templates)


# ==================== 便捷函数 ====================

def get_template(template_id: str) -> Optional[DrillTemplate]:
    """获取指定模板"""
    return STANDARD_TEMPLATES.get(template_id)


def list_all_templates() -> List[DrillTemplate]:
    """列出所有标准模板"""
    return list(STANDARD_TEMPLATES.values())


def get_templates_by_category(category: str) -> List[DrillTemplate]:
    """按分类获取模板"""
    return [t for t in STANDARD_TEMPLATES.values() if t.category == category]


def get_templates_by_age(age_group: str) -> List[DrillTemplate]:
    """按年龄段获取模板"""
    return [t for t in STANDARD_TEMPLATES.values() if t.age_group == age_group]


def get_random_template(category: str = None, age_group: str = None) -> DrillTemplate:
    """获取随机模板"""
    templates = list(STANDARD_TEMPLATES.values())
    
    if category:
        templates = [t for t in templates if t.category == category]
    if age_group:
        templates = [t for t in templates if t.age_group == age_group]
        
    if not templates:
        raise ValueError("没有符合条件的模板")
        
    return random.choice(templates)


# 模板分类说明
TEMPLATE_CATEGORIES = {
    "warmup": "热身练习",
    "technical": "技术练习", 
    "tactical": "战术练习",
    "game": "比赛形式",
    "goalkeeper": "门将专项",
    "heading": "头球专项",
}

# 年龄段说明
AGE_GROUPS = {
    "U6-U8": "6-8岁初学者",
    "U9-U11": "9-11岁进阶",
    "U12-U14": "12-14岁高阶",
}
