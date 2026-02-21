from rest_framework import serializers
from basic_data.models import Process
from basic_data.serializers.equipment_serializers import EquipmentSerializer


# 工序核心序列化器（支持增删改查，无额外限制检查）
class ProcessSerializer(serializers.ModelSerializer):
    """
    工序序列化器（暂时不添加任何业务限制检查）
    支持工序数据的序列化与反序列化
    """
    # 可选：将工序池的显示名称返回（只读，提升接口可读性，非必需）
    process_pool_display = serializers.CharField(
        source="get_process_pool_display",
        read_only=True
    )
    related_equipments = EquipmentSerializer(many=True, read_only=True)
    related_equipment_ids = serializers.ListField(
        child=serializers.IntegerField(),  # 列表中的元素必须是整数（设备ID）
        write_only=True,
        required=False,
        allow_empty=True,
        source="related_equipments"
    )
    class Meta:
        model = Process
        # 1. 选择序列化所有字段：fields = "__all__"
        # 2. 精准指定字段（推荐，更可控，避免后续模型新增字段意外暴露）
        fields = [
            "id",  # 模型自增主键
            "name",  # 工序名称
            "code",  # 工序编码
            "process_pool",  # 所属工序池
            "process_pool_display",  # 工序池显示名称（只读）
            "standard_work_hours",  # 标准工时
            "description",  # 工序描述
            "related_equipment_ids",
            "related_equipments",  # 关联设备（多对多，增改时传入设备id列表即可）
            # 软删除模型继承的字段（根据你的SoftDeleteModel字段调整）
            "is_deleted",
            "create_time",
            "update_time"
        ]
        # 可选：指定只读字段（无需前端提交，由后端自动生成/维护）
        read_only_fields = ["id", "create_time", "update_time", "is_deleted"]