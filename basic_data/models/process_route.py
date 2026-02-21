# basic_data/models/process_route.py
from django.db import models
from django.utils.translation import gettext_lazy as _
from basic_data.models import SoftDeleteModel
from .process import Process
from .product import Product

class ProcessRoute(SoftDeleteModel):
    """
    简化版工艺路线模型（带版本号，包装盒生产：通用模板+订单个性化工序）
    仅保留核心标识、版本号与关联，不包含额外工序扩展属性
    """
    # 核心唯一标识
    name = models.CharField(
        _("工艺路线名称"),
        max_length=64,
        help_text=_("如：礼盒-通用版、订单NO20240501-定制版")
    )
    code = models.CharField(
        _("工艺路线编码"),
        max_length=32,
        unique=True,
        help_text=_("唯一编码（如：ROUTE-BOX-GENERAL、ROUTE-20240501-001）")
    )
    # 重新添加：版本号字段（贴合需求，记录工艺路线迭代版本）
    version = models.CharField(
        _("版本号"),
        max_length=16,
        default="V1.0",
        help_text=_("工艺路线版本（模板更新/调整时升级，如V1.1、V2.0）")
    )
    # 基础数据关联（简化保留核心）
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_("关联产品"),
        help_text=_("通用模板绑定产品型号；定制版可绑定具体订单所属产品")
    )
    is_template = models.BooleanField(
        _("是否为通用模板"),
        default=False,
        help_text=_("True=通用工艺模板（可复用）；False=订单个性化工序（仅单次使用）")
    )
    order_code = models.CharField(
        _("关联订单编号"),
        max_length=64,
        blank=True,
        null=True,
        help_text=_("仅个性化工序填写：绑定具体生产订单编号")
    )
    # 基础状态控制
    is_active = models.BooleanField(
        _("是否启用"),
        default=True,
        help_text=_("禁用后无法被工单引用")
    )
    class Meta:
        verbose_name = _("工艺路线")
        verbose_name_plural = _("工艺路线管理")
        ordering = ["-create_time"]
        # 修正：重新添加 unique_together 约束，关联现有字段 name + version
        # 保证「同一工艺路线名称，不同版本号」不重复，贴合版本管理需求
        unique_together = [["name", "version"]]

    def __str__(self):
        template_tag = "[模板]" if self.is_template else "[定制]"
        return f"{self.name} {template_tag}（{self.code} - {self.version}）"

class ProcessRouteItem(SoftDeleteModel):
    """
    极简版工艺路线明细（仅绑定工艺路线+工序+执行顺序，无额外扩展字段）
    核心作用：定义某条工艺路线下，工序的执行先后顺序
    """
    # 关联主表（工艺路线）
    process_route = models.ForeignKey(
        ProcessRoute,
        on_delete=models.CASCADE,
        verbose_name=_("所属工艺路线"),
        related_name="route_items"  # 反向查询：工艺路线.route_items 获取所有关联工序明细
    )
    # 关联已实现的工序模型
    process = models.ForeignKey(
        Process,
        on_delete=models.PROTECT,  # 关联的核心工序不允许删除，防止数据丢失
        verbose_name=_("工序")
    )
    # 唯一核心扩展字段：执行顺序（满足需求，无其他额外属性）
    sequence = models.IntegerField(
        _("执行顺序"),
        help_text=_("数字越小越先执行（如1=第一步，2=第二步，依次类推）")
    )

    class Meta:
        verbose_name = _("工艺路线明细")
        verbose_name_plural = _("工艺路线明细管理")
        ordering = ["process_route", "sequence"]  # 按工艺路线分组，再按执行顺序排序
        # 唯一约束：同一条工艺路线中，同一工序仅能出现一次（避免重复排程）
        unique_together = [["process_route", "process"]]

    def __str__(self):
        return f"{self.process_route.name}（{self.process_route.version}）- 第{self.sequence}步：{self.process.name}"