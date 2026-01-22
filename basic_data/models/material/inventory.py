from django.db import models

from .. import Warehouse
from ..base_models import SoftDeleteModel
from .material import Material

class MaterialInventory(SoftDeleteModel):
    """物料库存表"""
    material = models.ForeignKey(
        Material,
        on_delete=models.PROTECT,
        verbose_name="物料",
        related_name="inventories",
        null=False,
        blank=False
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        verbose_name="仓库",
        null=False,
        blank=False
    )
    location = models.CharField(
        verbose_name="库位",
        max_length=64,
        blank=True,
        null=True,
        help_text="物料存放库位"
    )
    stock_quantity = models.DecimalField(
        verbose_name="库存数量",
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text="当前库存数量"
    )

    class Meta:
        verbose_name = "物料库存"
        verbose_name_plural = "物料库存"
        db_table = "inventory_material_inventory"
        ordering = ["material__material_name", "warehouse__warehouse_name"]
        unique_together = [["material", "warehouse", "location"]]
        indexes = [
            models.Index(fields=["material", "warehouse"]),
            models.Index(fields=["location"]),
        ]

    def __str__(self):
        return f"{self.material.material_name} - {self.warehouse.warehouse_name} - {self.stock_quantity}{self.material.unit}"