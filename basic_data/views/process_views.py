from rest_framework.permissions import IsAuthenticated

from basic_data.serializers.process_serializers import ProcessSerializer
from basic_data.views.base_views import BaseSoftDeleteModelViewSet
from basic_data.models.process import Process

class ProcessViewSet(BaseSoftDeleteModelViewSet):
    """
    工序视图集：基于通用软删除视图集实现CRUD
    支持：模糊搜索（工序名称/编码）、分页、软删除、统一响应格式
    """
    queryset = Process.objects.all()
    serializer_class = ProcessSerializer
    permission_classes = [IsAuthenticated]
    # 配置模糊搜索字段：支持按工序名称/编码搜索
    search_field = "name"  # 可改为或自定义多字段搜索逻辑