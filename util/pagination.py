# 项目根目录/pagination.py
from rest_framework.pagination import PageNumberPagination


class CustomPageNumberPagination(PageNumberPagination):
    """
    公共分页类（项目全局共享）
    支持前端通过page_size参数调整每页数据条数，适用于绝大多数列表接口
    """
    # 默认每页条数（全局统一，可在视图中单独覆盖）
    page_size = 10
    # 接收前端分页条数的参数名（与前端保持一致）
    page_size_query_param = 'page_size'
    # 前端最大可设置的每页条数（防止恶意请求大量数据，优化性能）
    max_page_size = 100
