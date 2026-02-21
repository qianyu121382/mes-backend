# models/__init__.py
# 仅导入Django模型类，无需处理枚举类
from .base_models import SoftDeleteModel
from .equipment import Equipment
from .material.unit import MaterialUnit
from .others import Supplier, Warehouse
from .material.category import MaterialCategory
from .material.material import Material
from .process import Process
from .process_route import ProcessRoute, ProcessRouteItem
from .product import Product

# 规范写法的__all__也仅包含模型类
__all__ = [
    # 基础模型
    'SoftDeleteModel',
    # 设备模型
    'Equipment',
    # 其他业务模型
    'Supplier',
    'Warehouse',
    'MaterialCategory',
    'Material',
    'MaterialUnit',
    'Process',
    'Product',
    'ProcessRoute',
    'ProcessRouteItem',
]


