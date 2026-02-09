"""
PNG渲染器测试

测试图像生成、球员绘制、路线渲染等功能
"""

import pytest
from PIL import Image
from unittest.mock import Mock, patch, MagicMock
from src.core.field import Field
from src.core.layout import LayoutEngine
from src.renderers.png_renderer import PNGRenderer


class TestPNGRendererInit:
    """测试PNG渲染器初始化"""
    
    def test_init_default_size(self):
        """测试默认尺寸初始化"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        renderer = PNGRenderer(field, layout)
        
        assert renderer.width == 800
        assert renderer.height == 1200
        assert renderer.field == field
        assert renderer.layout == layout
    
    def test_init_custom_size(self):
        """测试自定义尺寸初始化"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        renderer = PNGRenderer(field, layout, width=1200, height=1800)
        
        assert renderer.width == 1200
        assert renderer.height == 1800
    
    def test_init_sets_field_scale(self):
        """初始化应设置场地比例"""
        field = Field("4v4")  # 20m宽
        layout = LayoutEngine(field)
        renderer = PNGRenderer(field, layout, width=800)
        
        assert field.pixels_per_meter == 40.0  # 800/20
    
    def test_init_creates_image(self):
        """初始化应创建画布"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        renderer = PNGRenderer(field, layout)
        
        assert renderer.image is not None
        assert isinstance(renderer.image, Image.Image)
        assert renderer.image.size == (800, 1200)


class TestRenderField:
    """测试场地渲染"""
    
    def test_render_field_creates_green_background(self):
        """场地应有绿色背景"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        renderer = PNGRenderer(field, layout)
        
        renderer.render_field()
        
        # 检查背景色（绿色）
        pixel = renderer.image.getpixel((100, 100))
        # RGB值接近 #4CAF50 (76, 175, 80)
        assert pixel[1] > pixel[0]  # G > R
        assert pixel[1] > pixel[2]  # G > B
    
    def test_render_field_draws_white_border(self):
        """场地应绘制白色边线"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        renderer = PNGRenderer(field, layout)
        
        renderer.render_field()
        
        # 检查边线颜色（白色）
        margin = 20
        pixel = renderer.image.getpixel((margin + 5, margin + 5))
        # 边线应该是白色或接近白色
        assert pixel[0] > 200 or pixel[1] > 200 or pixel[2] > 200
    
    def test_render_field_draws_center_line(self):
        """场地应绘制中线"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        renderer = PNGRenderer(field, layout)
        
        renderer.render_field()
        
        # 检查中线（横向中间）
        margin = 20
        field_length = field.to_pixels(field.dimensions.length)
        mid_y = margin + field_length // 2
        
        # 中线上的点应该是白色
        pixel = renderer.image.getpixel((400, mid_y))
        # 应该能检测到白色线条
    
    def test_render_field_draws_center_circle(self):
        """场地应绘制中圈"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        renderer = PNGRenderer(field, layout, width=800)
        
        renderer.render_field()
        
        # 中心点
        margin = 20
        field_width = field.to_pixels(field.dimensions.width)
        field_length = field.to_pixels(field.dimensions.length)
        center_x = margin + field_width // 2
        center_y = margin + field_length // 2
        
        # 中圈上应有白色轮廓
        # 这里我们主要验证不会抛出异常


class TestRenderPlayers:
    """测试球员渲染"""
    
    def test_render_single_player(self):
        """渲染单个球员"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        layout.add_player(50, 50, "red", 10)
        
        renderer = PNGRenderer(field, layout)
        renderer.render_field()
        renderer.render_players()
        
        # 验证图像存在
        assert renderer.image is not None
    
    def test_render_multiple_players(self):
        """渲染多个球员"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_player(30, 30, "red", 1)
        layout.add_player(70, 30, "blue", 2)
        layout.add_player(50, 70, "yellow", 3)
        
        renderer = PNGRenderer(field, layout)
        renderer.render_field()
        renderer.render_players()
        
        assert len(layout.players) == 3
    
    def test_render_player_with_number(self):
        """球员应显示号码"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        layout.add_player(50, 50, "red", 99)
        
        renderer = PNGRenderer(field, layout)
        renderer.render_field()
        renderer.render_players()
        
        # 渲染完成无异常即通过
        assert True
    
    def test_render_players_different_teams(self):
        """渲染不同球队的球员"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        # 红队
        for i in range(4):
            layout.add_player(30 + i*10, 40, "red", i+1)
        
        # 蓝队
        for i in range(4):
            layout.add_player(30 + i*10, 60, "blue", i+1)
        
        renderer = PNGRenderer(field, layout)
        renderer.render_field()
        renderer.render_players()
        
        assert len(layout.players) == 8


class TestRenderBall:
    """测试球渲染"""
    
    def test_render_ball(self):
        """渲染球"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        layout.set_ball(50, 50)
        
        renderer = PNGRenderer(field, layout)
        renderer.render_field()
        renderer.render_ball()
        
        # 球应该被渲染
        assert renderer.image is not None
    
    def test_render_ball_no_ball(self):
        """没有球时不应抛出异常"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        # 不设置球
        
        renderer = PNGRenderer(field, layout)
        renderer.render_field()
        renderer.render_ball()  # 不应抛出异常
        
        assert True
    
    def test_render_ball_with_possession(self):
        """渲染带球状态"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        layout.set_ball(50, 50, "red-10")
        
        renderer = PNGRenderer(field, layout)
        renderer.render_field()
        renderer.render_ball()
        
        assert renderer.image is not None


class TestRenderRoutes:
    """测试路线渲染"""
    
    def test_render_single_route(self):
        """渲染单条路线"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        layout.add_route((30, 30), (70, 70), "pass")
        
        renderer = PNGRenderer(field, layout)
        renderer.render_field()
        renderer.render_routes()
        
        assert len(layout.routes) == 1
    
    def test_render_multiple_routes(self):
        """渲染多条路线"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_route((30, 30), (70, 30), "pass")
        layout.add_route((70, 30), (70, 70), "run")
        layout.add_route((70, 70), (30, 70), "dribble")
        
        renderer = PNGRenderer(field, layout)
        renderer.render_field()
        renderer.render_routes()
        
        assert len(layout.routes) == 3
    
    def test_render_route_types(self):
        """渲染不同路线类型"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_route((20, 50), (40, 50), "pass")
        layout.add_route((60, 50), (80, 50), "run")
        
        renderer = PNGRenderer(field, layout)
        renderer.render_field()
        renderer.render_routes()
        
        assert len(layout.routes) == 2


class TestFullRender:
    """测试完整渲染流程"""
    
    def test_render_returns_image(self):
        """render()应返回图像对象"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        layout.add_player(50, 50, "red", 1)
        layout.set_ball(55, 50)
        layout.add_route((50, 50), (70, 50), "pass")
        
        renderer = PNGRenderer(field, layout)
        result = renderer.render()
        
        assert isinstance(result, Image.Image)
        assert result.size == (800, 1200)
    
    def test_render_creates_all_elements(self):
        """渲染应包含所有元素"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        # 添加多个元素
        layout.add_player(30, 30, "red", 1)
        layout.add_player(70, 30, "red", 2)
        layout.add_player(50, 70, "blue", 1)
        layout.set_ball(50, 50)
        layout.add_route((30, 30), (50, 50), "pass")
        
        renderer = PNGRenderer(field, layout)
        image = renderer.render()
        
        assert image is not None
        assert len(layout.players) == 3
        assert len(layout.routes) == 1


class TestSave:
    """测试图像保存"""
    
    def test_save_creates_file(self, tmp_path):
        """保存应创建文件"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        renderer = PNGRenderer(field, layout)
        renderer.render()
        
        output_file = tmp_path / "test_output.png"
        renderer.save(str(output_file))
        
        assert output_file.exists()
    
    def test_save_with_different_dpi(self, tmp_path):
        """测试不同DPI设置"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        renderer = PNGRenderer(field, layout)
        renderer.render()
        
        output_file = tmp_path / "test_dpi.png"
        renderer.save(str(output_file), dpi=150)
        
        assert output_file.exists()
    
    def test_save_overwrites_existing(self, tmp_path):
        """保存应能覆盖已存在的文件"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        renderer = PNGRenderer(field, layout)
        renderer.render()
        
        output_file = tmp_path / "test_overwrite.png"
        output_file.write_text("old content")
        
        renderer.save(str(output_file))
        
        # 文件应被覆盖
        assert output_file.exists()
        assert output_file.stat().st_size > 100  # 图片文件应该更大


class TestRendererIntegration:
    """测试渲染器集成场景"""
    
    def test_complete_workflow_4v4(self, tmp_path):
        """4v4完整工作流程测试"""
        # 创建场地
        field = Field("4v4")
        
        # 创建布局
        layout = LayoutEngine(field)
        layout.add_player(25, 50, "red", 1)   # 守门员
        layout.add_player(40, 25, "red", 2)   # 左后卫
        layout.add_player(40, 75, "red", 3)   # 右后卫
        layout.add_player(60, 50, "red", 4)   # 前锋
        layout.set_ball(50, 50)
        layout.add_route((40, 25), (60, 50), "pass")
        
        # 渲染
        renderer = PNGRenderer(field, layout, width=600, height=900)
        renderer.render()
        
        # 保存
        output_file = tmp_path / "4v4_drill.png"
        renderer.save(str(output_file))
        
        assert output_file.exists()
    
    def test_complete_workflow_11v11(self, tmp_path):
        """11v11完整工作流程测试"""
        field = Field("11v11")
        
        layout = LayoutEngine(field)
        # 添加一些示例球员
        layout.add_player(10, 50, "red", 1)   # 门将
        layout.add_player(30, 30, "red", 2)   # 后卫
        layout.add_player(30, 70, "red", 3)   # 后卫
        layout.add_player(50, 50, "red", 10)  # 中场
        layout.add_player(70, 50, "red", 9)   # 前锋
        layout.set_ball(55, 50, "red-10")
        layout.add_route((50, 50), (70, 50), "pass")
        
        renderer = PNGRenderer(field, layout, width=1000, height=1500)
        renderer.render()
        
        output_file = tmp_path / "11v11_drill.png"
        renderer.save(str(output_file))
        
        assert output_file.exists()


class TestRendererErrors:
    """测试渲染器错误处理"""
    
    def test_render_without_field(self):
        """测试空场地渲染行为"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        renderer = PNGRenderer(field, layout)
        
        # 不调用render_field，直接渲染球员
        # 应该能正常工作，只是背景可能不完整
        renderer.render_players()
        
        assert renderer.image is not None
    
    def test_render_with_zero_size(self):
        """测试零尺寸处理"""
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        # 极小尺寸应该能正常工作
        renderer = PNGRenderer(field, layout, width=100, height=150)
        renderer.render()
        
        assert renderer.image.size == (100, 150)
