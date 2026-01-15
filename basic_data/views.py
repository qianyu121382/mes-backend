from rest_framework import status
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db import transaction
from .models import Equipment
from .serializers import EquipmentSerializer
from django.db.models import Q

class EquipmentViewSet(ModelViewSet):
    """
    设备档案视图集：提供完整的增删改查接口（返回统一格式响应）
    - GET /api/equipment/：查询所有设备
    - GET /api/equipment/{id}/：查询单个设备详情
    - POST /api/equipment/：创建新设备
    - PUT /api/equipment/{id}/：全量更新设备
    - PATCH /api/equipment/{id}/：部分更新设备
    - DELETE /api/equipment/{id}/：软删除设备（标记is_deleted=True，不物理删除）
    """
    permission_classes = [IsAuthenticated]
    serializer_class = EquipmentSerializer
    # 优化：查询时过滤已软删除的数据，且继承模型默认排序
    queryset = Equipment.objects.filter(is_deleted=False).order_by("-create_time")

    # 保留搜索功能，移除冗余的 equipment_code 过滤（模型已删除该字段）
    def get_queryset(self):
        queryset = super().get_queryset()
        # 移除：equipment_code（模型已删除，无需再处理）
        equipment_name = self.request.query_params.get("equipment_name", None)

        # 仅按设备名称实现模糊搜索（适配模型变更）
        if equipment_name:
            queryset = queryset.filter(Q(equipment_name__icontains=equipment_name))

        return queryset

    # 改造 1：查询所有设备（GET /api/equipment/）- 支持分页，包装统一格式（无需大幅修改）
    def list(self, request, *args, **kwargs):
        paginator = self.pagination_class() if self.pagination_class else None

        # ========== 第三步：执行查询集过滤 ==========
        queryset = self.filter_queryset(self.get_queryset())

        # ========== 第四步：处理分页 + 打印分页结果 ==========
        # 处理分页（DRF 原生分页逻辑）
        page = self.paginate_queryset(queryset)
        if page is not None:
            # 分页场景：打印分页后的数据条数
            serializer = self.get_serializer(page, many=True)
            # 构造分页成功响应（与用户接口格式一致）
            paginated_data = self.get_paginated_response(serializer.data).data
            response_data = {
                'code': 200,
                'message': '查询设备列表成功',
                'data': paginated_data  # 包含 count/next/previous/results
            }
            return Response(response_data, status=status.HTTP_200_OK)

        # 无分页场景
        serializer = self.get_serializer(queryset, many=True)
        response_data = {
            'code': 200,
            'message': '查询设备列表成功',
            'data': {
                'count': len(serializer.data),
                'next': None,
                'previous': None,
                'results': serializer.data
            }
        }
        return Response(response_data, status=status.HTTP_200_OK)

    # 改造 2：查询单个设备（GET /api/equipment/{id}/）（无需修改，适配字段变更）
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        # 构造单个设备查询成功响应
        response_data = {
            'code': 200,
            'message': '查询设备详情成功',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

    # 改造 3：创建设备（POST /api/equipment/）（无需大幅修改，适配字段变更）
    @transaction.atomic  # 事务保障，创建失败回滚
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        # 手动校验（与用户注册接口逻辑一致）
        if serializer.is_valid():
            instance = serializer.save()
            # 构造创建成功响应（返回创建后的设备数据）
            response_data = {
                'code': 201,  # 201 表示资源创建成功
                'message': '创建设备成功',
                'data': self.get_serializer(instance).data
            }
            return Response(response_data, status=status.HTTP_201_CREATED)
        else:
            # 构造创建失败响应（返回具体错误信息）
            print("=" * 50)
            print("设备创建序列化器校验失败，具体错误：", serializer.errors)
            print("=" * 50)
            response_data = {
                'code': 400,
                'message': '创建设备失败，数据填写有误',
                'error': serializer.errors
            }
            return Response(response_data, status=status.HTTP_400_BAD_REQUEST)

    # 改造 4：全量更新设备（PUT /api/equipment/{id}/）（无需大幅修改，适配字段变更）
    @transaction.atomic
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)

        if serializer.is_valid():
            serializer.save()
            # 构造更新成功响应
            response_data = {
                'code': 200,
                'message': '更新设备成功',
                'data': self.get_serializer(instance).data
            }
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            # 构造更新失败响应
            print("=" * 50)
            print("设备更新序列化器校验失败，具体错误：", serializer.errors)
            print("=" * 50)
            response_data = {
                'code': 400,
                'message': '更新设备失败，数据填写有误',
                'error': serializer.errors
            }
            return Response(response_data, status=status.HTTP_400_BAD_REQUEST)

    # 改造 5：部分更新设备（PATCH /api/equipment/{id}/）- 复用 update 逻辑（无需修改）
    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)

    # 改造 6：删除设备（DELETE /api/equipment/{id}/）- 核心修改：实现软删除，替代物理删除
    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            # 软删除核心逻辑：不物理删除，仅更新 is_deleted=True
            instance.is_deleted = True
            instance.save(update_fields=['is_deleted', 'update_time'])  # 仅更新必要字段，提升效率

            # 构造软删除成功响应
            response_data = {
                'code': 200,
                'message': '软删除设备成功',
                'data': None
            }
            return Response(response_data, status=status.HTTP_200_OK)
        except Exception as e:
            # 构造软删除失败响应
            print("=" * 50)
            print("设备软删除失败，具体错误：", str(e))
            print("=" * 50)
            response_data = {
                'code': 400,
                'message': '软删除设备失败',
                'error': str(e)
            }
            return Response(response_data, status=status.HTTP_400_BAD_REQUEST)