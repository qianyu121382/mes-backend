# basic_data/views/equipment_views.py
from rest_framework.viewsets import ModelViewSet

from basic_data.models import Equipment
from basic_data.models.enums import EquipmentStatus
from basic_data.serializers.equipment_serializers import EquipmentSerializer
from .base_views import BaseSoftDeleteModelViewSet


class EquipmentViewSet(BaseSoftDeleteModelViewSet):
    """
    设备档案视图集：基于通用父类，仅配置差异化逻辑
    - 继承通用的增删改查+统一响应+软删除逻辑
    - 自定义：搜索字段、枚举过滤字段、默认排序
    """
    serializer_class = EquipmentSerializer
    queryset = Equipment.objects.filter(is_deleted=False).order_by("-create_time")
    # 配置差异化参数
    search_field = "equipment_name"  # 名称搜索字段
    enum_filter_field = "status"  # 枚举过滤字段
    enum_class = EquipmentStatus  # 枚举类