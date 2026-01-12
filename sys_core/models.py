from django.db import models
from django.contrib.auth.models import BaseUserManager, AbstractBaseUser, PermissionsMixin

# 1. 角色模型（保持不变，完全复用原有代码）
class Role(models.Model):
    ROLE_CHOICES = (
        ('boss', '老板'),
        ('senior', '高层员工'),
        ('worker', '工人'),
    )
    name = models.CharField(max_length=32, choices=ROLE_CHOICES, unique=True, verbose_name='角色名称')
    desc = models.TextField(blank=True, null=True, verbose_name='角色描述')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '角色'
        verbose_name_plural = '角色'

    def __str__(self):
        return self.get_name_display()

# 2. 自定义用户管理器（必须实现，用于Django用户创建、查询，支持手机号登录）
class CustomUserManager(BaseUserManager):
    """
    自定义用户管理器：适配无username的自定义用户模型，以phone作为核心标识
    """
    def create_user(self, phone, password=None, name=None, **extra_fields):
        """
        创建普通用户
        :param phone: 手机号（核心标识，必填）
        :param password: 密码（可选，若为None则无法登录）
        :param name: 姓名（可选）
        :param extra_fields: 额外字段
        :return: 自定义User实例
        """
        # 校验手机号必填
        if not phone:
            raise ValueError('手机号必须填写，且作为登录账号')
        # 格式化手机号（去除空格等，保证一致性）
        phone = self.normalize_email(phone)  # 复用normalize_email方法，仅做字符串格式化
        # 创建用户实例
        user = self.model(
            phone=phone,
            name=name or '',  # 姓名默认空字符串
            **extra_fields
        )
        # 加密密码并保存（Django内置方法，保证密码安全存储）
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, password=None, name='超级管理员', **extra_fields):
        """
        创建超级用户（用于Django admin后台登录）
        :param phone: 手机号（超级管理员登录账号）
        :param password: 密码
        :param name: 姓名（默认“超级管理员”）
        :param extra_fields: 额外字段（强制激活、超级管理员权限）
        :return: 超级用户实例
        """
        # 强制设置超级管理员权限字段
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        # 校验权限字段，防止手动传入False
        if extra_fields.get('is_staff') is not True:
            raise ValueError('超级用户必须设置 is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('超级用户必须设置 is_superuser=True')

        # 调用create_user方法创建超级用户
        return self.create_user(phone, password, name, **extra_fields)

# 3. 重新设计的用户模型（仅包含需求字段，无冗余）
class User(AbstractBaseUser, PermissionsMixin):
    """
    完全重新设计的用户模型，核心字段：
    id（自动生成）、密码（继承AbstractBaseUser）、电话号（唯一）、最后登录时间（继承AbstractBaseUser）、
    姓名、注册时间、角色ID（关联Role模型）
    """
    # 需求字段实现
    phone = models.CharField(
        max_length=11,
        unique=True,  # 电话号唯一，不允许重复
        blank=False,
        null=False,
        verbose_name='联系电话（登录账号）'
    )
    name = models.CharField(
        max_length=50,
        blank=True,
        null=False,
        default='',
        verbose_name='真实姓名'
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='角色ID'  # 关联Role模型，对应角色ID
    )

    # 继承字段（满足需求，无需手动定义）
    # id：Django自动生成的自增主键（models.Model默认提供）
    # password：密码（加密存储，继承AbstractBaseUser）
    # last_login：最后登录时间（继承AbstractBaseUser，可空）
    # date_joined：注册时间（手动定义，自动记录创建时间）

    # 补充注册时间（需求中的“注册时间”）
    date_joined = models.DateTimeField(
        auto_now_add=True,
        verbose_name='注册时间'
    )

    # 辅助字段（Django admin后台必需，非业务核心）
    is_active = models.BooleanField(
        default=True,
        verbose_name='是否激活'
    )
    is_staff = models.BooleanField(
        default=False,
        verbose_name='是否允许访问admin后台'
    )

    # 关联自定义用户管理器
    objects = CustomUserManager()

    # 核心配置：指定“手机号”作为用户登录的唯一标识（替代默认的username）
    USERNAME_FIELD = 'phone'
    # 创建超级用户时，需要额外输入的字段（除了USERNAME_FIELD和password）
    REQUIRED_FIELDS = ['name']

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户'
        # 手机号索引优化，提高登录查询效率
        indexes = [
            models.Index(fields=['phone'], name='phone_idx'),
        ]

    def __str__(self):
        """
        模型字符串表示，返回“手机号（姓名）”，方便识别
        """
        return f"{self.phone}（{self.name or '未设置姓名'}）"

    # 可选：实现get_full_name和get_short_name，兼容Django认证系统
    def get_full_name(self):
        return self.name or self.phone

    def get_short_name(self):
        return self.phone