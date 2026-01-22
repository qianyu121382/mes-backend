from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from basic_data.models import MaterialUnit


class MaterialUnitSerializer(serializers.ModelSerializer):
    """
    物料单位序列化器（适用于详情、新增、修改）
    """
    class Meta:
        model = MaterialUnit
        # 包含所有字段 + 基础模型的通用字段
        fields = [
            'id', 'name', 'abbreviation', 'description',
            'create_time', 'update_time', 'is_deleted', 'remark'
        ]
        # 字段权限配置
        extra_kwargs = {
            # 单位名称唯一，新增必填，修改只读（避免改名称导致历史数据混乱）
            'name': {'read_only': False, 'required': True},
            # 软删除/时间字段只读
            'is_deleted': {'read_only': True},
            'create_time': {'read_only': True},
            'update_time': {'read_only': True},
            # 备注/描述可选填
            'description': {'required': False, 'allow_blank': True, 'allow_null': True},
            'remark': {'required': False, 'allow_blank': True, 'allow_null': True}
        }

    def validate_name(self, value):
        """
        校验单位名称：
        1. 去重（新增/修改都要保证唯一）
        2. 格式校验（避免特殊字符）
        """
        # 去除首尾空格，统一格式
        value = value.strip()
        if not value:
            raise serializers.ValidationError(_("单位名称不能为空"))

        # 校验特殊字符
        invalid_chars = ['/', '\\', '*', '?', '"', '<', '>', '|']
        if any(char in value for char in invalid_chars):
            raise serializers.ValidationError(_("单位名称不能包含 / \ * ? \" < > | 等特殊字符"))

        # 新增场景：校验名称是否已存在
        if self.instance is None:
            if MaterialUnit.objects.filter(name=value, is_deleted=False).exists():
                raise serializers.ValidationError(_("该单位名称已存在（如：个、kg）"))
        # 修改场景：仅允许修改缩写/描述，名称禁止修改（核心约束）
        else:
            if value != self.instance.name:
                raise serializers.ValidationError(_("单位名称为核心基础数据，禁止修改（如需调整请新增）"))

        return value

    def validate_abbreviation(self, value):
        """校验单位缩写：可选填，若填写则去重"""
        if value:
            value = value.strip()
            # 新增场景
            if self.instance is None:
                if MaterialUnit.objects.filter(abbreviation=value, is_deleted=False).exists():
                    raise serializers.ValidationError(_("该单位缩写已存在（如：kg、m）"))
            # 修改场景
            else:
                if value != self.instance.abbreviation and MaterialUnit.objects.filter(
                        abbreviation=value, is_deleted=False
                ).exclude(id=self.instance.id).exists():
                    raise serializers.ValidationError(_("该单位缩写已被其他单位占用"))
        return value

class MaterialUnitListSerializer(MaterialUnitSerializer):
    """
    物料单位列表序列化器（简化展示）
    """
    class Meta(MaterialUnitSerializer.Meta):
        fields = ['id', 'name', 'abbreviation']  # 列表仅展示核心字段
        read_only_fields = fields  # 列表接口全只读