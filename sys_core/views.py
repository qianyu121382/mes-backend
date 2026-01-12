from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import UserRegisterSerializer, UserLoginSerializer
# 导入 simplejwt 的令牌生成工具
from rest_framework_simplejwt.tokens import RefreshToken


class UserRegisterView(APIView):
    """
    纯用户注册视图：仅处理注册请求，注册成功后返回 JWT 令牌
    """
    # 关键配置：关闭权限校验和认证校验，允许未登录用户访问注册接口
    permission_classes = []  # 无权限限制
    authentication_classes = []  # 无认证要求

    def post(self, request):
        """
        处理POST请求，核心注册逻辑 + 生成 JWT 令牌
        """
        # 1. 实例化序列化器，传入前端提交的请求数据
        serializer = UserRegisterSerializer(data=request.data)

        # 2. 手动校验（替代 raise_exception=True，方便打印错误）
        if serializer.is_valid():
            # 3. 校验通过，保存数据，创建用户（获取创建后的用户实例）
            user = serializer.save()

            # 4. 基于创建的用户实例，生成 JWT 令牌（核心：新增 JWT 逻辑）
            refresh = RefreshToken.for_user(user)  # 生成 refresh 令牌实例
            access_token = str(refresh.access_token)  # 提取 access_token 字符串
            refresh_token = str(refresh)  # 提取 refresh_token 字符串

            # 5. 构造注册成功的响应数据（包含 JWT 令牌，适配前端格式）
            response_data = {
                'code': 200,
                'message': '注册成功',
                'data': {
                    'accessToken': access_token,  # 对应前端的 accessToken
                    'refreshToken': refresh_token,  # 对应前端的 refreshToken
                    'userInfo': {  # 可选：返回简单用户信息，方便前端展示
                        'id': user.id,
                        'phone': user.phone,  # 假设序列化器中包含 phone 字段
                        'name': user.name  # 假设序列化器中包含 real_name 字段
                    }
                }
            }

            # 6. 返回响应，状态码201（Created）表示资源创建成功
            return Response(response_data, status=status.HTTP_201_CREATED)
        else:
            # 新增：打印序列化器校验失败的详细信息（核心！）
            print("=" * 50)
            print("序列化器校验失败，具体错误：", serializer.errors)
            print("=" * 50)

            # 7. 校验失败，返回400错误和具体错误信息
            response_data = {
                'code': 400,
                'message': '注册失败，数据填写有误',
                'error': serializer.errors  # 把具体错误返回给前端
            }
            return Response(response_data, status=status.HTTP_400_BAD_REQUEST)


class UserLoginView(APIView):
    """
    纯用户登录视图：仅处理登录请求，验证通过后返回 JWT 令牌
    """
    # 关键配置：关闭权限校验和认证校验，允许未登录用户访问登录接口
    permission_classes = []  # 无权限限制
    authentication_classes = []  # 无认证要求

    def post(self, request):
        """
        处理POST请求，核心登录逻辑 + 生成 JWT 令牌
        """
        # 1. 实例化登录序列化器，传入请求数据和上下文（包含request）
        serializer = UserLoginSerializer(
            data=request.data,
            context={'request': request}  # 传递request，供序列化器的authenticate使用
        )

        # 2. 校验登录数据
        if serializer.is_valid():
            # 3. 从校验通过的attrs中获取用户实例
            user = serializer.validated_data.get('user')

            # 4. 基于用户实例生成 JWT 令牌（与注册逻辑一致，保证前端适配性）
            refresh = RefreshToken.for_user(user)  # 生成refresh令牌
            access_token = str(refresh.access_token)  # 提取访问令牌（短期有效）
            refresh_token = str(refresh)  # 提取刷新令牌（长期有效，用于刷新access_token）

            # 5. 构造登录成功的响应数据（与注册响应格式统一，方便前端处理）
            response_data = {
                'code': 200,
                'message': '登录成功',
                'data': {
                    'accessToken': access_token,
                    'refreshToken': refresh_token,
                    'userInfo': {
                        'id': user.id,
                        'phone': user.phone,
                        'name': user.name,
                        'is_active': user.is_active,
                        'role_id': user.role.id if user.role else None  # 可选：返回角色ID，方便前端权限控制
                    }
                }
            }

            # 6. 返回响应，状态码200（OK）表示请求成功
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            # 打印校验失败详情，方便调试
            print("=" * 50)
            print("登录序列化器校验失败，具体错误：", serializer.errors)
            print("=" * 50)

            # 7. 校验失败，返回400错误和具体错误信息
            response_data = {
                'code': 400,
                'message': '登录失败，数据填写有误或账号信息不匹配',
                'error': serializer.errors
            }
            return Response(response_data, status=status.HTTP_400_BAD_REQUEST)
