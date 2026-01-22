from django.db import models
from django.utils.translation import gettext_lazy as _
from basic_data.models.base_models import SoftDeleteModel
from .enums import EquipmentStatus  # 相对导入，同包内直接引用.enums


# 2. 设备档案（继承 SoftDeleteModel，完成两处修改：移除is_active、更新status）
class Equipment(SoftDeleteModel):  # 继承抽象基类
    # 移除原有 equipment_code 字段
    equipment_name = models.CharField(
        _("设备名称"),
        max_length=100,
        unique=True,  # 核心配置：保证设备名称唯一，无其他额外限制
        help_text=_("如“裁切机”“全自动印刷机”“粘盒机”（名称不可重复）")
    )
    model = models.CharField(_("设备型号"), max_length=100, blank=True, null=True)
    # 改造：替换原布尔类型status，使用枚举类定义三种状态
    status = models.IntegerField(
        _("设备状态"),
        choices=EquipmentStatus.choices,  # 关联枚举选项（admin后台自动渲染下拉框）
        default=EquipmentStatus.NORMAL,  # 默认值：正常运行
        help_text=_("设备当前状态：正常=0，故障=1，停用=2")
    )

    class Meta:
        verbose_name = _("设备档案")
        verbose_name_plural = _("设备档案")
        db_table = "basic_data_equipment"
        indexes = [models.Index(fields=["equipment_name"], name="idx_equipment_name")]

    def __str__(self):
        return self.equipment_name
