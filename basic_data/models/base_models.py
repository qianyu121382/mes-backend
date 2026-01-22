# sys_core/base_models.py
from django.db import models
from django.utils.translation import gettext_lazy as _


class SoftDeleteModel(models.Model):
    """
    全局通用软删除抽象基类（一次编写，所有需要软删除的模型直接继承）
    特性：
    1. 自动添加 is_deleted 标记字段（默认 False，未删除）
    2. 自带创建时间、更新时间字段（额外复用，提升开发效率）
    3. 新增备注字段（可选填写，用于记录数据相关补充信息）
    4. 抽象类不生成数据库表，仅提供字段和逻辑复用
    """
    # 软删除核心字段：标记是否被删除（无需为每个模型手动添加）
    is_deleted = models.BooleanField(
        _("是否删除"),
        default=False,
        help_text=_("软删除标记：True=已删除（隐藏），False=未删除（正常显示）")
    )
    # 额外复用：公共时间字段（大部分模型都需要，避免重复编写）
    create_time = models.DateTimeField(_("创建时间"), auto_now_add=True)
    update_time = models.DateTimeField(_("更新时间"), auto_now=True)
    # 新增：备注属性（通用补充字段，适配绝大多数业务场景）
    remark = models.TextField(
        _("备注"),
        blank=True,  # 允许表单提交时为空
        null=True,  # 允许数据库中该字段为NULL
        help_text=_("数据补充备注信息（可选填写）")
    )

    class Meta:
        # 关键配置：标记该模型为抽象基类，不生成实际数据库表
        abstract = True
        # 可选：全局默认排序（按更新时间倒序）
        ordering = ['-update_time']
