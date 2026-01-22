# basic_data/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter

# 导入所有需要注册的视图集
from basic_data.views.equipment_views import EquipmentViewSet
from basic_data.views.material_views import MaterialViewSet
# 新增：导入物料分类视图集
from basic_data.views.material_category_views import MaterialCategoryViewSet

# 1. 初始化DRF默认路由器
router = DefaultRouter()

# 2. 注册设备视图集，配置路由前缀（如'equipment'，可自定义）
# 路由前缀说明：最终拼接为 /api/basic/equipment/
router.register(
    r'equipment',  # 应用内路由前缀，不可省略，标识设备资源
    EquipmentViewSet,  # 关联的设备视图集
    basename='basic-equipment'  # 路由别名，用于反向解析（可选但推荐）
)

# 3. 注册物料视图集，保持路由规范一致
# 路由前缀说明：最终拼接为 /api/basic/material/
router.register(
    r'material',  # 应用内路由前缀，标识物料资源
    MaterialViewSet,  # 关联的物料视图集
    basename='basic-material'  # 路由别名，与设备保持统一命名规范
)

# 4. 新增：注册物料分类视图集（核心修改）
# 注册物料分类视图集
router.register(
    r'material-category',  # 路由前缀
    MaterialCategoryViewSet,
    basename='basic-material-category'
)

# 5. 配置应用内urlpatterns，包含路由器生成的所有路由
urlpatterns = [
    # 包含路由器自动生成的所有CRUD路由（设备、物料、物料分类）
    path('', include(router.urls)),
]