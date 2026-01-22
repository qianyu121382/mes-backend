# basic_data/views/material_views.py
from rest_framework import permissions
from .base_views import BaseSoftDeleteModelViewSet
from ..models import material, MaterialCategory
from ..serializers.material_serializers import MaterialSerializer


class MaterialViewSet(BaseSoftDeleteModelViewSet):
    """
    物料档案视图集：继承通用软删除视图集
    提供物料的CRUD操作、软删除及搜索过滤功能
    """
    queryset = Material.objects.all().order_by('-create_time')
    serializer_class = MaterialSerializer
    # 配置模糊搜索字段（假设模型有name字段）
    search_field = 'name'
    # 如需枚举过滤可添加如下配置（示例）
    # enum_filter_field = 'status'
    # enum_class = MaterialStatusEnum  # 需导入实际的枚举类

    # 如需自定义权限可重写
    # permission_classes = [permissions.IsAuthenticated, CustomPermission]

    def get_queryset(self):
        """扩展查询集：可添加物料特有的过滤条件"""
        queryset = super().get_queryset()
        # 示例：添加按分类过滤
        category_id = self.request.query_params.get('category_id', None)
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        return queryset