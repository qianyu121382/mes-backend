from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate
from .models import Role

# 获取自定义User模型（推荐使用get_user_model，兼容AUTH_USER_MODEL配置）
User = get_user_model()


class RoleSerializer(serializers.ModelSerializer):
    """
    角色序列化器：用于嵌套返回用户关联的角色信息（可选，提升响应数据完整性）
    """

    class Meta:
        model = Role
        fields = ('id', 'name', 'desc')  # 返回角色ID、名称（中文）、描述


class UserRegisterSerializer(serializers.ModelSerializer):
    """
    用户注册序列化器：处理注册数据校验、用户创建（核心序列化器）
    核心：校验手机号、两次密码一致性，自动加密密码
    """
    # 1. 新增确认密码字段（模型中无该字段，仅用于前端校验，write_only=True不返回给前端）
    confirm_password = serializers.CharField(
        write_only=True,
        max_length=128,
        required=True,
        label='确认密码',
        error_messages={
            'blank': '请输入确认密码',
            'required': '请输入确认密码'
        }
    )
    # 2. 角色字段：可选（前端若不传递，注册后角色为null，后续可在admin后台配置）
    role = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(),
        required=False,
        allow_null=True,
        label='角色ID'
    )

    class Meta:
        model = User
        # 注册需要接收的字段：手机号、姓名、密码、确认密码、角色ID
        fields = ('phone', 'name', 'password', 'confirm_password', 'role')
        extra_kwargs = {
            # 3. 字段额外配置（提高安全性和校验精度）
            'phone': {
                'required': True,
                'label': '联系电话（登录账号）',
                'error_messages': {
                    'blank': '请输入手机号',
                    'required': '请输入手机号',
                    'max_length': '手机号长度不能超过11位'
                }
            },
            'name': {
                'required': False,
                'allow_blank': True,
                'label': '真实姓名'
            },
            'password': {
                'write_only': True,  # 关键：密码仅用于接收输入，不返回给前端，防止泄露
                'min_length': 6,
                'max_length': 20,
                'label': '设置密码',
                'error_messages': {
                    'blank': '请设置密码',
                    'required': '请设置密码',
                    'min_length': '密码长度不能少于6位',
                    'max_length': '密码长度不能超过20位'
                }
            }
        }

    # 4. 字段级校验：手机号唯一性（防止重复注册）
    def validate_phone(self, value):
        # 校验手机号格式（11位数字，以13-9开头）
        if not value.isdigit() or len(value) != 11 or not value.startswith(('13', '14', '15', '16', '17', '18', '19')):
            raise serializers.ValidationError('请输入有效的11位手机号码')

        # 校验手机号是否已被注册
        if User.objects.filter(phone=value).exists():
            raise serializers.ValidationError('该手机号已被注册，请更换手机号')

        return value

    # 5. 全局校验：两次输入密码一致性（核心自定义校验逻辑）
    def validate(self, attrs):
        # attrs：前端提交的所有有效数据（已通过字段级校验）
        password = attrs.get('password')
        confirm_password = attrs.pop('confirm_password')  # 弹出确认密码（模型中无该字段，无需存入数据库）

        # 比对密码与确认密码是否一致
        if password != confirm_password:
            raise serializers.ValidationError({'confirm_password': '两次输入的密码不一致'})

        return attrs

    # 6. 重写create方法：创建用户并加密密码（Django密码必须加密存储）
    def create(self, validated_data):
        """
        validated_data：已通过所有校验的干净数据
        调用User模型的create_user方法（自定义用户管理器中实现），自动加密密码
        """
        # 提取密码（后续单独传入create_user）
        password = validated_data.pop('password')

        # 调用自定义用户管理器的create_user方法，创建用户（自动加密密码）
        user = User.objects.create_user(
            password=password,  # 传入密码，由create_user自动加密
            **validated_data  # 传递其他字段（name、role）
        )

        return user


class UserInfoSerializer(serializers.ModelSerializer):
    """
    用户信息序列化器：用于查询用户详情、返回用户信息（不含敏感字段）
    核心：隐藏密码、嵌套返回角色信息，提供完整且安全的用户数据
    """
    # 嵌套序列化角色信息（替代默认的角色ID，返回更详细的角色数据）
    role = RoleSerializer(read_only=True)
    # 格式化注册时间和最后登录时间（可选，提升前端处理效率）
    date_joined = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True)
    last_login = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', read_only=True, allow_null=True)

    class Meta:
        model = User
        # 返回的字段：核心信息+时间信息+角色信息，排除敏感字段（password、is_superuser等）
        fields = ('id', 'phone', 'name', 'role', 'date_joined', 'last_login', 'is_active')
        # 所有字段仅用于读取（查询），不允许修改（如需修改，可单独创建更新序列化器）
        read_only_fields = fields


class UserLoginSerializer(serializers.Serializer):
    """
    用户登录序列化器：仅用于校验登录数据（手机号、密码），无模型关联
    """
    phone = serializers.CharField(
        max_length=11,
        required=True,
        label='联系电话（登录账号）',
        error_messages={
            'blank': '请输入手机号',
            'required': '请输入手机号',
            'max_length': '手机号长度不能超过11位'
        }
    )
    password = serializers.CharField(
        write_only=True,
        min_length=6,
        max_length=20,
        required=True,
        label='登录密码',
        error_messages={
            'blank': '请输入登录密码',
            'required': '请输入登录密码',
            'min_length': '密码长度不能少于6位',
            'max_length': '密码长度不能超过20位'
        }
    )

    def validate(self, attrs):
        """
        全局校验：验证手机号是否存在、密码是否正确
        """
        phone = attrs.get('phone')
        password = attrs.get('password')

        # 1. 先校验手机号格式（与注册逻辑保持一致）
        if not phone.isdigit() or len(phone) != 11 or not phone.startswith(('13', '14', '15', '16', '17', '18', '19')):
            raise serializers.ValidationError({'phone': '请输入有效的11位手机号码'})

        # 2. 使用Django内置authenticate校验用户（适配自定义用户模型的手机号登录）
        # 注意：自定义用户模型中USERNAME_FIELD='phone'，authenticate会自动适配
        user = authenticate(
            request=self.context.get('request'),  # 传递request上下文，兼容后续扩展
            username=phone,  # 此处username参数实际接收的是自定义的手机号（USERNAME_FIELD）
            password=password
        )

        # 3. 校验用户是否存在、密码是否正确
        if not user:
            raise serializers.ValidationError({'non_field_errors': '手机号不存在或密码错误，请核对后重试'})

        # 4. 校验用户是否激活（禁用用户无法登录）
        if not user.is_active:
            raise serializers.ValidationError({'non_field_errors': '该账号已被禁用，请联系管理员'})

        # 5. 校验通过，将用户实例存入attrs，供后续视图使用
        attrs['user'] = user
        return attrs
