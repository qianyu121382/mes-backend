from django.db import models
from ..base_models import SoftDeleteModel


class MaterialCategory(SoftDeleteModel):
    """物料树形分类表"""
    category_name = models.CharField(
        verbose_name="分类名称",
        max_length=64,
        help_text="物料分类名称，如：纸张、白卡纸、250g白卡纸"
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.PROTECT,
        verbose_name="父分类",
        related_name="children",
        null=True,
        blank=True,
        help_text="顶级分类无父分类"
    )
    category_desc = models.TextField(
        verbose_name="分类描述",
        blank=True,
        null=True,
        help_text="物料分类补充说明"
    )

    class Meta:
        verbose_name = "物料分类"
        verbose_name_plural = "物料分类"
        db_table = "base_data_material_category"
        ordering = ["category_name"]
        unique_together = [["parent", "category_name"]]  # 同一父分类下名称唯一

    def __str__(self):
        return self.category_name
