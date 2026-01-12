from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import Equipment  # 导入你的Equipment模型


class EquipmentSerializer(serializers.ModelSerializer):
    """
    设备档案模型序列化器
    用于设备数据的序列化、反序列化及数据验证
    """

    class Meta:
        # 关联对应的Django模型
        model = Equipment
        # 定义需要序列化/反序列化的字段
        # 方式1：指定所有字段（便捷，适合字段较少的场景）
        fields = "__all__"

        # 方式2：手动指定字段（更严谨，推荐生产环境使用，便于控制字段暴露范围）
        # fields = [
        #     "id", "equipment_code", "equipment_name", "model",
        #     "status", "is_active", "create_time", "update_time"
        # ]

        # 可选：指定只读字段（仅用于序列化返回，不接受反序列化输入，如自动生成的时间字段）
        read_only_fields = ["create_time", "update_time"]

    # 可选：自定义字段验证（以设备编号为例，确保格式规范）
    def validate_equipment_code(self, value):
        """
        验证设备编号格式，要求以EQU-开头，后接数字
        """
        if not value.startswith("EQU-"):
            raise serializers.ValidationError(_("设备编号格式错误，必须以EQU-开头（如EQU-001）"))
        if not value[4:].isdigit():
            raise serializers.ValidationError(_("设备编号格式错误，EQU-后必须跟随数字（如EQU-001）"))
        return value

    # 可选：自定义整体数据验证
    def validate(self, data):
        """
        全局验证，确保设备启用状态与运行状态的合理性
        """
        is_active = data.get("is_active", True)
        status = data.get("status", True)

        if not is_active and status:
            raise serializers.ValidationError(_("已停用的设备不能设置为正常运行状态"))
        return data
