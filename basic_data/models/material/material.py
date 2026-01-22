from django.db import models
from ..base_models import SoftDeleteModel
from .category import MaterialCategory


class Material(SoftDeleteModel):
    """基础物料信息表"""
    material_code = models.CharField(
        verbose_name="物料编码",
        max_length=32,
        unique=True,
        help_text="物料唯一编码"
    )
    material_name = models.CharField(
        verbose_name="物料名称",
        max_length=64,
        help_text="物料名称"
    )
    category = models.ForeignKey(
        MaterialCategory,
        on_delete=models.PROTECT,
        verbose_name="物料分类",
        related_name="materials",
        null=False,
        blank=False,
        help_text="关联物料分类"
    )
    spec = models.CharField(
        verbose_name="规格型号",
        max_length=128,
        blank=True,
        null=True,
        help_text="物料规格型号"
    )
    unit = models.CharField(
        verbose_name="计量单位",
        max_length=16,
        default="个",
        help_text="物料计量单位，如：个、kg、张"
    )

    class Meta:
        verbose_name = "基础物料"
        verbose_name_plural = "基础物料"
        db_table = "base_data_material"
        ordering = ["material_code"]

    def __str__(self):
        return f"{self.material_code} - {self.material_name}"
