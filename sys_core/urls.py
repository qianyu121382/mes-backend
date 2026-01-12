from django.urls import path

from sys_core.views import UserRegisterView,UserLoginView

# 暂时无业务接口，留空列表（可正常被Django解析，无报错）
urlpatterns = [
    # 注册接口：POST请求，地址为 /api/auth/register/（可根据实际需求调整前缀）
    path('register/', UserRegisterView.as_view(), name='user_register'),
    path('login/', UserLoginView.as_view(), name='user_login'),
]