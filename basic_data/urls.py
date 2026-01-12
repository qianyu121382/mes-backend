# basic_data/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
# 导入设备视图集（已实现的EquipmentViewSet，位于basic_data/views.py）
from .views import EquipmentViewSet

# 1. 初始化DRF默认路由器
router = DefaultRouter()

# 2. 注册设备视图集，配置路由前缀（如'equipment'，可自定义）
# 路由前缀说明：最终拼接为 /api/basic/equipment/
router.register(
    r'equipment',  # 应用内路由前缀，不可省略，标识设备资源
    EquipmentViewSet,  # 关联的设备视图集
    basename='basic-equipment'  # 路由别名，用于反向解析（可选但推荐）
)

# 3. 配置应用内urlpatterns，包含路由器生成的所有路由
urlpatterns = [
    # 包含路由器自动生成的设备CRUD路由
    path('', include(router.urls)),
]

