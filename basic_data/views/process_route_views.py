from basic_data.views.base_views import BaseSoftDeleteModelViewSet
from basic_data.models import ProcessRoute, ProcessRouteItem
from basic_data.serializers.process_route_serializers import ProcessRouteSerializer
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

class ProcessRouteViewSet(BaseSoftDeleteModelViewSet):
    """
    工艺路线视图集：基于通用软删除视图集实现基础CRUD
    支持：列表/详情/创建/更新/软删除 + 名称模糊搜索 + 统一响应格式
    """
    permission_classes = [IsAuthenticated]
    serializer_class = ProcessRouteSerializer
    # 基础查询集：过滤已删除的工艺路线
    queryset = ProcessRoute.objects.filter(is_deleted=False)
    # 配置模糊搜索字段：按工艺路线名称搜索
    search_field = "name"

    def get_queryset(self):
        """扩展查询集：保留基础过滤，新增按是否模板/是否启用过滤"""
        queryset = super().get_queryset()
        return queryset

    def update(self, request, *args, **kwargs):
        """重写更新逻辑：支持嵌套更新工艺路线明细"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()

        # 提取明细数据（如果有）
        route_items_data = request.data.pop('route_items', None)

        # 先更新工艺路线主表
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if not serializer.is_valid():
            return self._invalid_response(serializer.errors, "更新")

        serializer.save()

        # 若有明细数据，先删除原有明细再重新创建（简化版更新逻辑）
        if route_items_data is not None:
            instance.route_items.all().delete()  # 删除旧明细
            for item_data in route_items_data:
                ProcessRouteItem.objects.create(process_route=instance, **item_data)

        return self._success_response(serializer.data, "更新")

    def _success_response(self, data, action):
        """统一成功响应封装"""
        return Response({
            'code': 200,
            'message': f'{action}{self.serializer_class.Meta.model._meta.verbose_name}成功',
            'data': data
        }, status=status.HTTP_200_OK)

    def _invalid_response(self, errors, action):
        """统一失败响应封装"""
        return Response({
            'code': 400,
            'message': f'{action}{self.serializer_class.Meta.model._meta.verbose_name}失败，数据填写有误',
            'error': errors
        }, status=status.HTTP_400_BAD_REQUEST)