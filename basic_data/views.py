from django.shortcuts import render

# Create your views here.
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from .models import Equipment
from .serializers import EquipmentSerializer

class EquipmentViewSet(ModelViewSet):
    """
    设备档案视图集：提供完整的增删改查接口
    - GET /api/equipment/：查询所有设备
    - GET /api/equipment/{id}/：查询单个设备详情
    - POST /api/equipment/：创建新设备
    - PUT /api/equipment/{id}/：全量更新设备（所有字段必填）
    - PATCH /api/equipment/{id}/：部分更新设备（仅传需要修改的字段）
    - DELETE /api/equipment/{id}/：删除设备（逻辑删除可调整is_active字段）
    """
    # 权限控制：仅登录用户可访问（与settings.py全局配置一致，可单独覆盖）
    permission_classes = [IsAuthenticated]
    # 序列化器
    serializer_class = EquipmentSerializer
    # 查询集：返回所有设备（可添加过滤条件，如仅返回启用设备）
    queryset = Equipment.objects.all().order_by("-create_time")

    # 可选：自定义查询集（如支持按设备编号、名称搜索）
    def get_queryset(self):
        queryset = super().get_queryset()
        # 从请求参数中获取搜索关键词
        equipment_code = self.request.query_params.get("equipment_code", None)
        equipment_name = self.request.query_params.get("equipment_name", None)

        if equipment_code:
            queryset = queryset.filter(equipment_code__icontains=equipment_code)
        if equipment_name:
            queryset = queryset.filter(equipment_name__icontains=equipment_name)

        return queryset