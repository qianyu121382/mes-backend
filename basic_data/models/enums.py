from django.db import models
from django.utils.translation import gettext_lazy as _


class EquipmentStatus(models.IntegerChoices):
    """设备状态枚举类（继承Django内置IntegerChoices）"""
    NORMAL = 0, _("正常")  # 正常运行
    FAULT = 1, _("故障")  # 故障停机
    DISABLED = 2, _("停用")  # 主动停用（替代原is_active=False的场景）


class MaterialRootCategoryEnum(models.TextChoices):
    """
    物料顶级分类枚举类（字符串类型，适配CharField）
    限定树形分类最顶层只能是以下三类：原材料、半成品、成品
    """
    # 枚举值格式：标识符 = (数据库存储值, 后台显示名称)
    RAW_MATERIAL = ('raw_material', _('原材料'))  # 对应值：raw_material
    SEMI_FINISHED = ('semi_finished', _('半成品'))  # 对应值：semi_finished
    FINISHED_PRODUCT = ('finished_product', _('成品'))  # 对应值：finished_product

    @classmethod
    def get_all_values(cls):
        """获取所有枚举的数据库存储值（方便批量校验/查询）"""
        return [choice[0] for choice in cls.choices]

    @classmethod
    def get_label_by_value(cls, value):
        """根据存储值获取显示名称（如：raw_material → 原材料）"""
        for choice in cls.choices:
            if choice[0] == value:
                return choice[1]
        return None

from django.db import models
from django.utils.translation import gettext_lazy as _


class ProcessPoolEnum(models.TextChoices):
    """工序池枚举类（强相关设备/弱相关设备/质检专属）"""
    # 强相关设备工序池：工序执行高度依赖特定设备（如焊接、切割）
    EQUIPMENT_STRONG = "EQUIPMENT_STRONG", _("设备强相关工序池")
    # 弱相关设备工序池：工序对设备无强绑定（如人工组装、清洁）
    EQUIPMENT_WEAK = "EQUIPMENT_WEAK", _("设备弱相关工序池")
    # 质检专属工序池：纯质检类工序（如尺寸检测、外观验收）
    QUALITY_INSPECTION = "QUALITY_INSPECTION", _("质检专属工序池")