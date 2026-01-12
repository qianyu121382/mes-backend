"""mysite URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""


from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,  # 获取JWT令牌（登录）
    TokenRefreshView,     # 刷新JWT令牌
)

urlpatterns = [
    path('admin/', admin.site.urls),
    # JWT接口
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    # 各应用路由分发
    path('api/sys/', include('sys_core.urls')),  # 系统核心接口
    path('api/basic/', include('basic_data.urls')),  # 基础数据接口
    path('api/work/', include('work_order.urls')),  # 工单管理接口
]