# basic_data/models/material/__init__.py
from .category import MaterialCategory
from .material import Material
from .inventory import MaterialInventory

# 暴露到包级别，方便外部导入
__all__ = ["MaterialCategory", "Material", "MaterialInventory"]