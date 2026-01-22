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
    # 修复1：软删除模型需过滤 is_deleted=False
    queryset = Material.objects.filter(is_deleted=False)
    serializer_class = MaterialSerializer
    # 修复2：DRF 标准搜索字段是 search_fields（复数），且匹配模型实际字段
    search_fields = ['material_name']  # 支持名称+编码搜索


class MaterialUnitViewSet(BaseSoftDeleteModelViewSet):
    """
    物料单位视图集：继承通用软删除视图集，实现物料单位的CRUD操作
    """
    # 修复1：过滤软删除数据
    queryset = MaterialUnit.objects.filter(is_deleted=False)
    serializer_class = MaterialUnitSerializer
    # 修复2：search_fields（复数）+ 匹配模型实际字段（模型中是name，不是unit_name）
    search_fields = ['name', 'abbreviation']


class MaterialCategoryViewSet(BaseSoftDeleteModelViewSet):
    """
    物料分类视图集：继承通用软删除视图集，实现物料分类的CRUD操作
    """
    # 修复1：过滤软删除数据
    queryset = MaterialCategory.objects.filter(is_deleted=False)
    serializer_class = MaterialCategorySerializer
    # 修复2：search_fields（复数）+ 匹配模型字段
    search_fields = ['category_name']
    # 修复3：物料分类的root_category是枚举字段，修正枚举过滤配置
    enum_filter_field = 'root_category'  # 匹配模型中的root_category字段
    enum_class = MaterialRootCategoryEnum  # 关联正确的枚举类
    # 移除错误的category_type（模型中无此字段）