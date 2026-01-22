from django.db import models
from django.utils.translation import gettext_lazy as _
from basic_data.models import SoftDeleteModel


class MaterialUnit(SoftDeleteModel):
    """
    物料单位模型（继承软删除抽象基类）
    用于管理各类物料的计量单位（如个、千克、米等）
    """
    # 单位名称（如：个、千克、米、件等）
    name = models.CharField(
        _("单位名称"),
        max_length=50,
        unique=True,
        help_text=_("物料的计量单位名称，如：个、千克、米等")
    )
    # 单位缩写（如：个、kg、m等，可选）
    abbreviation = models.CharField(
        _("单位缩写"),
        max_length=20,
        blank=True,
        null=True,
        help_text=_("单位的缩写形式，如：kg、m等（可选）")
    )
    # 单位描述（可选）
    description = models.TextField(
        _("单位描述"),
        blank=True,
        null=True,
        help_text=_("对该计量单位的补充说明（可选）")
    )

    class Meta:
        verbose_name = _("物料单位")
        verbose_name_plural = _("物料单位")
        ordering = ['name']  # 按单位名称正序排列

    def __str__(self):
        """模型实例的字符串表示"""
        return self.name if not self.abbreviation else f"{self.name}({self.abbreviation})"