"""
场地绘制模块测试

测试场地尺寸计算、坐标转换等功能
"""

import pytest
from src.core.field import Field, FieldDimensions, STANDARD_FIELDS


class TestFieldDimensions:
    """测试场地尺寸数据类"""
    
    def test_basic_dimensions(self):
        """测试基本尺寸属性"""
        dim = FieldDimensions(width=20, length=30, goal_width=3)
        assert dim.width == 20
        assert dim.length == 30
        assert dim.goal_width == 3
        assert dim.goal_depth == 2.0  # 默认值
    
    def test_aspect_ratio(self):
        """测试宽高比计算"""
        dim = FieldDimensions(width=20, length=30, goal_width=3)
        assert dim.aspect_ratio == 1.5  # 30/20
        
        dim_square = FieldDimensions(width=50, length=50, goal_width=5)
        assert dim_square.aspect_ratio == 1.0


class TestStandardFields:
    """测试标准场地定义"""
    
    def test_standard_fields_exist(self):
        """测试标准场地类型存在"""
        required_types = ["4v4", "7v7", "11v11", "half"]
        for field_type in required_types:
            assert field_type in STANDARD_FIELDS
    
    def test_4v4_dimensions(self):
        """测试4v4场地尺寸"""
        field_4v4 = STANDARD_FIELDS["4v4"]
        assert field_4v4.width == 20
        assert field_4v4.length == 30
        assert field_4v4.goal_width == 3
    
    def test_7v7_dimensions(self):
        """测试7v7场地尺寸"""
        field_7v7 = STANDARD_FIELDS["7v7"]
        assert field_7v7.width == 40
        assert field_7v7.length == 60
        assert field_7v7.goal_width == 5
    
    def test_11v11_dimensions(self):
        """测试11v11全场尺寸（FIFA标准）"""
        field_11v11 = STANDARD_FIELDS["11v11"]
        assert field_11v11.width == 68
        assert field_11v11.length == 105
        assert field_11v11.goal_width == 7.32  # FIFA标准球门宽度
    
    def test_half_field_dimensions(self):
        """测试半场尺寸"""
        field_half = STANDARD_FIELDS["half"]
        assert field_half.width == 68
        assert field_half.length == 52.5  # 105/2


class TestFieldInit:
    """测试Field类初始化"""
    
    def test_init_with_standard_type(self):
        """使用标准类型初始化"""
        field = Field("4v4")
        assert field.field_type == "4v4"
        assert field.dimensions == STANDARD_FIELDS["4v4"]
        assert field.pixels_per_meter == 20  # 默认值
    
    def test_init_with_custom_dimensions(self):
        """使用自定义尺寸初始化"""
        custom_dim = FieldDimensions(width=25, length=35, goal_width=4)
        field = Field(dimensions=custom_dim)
        assert field.dimensions == custom_dim
        assert field.field_type is None
    
    def test_init_with_unknown_type_raises(self):
        """使用未知类型应抛出异常"""
        with pytest.raises(ValueError) as exc_info:
            Field("unknown_type")
        assert "unknown_type" in str(exc_info.value)


class TestFieldScale:
    """测试比例设置"""
    
    def test_set_scale_4v4(self):
        """测试4v4场地比例设置"""
        field = Field("4v4")  # 宽度20米
        field.set_scale(800)
        assert field.pixels_per_meter == 40.0  # 800/20
    
    def test_set_scale_11v11(self):
        """测试11v11场地比例设置"""
        field = Field("11v11")  # 宽度68米
        field.set_scale(1360)
        assert field.pixels_per_meter == 20.0  # 1360/68
    
    def test_to_pixels_conversion(self):
        """测试米到像素转换"""
        field = Field("4v4")
        field.set_scale(800)  # 40px/m
        
        assert field.to_pixels(10) == 400  # 10 * 40
        assert field.to_pixels(5.5) == 220  # 5.5 * 40 = 220


class TestFieldCoordinates:
    """测试场地坐标计算"""
    
    def test_get_field_coords_center(self):
        """测试中心点坐标"""
        field = Field("4v4")
        field.set_scale(800)  # 20m宽30m长 -> 800x1200px
        
        x, y = field.get_field_coords(50, 50)
        assert x == 400  # 800 * 0.5
        assert y == 600  # 1200 * 0.5
    
    def test_get_field_corners(self):
        """测试四个角落坐标"""
        field = Field("4v4")
        field.set_scale(800)
        
        # 左上角
        x, y = field.get_field_coords(0, 0)
        assert x == 0
        assert y == 0
        
        # 右上角
        x, y = field.get_field_coords(100, 0)
        assert x == 800
        assert y == 0
        
        # 左下角
        x, y = field.get_field_coords(0, 100)
        assert x == 0
        assert y == 1200  # 30m * 40px/m
        
        # 右下角
        x, y = field.get_field_coords(100, 100)
        assert x == 800
        assert y == 1200
    
    def test_get_field_coords_uneven_percentages(self):
        """测试非均匀百分比坐标"""
        field = Field("4v4")
        field.set_scale(800)
        
        x, y = field.get_field_coords(25, 75)
        assert x == 200  # 800 * 0.25
        assert y == 900  # 1200 * 0.75


class TestFieldAccuracy:
    """测试场地绘制准确性 - FIFA标准符合性测试"""
    
    def test_11v11_aspect_ratio_accuracy(self):
        """测试11v11场地宽高比符合FIFA标准
        
        FIFA标准：长度105m ±5m，宽度68m
        标准比例：105/68 ≈ 1.544
        """
        field = Field("11v11")
        expected_ratio = 105 / 68
        assert abs(field.dimensions.aspect_ratio - expected_ratio) < 0.01
    
    def test_goal_width_proportion(self):
        """测试球门宽度与场地宽度比例"""
        # 11v11: 7.32m / 68m ≈ 10.76%
        field_11v11 = Field("11v11")
        goal_ratio = field_11v11.dimensions.goal_width / field_11v11.dimensions.width
        assert 0.10 < goal_ratio < 0.12
        
        # 7v7: 5m / 40m = 12.5%
        field_7v7 = Field("7v7")
        goal_ratio_7v7 = field_7v7.dimensions.goal_width / field_7v7.dimensions.width
        assert 0.12 < goal_ratio_7v7 < 0.13


class TestFieldTypeConsistency:
    """测试不同场地类型的一致性"""
    
    @pytest.mark.parametrize("field_type", ["4v4", "7v7", "11v11", "half"])
    def test_all_field_types_positive_dimensions(self, field_type):
        """所有场地类型应有正尺寸"""
        field = Field(field_type)
        assert field.dimensions.width > 0
        assert field.dimensions.length > 0
        assert field.dimensions.goal_width > 0
    
    @pytest.mark.parametrize("field_type", ["4v4", "7v7", "11v11"])
    def test_field_length_greater_than_width(self, field_type):
        """所有标准场地长度应大于宽度"""
        field = Field(field_type)
        assert field.dimensions.length > field.dimensions.width
