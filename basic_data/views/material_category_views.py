# basic_data/views/material_category_views.py
from rest_framework import permissions
from .base_views import BaseSoftDeleteModelViewSet
from ..models import MaterialCategory
from ..serializers.material_serializers import MaterialCategorySerializer


class MaterialCategoryViewSet(BaseSoftDeleteModelViewSet):
    """
    物料分类视图集：继承通用软删除视图集
    提供分类的CRUD操作，方便前端获取全部分类数据
    """
    # 1. 修复排序字段：改用实际存在的 category_name
    queryset = MaterialCategory.objects.all().order_by('category_name')
    serializer_class = MaterialCategorySerializer
    # 2. 修复搜索字段：改用实际存在的 category_name（原name不存在）
    search_field = 'category_name'

    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)