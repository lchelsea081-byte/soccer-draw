"""
Soccer Draw - 足球训练示意图生成工具

核心模块入口
"""

__version__ = "1.0.0"
__author__ = "小K"

from .core.field import Field
from .core.layout import LayoutEngine
from .core.symbols import SymbolStyle, SymbolType, SymbolLibrary, get_symbol_style
from .renderers.png_renderer import PNGRenderer

__all__ = [
    "Field",
    "LayoutEngine", 
    "SymbolStyle",
    "SymbolType",
    "get_symbol_style",
    "PNGRenderer",
]
