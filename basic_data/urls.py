# basic_data/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter

# 导入所有需要注册的视图集
from basic_data.views.equipment_views import EquipmentViewSet
# 修复：补充导入MaterialUnitViewSet
from basic_data.views.material_views import MaterialViewSet, MaterialCategoryViewSet, MaterialUnitViewSet
from basic_data.views.process_route_views import ProcessRouteViewSet
from basic_data.views.process_views import ProcessViewSet

# 1. 初始化DRF默认路由器
router = DefaultRouter()

# 2. 注册设备视图集
router.register(
    r'equipment',
    EquipmentViewSet,
    basename='basic-equipment'
)

# 3. 注册物料视图集
router.register(
    r'material',
    MaterialViewSet,
    basename='basic-material'
)

# 4. 注册物料分类视图集
router.register(
    r'material-category',
    MaterialCategoryViewSet,
    basename='basic-material-category'
)
# 4. 注册工序视图集（新增）
router.register(
    r'process',  # 路由前缀：/api/basic/process/
    ProcessViewSet,
    basename='basic-process'  # 路由别名，保持命名规范
)
# 5. 新增：注册物料单位视图集（核心补充）
router.register(
    r'material-unit',  # 路由前缀，与视图集命名一致
    MaterialUnitViewSet,
    basename='basic-material-unit'  # 路由别名，保持规范
)
router.register(
    r'process-route',  # 路由前缀：/api/basic/process-route/
    ProcessRouteViewSet,
    basename='basic-process-route'  # 路由别名
)
# 6. 配置应用内urlpatterns
urlpatterns = [
    path('', include(router.urls)),
]
