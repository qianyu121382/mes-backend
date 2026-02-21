# basic_data/models/product.py
from django.db import models
from django.utils.translation import gettext_lazy as _
from basic_data.models import SoftDeleteModel

class Product(SoftDeleteModel):
    """
    简化版产品档案模型（包装盒核心基础数据，支撑工艺路线关联）
    """
    name = models.CharField(
        _("产品名称"),
        max_length=64,
        help_text=_("如：350g白卡礼盒、快递纸箱（40*30*20cm）")
    )
    model = models.CharField(
        _("产品型号"),
        max_length=32,
        unique=True,
        help_text=_("如：BOX-LI-350、BOX-EXP-403020")
    )
    is_active = models.BooleanField(
        _("是否启用"),
        default=True,
        help_text=_("禁用后无法被工单/工艺路线引用")
    )

    class Meta:
        verbose_name = _("产品档案")
        verbose_name_plural = _("产品档案管理")
        ordering = ["-create_time"]

    def __str__(self):
        return f"{self.name}（{self.model}）"