from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import Equipment


class EquipmentSerializer(serializers.ModelSerializer):
    """
    设备档案模型序列化器
    用于设备数据的序列化、反序列化及数据验证
    """

    class Meta:
        model = Equipment
        # 推荐：显式指定字段（比 __all__ 更安全，避免暴露不必要字段）
        fields = ['id', 'equipment_name', 'model', 'status', 'is_active', 'is_deleted', 'remark', 'create_time',
                  'update_time']
        read_only_fields = ["create_time", "update_time", "is_deleted"]  # 软删除标记仅后端修改，前端不可编辑

    # 保留原有跨字段校验：已停用设备不能设为正常运行
    def validate(self, data):
        """
        跨字段校验规则：已停用的设备（is_active=False）不能设置为正常运行状态（status=True）
        """
        # 1. 获取更新数据中的字段值（无提交则取实例原有值）
        is_active = data.get('is_active', self.instance.is_active if self.instance else True)
        status = data.get('status', self.instance.status if self.instance else True)

        # 2. 拦截非法数据组合
        if not is_active and status:
            raise serializers.ValidationError("已停用的设备不能设置为正常运行状态")

        # 3. 校验通过返回数据
        return data
