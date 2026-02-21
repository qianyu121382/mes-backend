from django.db import models
from django.utils.translation import gettext_lazy as _
from basic_data.models import SoftDeleteModel
from .enums import ProcessPoolEnum
# 导入设备模型（假设设备模型为Equipment，已存在）
from .equipment import Equipment


class Process(SoftDeleteModel):
    """工序模型（支持数十种工序类型，关联不同工序池）"""
    # 核心字段
    name = models.CharField(
        _("工序名称"),
        max_length=64,
        unique=True,
        help_text=_("工序名称（如：激光切割、人工组装、尺寸质检）")
    )
    code = models.CharField(
        _("工序编码"),
        max_length=32,
        unique=True,
        help_text=_("工序唯一编码（如：CUT-LASER、ASSEMBLE-MANUAL、QC-SIZE）")
    )
    # 工序池关联（强相关/弱相关/质检）
    process_pool = models.CharField(
        _("所属工序池"),
        max_length=32,
        choices=ProcessPoolEnum.choices,
        default=ProcessPoolEnum.EQUIPMENT_WEAK,
        help_text=_("选择工序所属池子：强相关设备/弱相关设备/质检专属")
    )
    # 新增：标准工时（工序固有属性）
    standard_work_hours = models.DecimalField(
        _("标准工时"),
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text=_("工序执行的标准工时（单位：小时，如0.5表示30分钟）")
    )
    # 扩展字段（适配数十种工序的灵活配置）
    description = models.TextField(
        _("工序描述"),
        blank=True,
        null=True,
        help_text=_("工序详细说明（如：激光切割参数、质检标准等）")
    )
    # 优化：工序与设备（多对多关联，非必填，实现“无关联”效果）
    related_equipments = models.ManyToManyField(
        Equipment,
        blank=True,  # 表单层面非必填，可选择“无”
        verbose_name=_("关联设备"),
        help_text=_("仅设备强相关/弱相关工序可绑定（质检工序建议留空，支持多选）")
    )

    class Meta:
        verbose_name = _("工序")
        verbose_name_plural = _("工序管理")
        ordering = ["-create_time"]  # 移除全局sort，按创建时间排序即可

    def __str__(self):
        return f"{self.name}（{self.get_process_pool_display()}）"