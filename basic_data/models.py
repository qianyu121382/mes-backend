from django.db import models
from django.utils.translation import gettext_lazy as _

# 1. 物料档案（无改动，供后续扩展）
class Material(models.Model):
    MATERIAL_TYPE_CHOICES = (
        ("RAW", _("原辅材料")),
        ("SEMI_FINISHED", _("半成品")),
    )
    material_code = models.CharField(
        _("物料编号"), max_length=50, unique=True,
        help_text=_("如MAT-RAW-001（原辅材）、MAT-SEMI-001（半成品）")
    )
    material_name = models.CharField(_("物料名称"), max_length=100)
    material_type = models.CharField(_("物料类型"), max_length=20, choices=MATERIAL_TYPE_CHOICES, default="RAW")
    spec = models.CharField(_("物料规格"), max_length=200, blank=True, null=True)
    unit = models.CharField(_("计量单位"), max_length=20, default="kg")
    is_active = models.BooleanField(_("是否启用"), default=True)
    create_time = models.DateTimeField(_("创建时间"), auto_now_add=True)
    update_time = models.DateTimeField(_("更新时间"), auto_now=True)

    class Meta:
        verbose_name = _("物料档案")
        verbose_name_plural = _("物料档案")
        db_table = "basic_data_material"
        indexes = [models.Index(fields=["material_code"], name="idx_material_code")]

    def __str__(self):
        return f"{self.material_code} - {self.material_name}"

# 2. 设备档案（无改动，供后续扩展）
class Equipment(models.Model):
    equipment_code = models.CharField(
        _("设备编号"), max_length=50, unique=True,
        help_text=_("如EQU-001（裁切机）、EQU-002（印刷机）")
    )
    equipment_name = models.CharField(_("设备名称"), max_length=100)
    model = models.CharField(_("设备型号"), max_length=100, blank=True, null=True)
    status = models.BooleanField(_("是否正常运行"), default=True)
    is_active = models.BooleanField(_("是否启用"), default=True)
    create_time = models.DateTimeField(_("创建时间"), auto_now_add=True)
    update_time = models.DateTimeField(_("更新时间"), auto_now=True)

    class Meta:
        verbose_name = _("设备档案")
        verbose_name_plural = _("设备档案")
        db_table = "basic_data_equipment"
        indexes = [models.Index(fields=["equipment_code"], name="idx_equipment_code")]

    def __str__(self):
        return f"{self.equipment_code} - {self.equipment_name}"

# 3. 工序信息（核心调整：移除直接关联工艺的外键，改为通过中间表关联）
class ProcessStep(models.Model):
    """单个生产工序（可被多个工艺复用），如裁切、印刷、粘盒"""
    step_code = models.CharField(
        _("工序编号"), max_length=50, unique=True,
        help_text=_("如STEP-001（裁切）、STEP-002（印刷）")
    )
    step_name = models.CharField(_("工序名称"), max_length=100)
    operation_requirement = models.TextField(_("操作要求"), blank=True, null=True)
    # 可选关联设备（非强制，基础阶段可留空）
    related_equipment = models.ForeignKey(
        Equipment, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("关联设备")
    )
    is_active = models.BooleanField(_("是否启用"), default=True)
    create_time = models.DateTimeField(_("创建时间"), auto_now_add=True)
    update_time = models.DateTimeField(_("更新时间"), auto_now=True)

    class Meta:
        verbose_name = _("工序信息")
        verbose_name_plural = _("工序信息")
        db_table = "basic_data_process_step"
        indexes = [models.Index(fields=["step_code"], name="idx_process_step_code")]

    def __str__(self):
        return f"{self.step_code} - {self.step_name}"

# 4. 工艺模板（核心调整：通过中间表与工序建立多对多关系）
class ProcessTemplate(models.Model):
    """工艺路线模板，如“牛皮纸盒工艺”“礼品盒工艺”"""
    template_code = models.CharField(
        _("模板编号"), max_length=50, unique=True,
        help_text=_("如PROC-TPL-001（牛皮纸盒工艺）")
    )
    template_name = models.CharField(_("模板名称"), max_length=100)
    description = models.TextField(_("模板描述"), blank=True, null=True)
    # 多对多关联工序：通过中间表ProcessTemplateStep存储“工序在当前工艺的序号”
    steps = models.ManyToManyField(
        ProcessStep, through="ProcessTemplateStep", related_name="process_templates",
        verbose_name=_("关联工序")
    )
    is_active = models.BooleanField(_("是否启用"), default=True)
    create_time = models.DateTimeField(_("创建时间"), auto_now_add=True)
    update_time = models.DateTimeField(_("更新时间"), auto_now=True)

    class Meta:
        verbose_name = _("工艺模板")
        verbose_name_plural = _("工艺模板")
        db_table = "basic_data_process_template"
        indexes = [models.Index(fields=["template_code"], name="idx_process_template_code")]

    def __str__(self):
        return f"{self.template_code} - {self.template_name}"

# 5. 中间表：工艺-工序关联表（核心新增，存储工序在对应工艺中的专属序号）
class ProcessTemplateStep(models.Model):
    """工艺与工序的多对多中间表，额外存储「工序在当前工艺中的执行序号」"""
    process_template = models.ForeignKey(
        ProcessTemplate, on_delete=models.CASCADE, verbose_name=_("关联工艺模板")
    )
    process_step = models.ForeignKey(
        ProcessStep, on_delete=models.CASCADE, verbose_name=_("关联工序")
    )
    step_seq = models.IntegerField(
        _("工序在当前工艺中的序号"),
        help_text=_("数字越小越先执行，同一工序在不同工艺中可设不同序号")
    )
    create_time = models.DateTimeField(_("创建时间"), auto_now_add=True)

    class Meta:
        verbose_name = _("工艺-工序关联（含序号）")
        verbose_name_plural = _("工艺-工序关联（含序号）")
        db_table = "basic_data_process_template_step"
        # 唯一约束：同一工艺下，工序不可重复（避免同一工序在一个工艺中出现多次）
        unique_together = [["process_template", "process_step"]]
        # 索引优化：按工艺+序号查询（核心查询场景）
        indexes = [
            models.Index(fields=["process_template", "step_seq"], name="idx_template_step_seq"),
            models.Index(fields=["process_template", "process_step"], name="idx_template_step")
        ]

    def __str__(self):
        return f"{self.process_template.template_name} - {self.process_step.step_name}（序号：{self.step_seq}）"

# 6. 产品档案（无改动，仍与工艺模板一对一关联）
class ProductArchive(models.Model):
    """成品包装盒档案，一个产品对应一条专属工艺路线"""
    product_code = models.CharField(
        _("产品编号"), max_length=50, unique=True,
        help_text=_("如BOX-001（大号牛皮纸盒）")
    )
    product_name = models.CharField(_("产品名称"), max_length=100)
    spec = models.CharField(_("产品规格"), max_length=200)
    unit = models.CharField(_("计量单位"), max_length=20, default="个")
    # 产品与工艺模板一对一：一个产品对应一条专属工艺路线
    process_template = models.OneToOneField(
        ProcessTemplate, on_delete=models.SET_NULL, null=True,
        related_name="related_product", verbose_name=_("关联工艺模板")
    )
    is_active = models.BooleanField(_("是否启用"), default=True)
    create_time = models.DateTimeField(_("创建时间"), auto_now_add=True)
    update_time = models.DateTimeField(_("更新时间"), auto_now=True)

    class Meta:
        verbose_name = _("产品档案")
        verbose_name_plural = _("产品档案")
        db_table = "basic_data_product_archive"
        indexes = [models.Index(fields=["product_code"], name="idx_product_code")]

    def __str__(self):
        return f"{self.product_code} - {self.product_name}"
