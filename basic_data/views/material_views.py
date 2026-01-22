# basic_data/views/material_views.py
from rest_framework.permissions import IsAuthenticated
from .base_views import BaseSoftDeleteModelViewSet
from ..models import Material, MaterialUnit, MaterialCategory
from ..models.enums import MaterialRootCategoryEnum
from ..serializers.material.category_serializers import MaterialCategorySerializer
from ..serializers.material.material_serializers import MaterialSerializer
from ..serializers.material.unit_serializers import MaterialUnitSerializer


class MaterialViewSet(BaseSoftDeleteModelViewSet):
    """
    物料档案视图集：继承通用软删除视图集，实现物料的CRUD操作
    """
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer
    search_field = 'material_name'  # 支持物料名称模糊搜索
    enum_filter_field = 'category'  # 支持按分类枚举过滤
    enum_class = MaterialRootCategoryEnum  # 关联分类枚举类


class MaterialUnitViewSet(BaseSoftDeleteModelViewSet):
    """
    物料单位视图集：继承通用软删除视图集，实现物料单位的CRUD操作
    """
    queryset = MaterialUnit.objects.all()
    serializer_class = MaterialUnitSerializer
    search_field = 'unit_name'  # 支持单位名称模糊搜索


class MaterialCategoryViewSet(BaseSoftDeleteModelViewSet):
    """
    物料分类视图集：继承通用软删除视图集，实现物料分类的CRUD操作
    """
    queryset = MaterialCategory.objects.all()
    serializer_class = MaterialCategorySerializer
    search_field = 'category_name'  # 支持分类名称模糊搜索
    enum_filter_field = 'category_type'  # 支持按类型枚举过滤（如果有）
    enum_class = MaterialRootCategoryEnum  # 关联分类枚举类（如果有）
