"""
命令行入口

Usage:
    python -m src.main --template T-001 --output drill.png
    python -m src.main --config config.yaml --output drill.png
"""

import argparse
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.field import Field
from src.core.layout import LayoutEngine
from src.core.symbols import SymbolLibrary
from src.templates.standard import TemplateManager
from src.renderers.png_renderer import PNGRenderer


def main():
    parser = argparse.ArgumentParser(description="足球训练示意图生成工具")
    parser.add_argument("--template", "-t", help="模板ID")
    parser.add_argument("--config", "-c", help="配置文件路径")
    parser.add_argument("--output", "-o", default="output.png", help="输出文件路径")
    parser.add_argument("--width", "-w", type=int, default=800, help="图片宽度")
    parser.add_argument("--height", type=int, default=1200, help="图片高度")
    parser.add_argument("--dpi", type=int, default=300, help="输出DPI")
    
    args = parser.parse_args()
    
    # 创建输出目录
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    if args.template:
        # 使用模板
        template_mgr = TemplateManager()
        template = template_mgr.get_template(args.template)
        
        # 创建场地
        field = Field(template.field_type)
        
        # 创建布局
        layout = LayoutEngine(field)
        for player in template.players:
            layout.add_player(player.x, player.y, player.team, 
                            player.number, player.role)
        if template.ball:
            layout.set_ball(template.ball.x, template.ball.y, 
                          template.ball.possession)
        for route in template.routes:
            layout.add_route(route.start, route.end, route.route_type, route.label)
        
        print(f"使用模板: {template.name}")
        print(f"场地类型: {template.field_type}")
        print(f"球员数量: {len(template.players)}")
        
    elif args.config:
        # TODO: 从YAML配置加载
        print("配置文件功能待实现")
        return
    else:
        # 默认：4v4标准站位
        field = Field("4v4")
        layout = LayoutEngine(field)
        
        # 添加示例球员
        layout.add_player(25, 50, "red", 1)
        layout.add_player(40, 25, "red", 2)
        layout.add_player(40, 75, "red", 3)
        layout.add_player(60, 50, "red", 4)
        layout.set_ball(50, 50, "red-1")
    
    # 渲染
    print(f"渲染中... ({args.width}x{args.height})")
    renderer = PNGRenderer(field, layout, args.width, args.height)
    renderer.render()
    renderer.save(args.output, args.dpi)
    
    print(f"✅ 已生成: {args.output}")


if __name__ == "__main__":
    main()
