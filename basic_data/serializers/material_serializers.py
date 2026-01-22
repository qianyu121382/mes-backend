from rest_framework import serializers
from basic_data.models import MaterialCategory, MaterialUnit, material, MaterialInventory
# 移除无用的枚举导入：from basic_data.models.enums import MaterialTopCategoryEnum
from basic_data.serializers.others_serializers import SupplierSerializer, WarehouseSerializer


# 1. 物料树形分类序列化器（优化：展示顶级分类字段，方便前端快速识别）
class MaterialCategorySerializer(serializers.ModelSerializer):
    """物料树形分类序列化器（支持递归展示子分类，适配5级分类结构）"""
    children = serializers.SerializerMethodField()
    # 新增：展示顶级分类名称（如“原材料”），方便前端快速识别
    root_category_name = serializers.SerializerMethodField()

    class Meta:
        model = MaterialCategory
        # 新增root_category/root_category_name，前端可快速获取顶级分类信息
        fields = ['id', 'category_name', 'parent', 'root_category', 'root_category_name', 'children', 'category_desc']
        read_only_fields = ['id']

    def get_children(self, obj):
        """自定义方法：递归序列化子分类，自动适配5级分类"""
        children = obj.children.all()
        if not children:
            return []
        return MaterialCategorySerializer(children, many=True, context=self.context).data

    def get_root_category_name(self, obj):
        """获取顶级分类的中文名称（如raw_material → 原材料）"""
        from basic_data.models.material import MaterialRootCategoryEnum
        return MaterialRootCategoryEnum.get_label_by_value(obj.root_category)


# 2. 物料单位序列化器（无变更）
class MaterialUnitSerializer(serializers.ModelSerializer):
    """物料单位序列化器（简易完整序列化）"""

    class Meta:
        model = MaterialUnit
        fields = ['id', 'unit_name', 'unit_desc']
        read_only_fields = ['id']


# 3. 物料档案序列化器（核心重构，适配模型删除top_category的变更）
class MaterialSerializer(serializers.ModelSerializer):
    """物料档案序列化器（适配模型重构，从category推导顶层分类）"""
    unit = MaterialUnitSerializer(read_only=True)
    supplier = SupplierSerializer(read_only=True, required=False)
    # 嵌套序列化分类，展示完整分类信息（含顶级分类）
    category = MaterialCategorySerializer(read_only=True)
    # 新增：从category推导顶层分类名称（替代原top_category_name）
    top_category_name = serializers.SerializerMethodField()

    class Meta:
        model = Material
        fields = [
            'id', 'material_name', 'category', 'top_category_name',  # 移除top_category字段
            'unit', 'supplier', 'spec',
            'cost_price', 'min_stock', 'create_time', 'update_time', 'is_deleted'
        ]
        read_only_fields = ['id', 'create_time', 'update_time', 'is_deleted']
        extra_kwargs = {
            # 移除top_category相关配置
            'unit': {'write_only': False, 'required': True},
            'supplier': {'write_only': False, 'required': False},
            # 模型中category已改为必填，此处同步设置required=True
            'category': {'write_only': False, 'required': True}
        }

    def get_top_category_name(self, obj):
        """自定义方法：从category的root_category推导顶层分类名称"""
        if not obj.category:
            return "未指定分类"
        from basic_data.models.material import MaterialRootCategoryEnum
        return MaterialRootCategoryEnum.get_label_by_value(obj.category.root_category)


# 4. 物料库存序列化器（无核心变更，仅兼容top_category_name的新逻辑）
class MaterialInventorySerializer(serializers.ModelSerializer):
    """物料库存序列化器（嵌套物料、仓库信息，展示完整库存详情）"""
    material = MaterialSerializer(read_only=True)
    warehouse = WarehouseSerializer(read_only=True, required=False)

    class Meta:
        model = MaterialInventory
        fields = [
            'id', 'material', 'warehouse', 'location', 'stock_quantity',
            'last_check_time', 'create_time', 'update_time', 'is_deleted'
        ]
        read_only_fields = ['id', 'create_time', 'update_time', 'is_deleted']
        extra_kwargs = {
            'material': {'write_only': False, 'required': True},
            'warehouse': {'write_only': False, 'required': False},
            'stock_quantity': {'required': False, 'default': 0.00}
        }


# 5. 物料库存创建/更新序列化器（简化版，无变更）
class MaterialInventoryWriteSerializer(serializers.ModelSerializer):
    """物料库存写入序列化器（简化版，仅保留必要写入字段）"""

    class Meta:
        model = MaterialInventory
        fields = ['id', 'material', 'warehouse', 'location', 'stock_quantity', 'last_check_time']
        read_only_fields = ['id']