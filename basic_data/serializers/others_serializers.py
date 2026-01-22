from rest_framework import serializers

from basic_data.models import Supplier, Warehouse


# 3. 供应商序列化器
class SupplierSerializer(serializers.ModelSerializer):
    """供应商序列化器（简易占位版序列化）"""

    class Meta:
        model = Supplier
        fields = ['id', 'supplier_name', 'contact_info']
        read_only_fields = ['id']


# 4. 仓库序列化器
class WarehouseSerializer(serializers.ModelSerializer):
    """仓库序列化器（简易占位版序列化）"""

    class Meta:
        model = Warehouse
        fields = ['id', 'warehouse_name', 'warehouse_desc']
        read_only_fields = ['id']