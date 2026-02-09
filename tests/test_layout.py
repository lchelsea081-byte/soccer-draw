"""
布局引擎模块测试

测试球员位置、阵型计算、碰撞检测等功能
"""

import pytest
from src.core.field import Field
from src.core.layout import LayoutEngine, Player, Ball, Route


class TestLayoutEngineInit:
    """测试布局引擎初始化"""
    
    def test_init_with_field(self):
        """使用场地对象初始化"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        assert layout.field == field
        assert layout.players == []
        assert layout.ball is None
        assert layout.routes == []


class TestAddPlayer:
    """测试添加球员"""
    
    def test_add_single_player(self):
        """添加单个球员"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_player(50, 50, "red", 1)
        
        assert len(layout.players) == 1
        player = layout.players[0]
        assert player.x == 50
        assert player.y == 50
        assert player.team == "red"
        assert player.number == 1
    
    def test_add_multiple_players(self):
        """添加多个球员"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_player(25, 25, "red", 1)
        layout.add_player(75, 75, "blue", 2)
        layout.add_player(50, 50, "yellow", 3)
        
        assert len(layout.players) == 3
        assert layout.players[0].team == "red"
        assert layout.players[1].team == "blue"
        assert layout.players[2].team == "yellow"
    
    def test_add_player_with_role(self):
        """添加带角色的球员"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_player(50, 50, "red", 10, role="forward")
        
        assert layout.players[0].role == "forward"


class TestSetBall:
    """测试设置球位置"""
    
    def test_set_ball_position(self):
        """设置球位置"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.set_ball(50, 50)
        
        assert layout.ball is not None
        assert layout.ball.x == 50
        assert layout.ball.y == 50
        assert layout.ball.possession is None
    
    def test_set_ball_with_possession(self):
        """设置带球球员"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.set_ball(50, 50, "red-10")
        
        assert layout.ball.possession == "red-10"
    
    def test_update_ball_position(self):
        """更新球位置会覆盖之前的"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.set_ball(30, 30)
        layout.set_ball(70, 70)
        
        assert layout.ball.x == 70
        assert layout.ball.y == 70


class TestAddRoute:
    """测试添加路线"""
    
    def test_add_pass_route(self):
        """添加传球路线"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_route((30, 30), (70, 70), "pass")
        
        assert len(layout.routes) == 1
        route = layout.routes[0]
        assert route.start == (30, 30)
        assert route.end == (70, 70)
        assert route.route_type == "pass"
    
    def test_add_run_route(self):
        """添加跑动路线"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_route((50, 50), (80, 80), "run", label="冲刺")
        
        route = layout.routes[0]
        assert route.route_type == "run"
        assert route.label == "冲刺"
    
    def test_add_dribble_route(self):
        """添加带球路线"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_route((40, 50), (60, 50), "dribble")
        
        assert layout.routes[0].route_type == "dribble"
    
    def test_add_multiple_routes(self):
        """添加多条路线"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_route((0, 0), (50, 50), "pass")
        layout.add_route((50, 50), (100, 100), "run")
        
        assert len(layout.routes) == 2


class TestCollisionDetection:
    """测试碰撞检测"""
    
    def test_no_collision_far_apart(self):
        """相距较远的球员不碰撞"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_player(20, 20, "red", 1)
        layout.add_player(80, 80, "red", 2)
        
        collisions = layout.check_collisions(min_distance=10)
        assert len(collisions) == 0
    
    def test_collision_close_players(self):
        """距离太近的球员检测到碰撞"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_player(50, 50, "red", 1)
        layout.add_player(52, 52, "red", 2)  # 距离约2.8%
        
        collisions = layout.check_collisions(min_distance=5)
        assert len(collisions) == 1
        assert collisions[0][0].number == 1
        assert collisions[0][1].number == 2
    
    def test_collision_boundary_case(self):
        """边界距离检测"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        # 正好在边界上（距离=5）
        layout.add_player(50, 50, "red", 1)
        layout.add_player(55, 50, "red", 2)  # 距离=5
        
        collisions = layout.check_collisions(min_distance=5)
        # 边界情况：如果距离等于min_distance，不应算碰撞
        assert len(collisions) == 0
    
    def test_collision_multiple_pairs(self):
        """多对碰撞检测"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_player(50, 50, "red", 1)
        layout.add_player(51, 51, "red", 2)  # 与1碰撞
        layout.add_player(52, 52, "red", 3)  # 与2碰撞
        
        collisions = layout.check_collisions(min_distance=5)
        # (1,2) 和 (2,3) 碰撞，距离都小于5
        assert len(collisions) >= 2


class TestFormations:
    """测试阵型计算"""
    
    def test_diamond_formation(self):
        """测试菱形阵型"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        players = layout.calculate_formations("diamond", "red")
        
        assert len(players) == 4
        assert players[0].x == 25 and players[0].y == 50  # 后卫
        assert players[1].x == 50 and players[1].y == 25  # 左前卫
        assert players[2].x == 50 and players[2].y == 75  # 右前卫
        assert players[3].x == 75 and players[3].y == 50  # 前锋
        
        # 检查所有球员团队一致
        for p in players:
            assert p.team == "red"
    
    def test_line_formation(self):
        """测试直线阵型"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        players = layout.calculate_formations("line", "blue")
        
        assert len(players) == 4
        # 纵向排成一条线
        assert all(p.x == 50 for p in players)
        assert players[0].y == 20
        assert players[1].y == 40
        assert players[2].y == 60
        assert players[3].y == 80
    
    def test_triangle_formation(self):
        """测试三角阵型"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        players = layout.calculate_formations("triangle", "yellow")
        
        assert len(players) == 3
        assert players[0].x == 30 and players[0].y == 50  # 顶点
        assert players[1].x == 60 and players[1].y == 30  # 左底
        assert players[2].x == 60 and players[2].y == 70  # 右底
    
    def test_unknown_formation_raises(self):
        """未知阵型应抛出异常"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        with pytest.raises(ValueError) as exc_info:
            layout.calculate_formations("unknown", "red")
        assert "unknown" in str(exc_info.value)


class TestFormationIntegration:
    """测试阵型与布局集成"""
    
    def test_apply_diamond_to_layout(self):
        """将菱形阵型应用到布局"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        # 计算阵型
        formation_players = layout.calculate_formations("diamond", "red")
        
        # 添加到布局
        for p in formation_players:
            layout.add_player(p.x, p.y, p.team, p.number)
        
        # 验证布局中有4个球员
        assert len(layout.players) == 4
        
        # 验证无碰撞
        collisions = layout.check_collisions(min_distance=10)
        assert len(collisions) == 0
    
    def test_mixed_teams_formation(self):
        """混合两队阵型"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        # 红队菱形
        red_players = layout.calculate_formations("diamond", "red")
        for p in red_players:
            layout.add_player(p.x, p.y, p.team, p.number)
        
        # 蓝队线型（位置偏移）
        blue_offsets = [(x + 10, y) for x, y in [(50, 20), (50, 40), (50, 60)]]
        for i, (x, y) in enumerate(blue_offsets, 1):
            layout.add_player(x, y, "blue", i)
        
        assert len(layout.players) == 7


class TestCoordinateValidation:
    """测试坐标有效性"""
    
    def test_player_coordinates_out_of_bounds(self):
        """球员坐标可以超出100%（用于部分显示的场景）"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        # 允许超界坐标
        layout.add_player(120, 150, "red", 1)
        
        assert layout.players[0].x == 120
        assert layout.players[0].y == 150
    
    def test_negative_coordinates(self):
        """允许负坐标（用于部分显示）"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_player(-10, -20, "red", 1)
        
        assert layout.players[0].x == -10
        assert layout.players[0].y == -20


class TestRouteTypes:
    """测试路线类型"""
    
    @pytest.mark.parametrize("route_type", ["pass", "run", "dribble"])
    def test_valid_route_types(self, route_type):
        """测试有效路线类型"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_route((0, 0), (50, 50), route_type)
        
        assert layout.routes[0].route_type == route_type
    
    def test_custom_route_type(self):
        """支持自定义路线类型"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_route((0, 0), (50, 50), "custom_type")
        
        assert layout.routes[0].route_type == "custom_type"
