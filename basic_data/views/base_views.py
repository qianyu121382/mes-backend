# basic_data/views/base_views.py
from rest_framework import status
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db import transaction
from django.db.models import Q


class BaseSoftDeleteModelViewSet(ModelViewSet):
    """
    通用软删除模型视图集：封装通用的增删改查+统一响应格式逻辑
    特性：
    1. 统一的响应格式（code/message/data/error）
    2. 软删除逻辑（更新is_deleted=True）
    3. 事务控制（创建/更新/删除）
    4. 基础的名称模糊搜索能力
    5. 分页适配
    """
    permission_classes = [IsAuthenticated]
    # 子类需重写：serializer_class、queryset
    # 可选重写：search_field（模糊搜索字段，默认material_name/equipment_name）
    # 可选重写：enum_filter_field + enum_class（枚举过滤字段+枚举类）
    search_field = None
    enum_filter_field = None
    enum_class = None

    def get_queryset(self):
        """通用查询集：基础过滤已删除数据 + 名称模糊搜索 + 枚举字段过滤"""
        queryset = super().get_queryset()
        queryset = queryset.filter(is_deleted=False)

        # 1. 名称模糊搜索（子类可指定search_field）
        if self.search_field:
            search_value = self.request.query_params.get(self.search_field, None)
            if search_value:
                queryset = queryset.filter(Q(**{f"{self.search_field}__icontains": search_value}))

        # 2. 枚举字段过滤（子类需指定enum_filter_field + enum_class）
        if self.enum_filter_field and self.enum_class:
            enum_value = self.request.query_params.get(self.enum_filter_field, None)
            if enum_value:
                try:
                    # 数字值匹配
                    enum_int = int(enum_value)
                    if enum_int in [choice[0] for choice in self.enum_class.choices]:
                        queryset = queryset.filter(**{self.enum_filter_field: enum_int})
                except (ValueError, TypeError):
                    # 枚举名称匹配
                    enum_map = {choice.name: choice.value for choice in self.enum_class}
                    if enum_value.upper() in enum_map:
                        queryset = queryset.filter(**{self.enum_filter_field: enum_map[enum_value.upper()]})

        return queryset

    def list(self, request, *args, **kwargs):
        """通用列表查询：分页 + 统一响应格式"""
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            paginated_data = self.get_paginated_response(serializer.data).data
            return Response({
                'code': 200,
                'message': f'查询{self.serializer_class.Meta.model._meta.verbose_name_plural}成功',
                'data': paginated_data
            }, status=status.HTTP_200_OK)

        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'code': 200,
            'message': f'查询{self.serializer_class.Meta.model._meta.verbose_name_plural}成功',
            'data': {
                'count': len(serializer.data),
                'next': None,
                'previous': None,
                'results': serializer.data
            }
        }, status=status.HTTP_200_OK)

    def retrieve(self, request, *args, **kwargs):
        """通用详情查询：统一响应格式"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'code': 200,
            'message': f'查询{self.serializer_class.Meta.model._meta.verbose_name}详情成功',
            'data': serializer.data
        }, status=status.HTTP_200_OK)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        """通用创建：事务 + 统一响应格式"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            instance = serializer.save()
            return Response({
                'code': 201,
                'message': f'创建{self.serializer_class.Meta.model._meta.verbose_name}成功',
                'data': self.get_serializer(instance).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'code': 400,
            'message': f'创建{self.serializer_class.Meta.model._meta.verbose_name}失败，数据填写有误',
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        """通用更新：事务 + 统一响应格式（兼容全量/部分更新）"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)

        if serializer.is_valid():
            serializer.save()
            return Response({
                'code': 200,
                'message': f'更新{self.serializer_class.Meta.model._meta.verbose_name}成功',
                'data': self.get_serializer(instance).data
            }, status=status.HTTP_200_OK)
        return Response({
            'code': 400,
            'message': f'更新{self.serializer_class.Meta.model._meta.verbose_name}失败，数据填写有误',
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        """通用软删除：事务 + 统一响应格式"""
        instance = self.get_object()
        try:
            instance.is_deleted = True
            instance.save(update_fields=['is_deleted', 'update_time'])
            return Response({
                'code': 200,
                'message': f'软删除{self.serializer_class.Meta.model._meta.verbose_name}成功',
                'data': None
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'code': 400,
                'message': f'软删除{self.serializer_class.Meta.model._meta.verbose_name}失败',
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
