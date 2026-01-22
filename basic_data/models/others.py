from basic_data.models import SoftDeleteModel
from django.db import models
from django.utils.translation import gettext_lazy as _


class Supplier(SoftDeleteModel):
    """
    供应商表（简易占位版）
    场景：记录物料供应商的基础信息，支撑物料溯源、后续采购对接（后续可扩展完善）
    """
    supplier_name = models.CharField(
        _("供应商名称"),
        max_length=128,
        unique=True,
        help_text=_("供应商全称，如：XX纸业有限公司、XX油墨厂")
    )
    contact_info = models.CharField(
        _("联系方式"),
        max_length=64,
        blank=True,
        null=True,
        help_text=_("联系人、电话等基础联系方式（简易占位）")
    )

    class Meta:
        verbose_name = _("供应商")
        verbose_name_plural = _("供应商")
        db_table = "base_data_supplier"
        ordering = ["supplier_name"]

    def __str__(self):
        return self.supplier_name


class Warehouse(SoftDeleteModel):
    """
    仓库表（简易占位版）
    场景：记录物料存储仓库的基础信息，支撑库存分仓库管理、拣货发货（后续可扩展完善）
    """
    warehouse_name = models.CharField(
        _("仓库名称"),
        max_length=64,
        unique=True,
        help_text=_("仓库全称，如：一号原料仓、二号半成品仓、成品总仓")
    )
    warehouse_desc = models.TextField(
        _("仓库描述"),
        blank=True,
        null=True,
        help_text=_("仓库位置、用途等补充说明（简易占位）")
    )

    class Meta:
        verbose_name = _("仓库")
        verbose_name_plural = _("仓库")
        db_table = "base_data_warehouse"
        ordering = ["warehouse_name"]

    def __str__(self):
        return self.warehouse_name
