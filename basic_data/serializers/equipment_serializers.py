from rest_framework import serializers
from basic_data.models import Equipment


class EquipmentSerializer(serializers.ModelSerializer):
    """
    设备档案序列化器
    """
    status_text = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Equipment
        fields = ['id', 'equipment_name', 'model', 'status', 'status_text',
                  'is_deleted', 'remark', 'create_time', 'update_time']
        read_only_fields = ["create_time", "update_time", "is_deleted"]