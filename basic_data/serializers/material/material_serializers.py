from rest_framework import serializers

from basic_data.models import Material


class MaterialSerializer(serializers.ModelSerializer):
    """
    基础物料信息序列化器（适用于详情、新增、修改）
    """
    # 关联展示物料分类的名称（只读，方便前端展示）
    category_name = serializers.CharField(
        source='category.category_name',
        read_only=True,
        help_text="物料分类名称"
    )
    # 关联展示物料分类的完整树形路径（如：原材料 > 纸张 > A4纸）
    category_full_path = serializers.SerializerMethodField(
        read_only=True,
        help_text="物料分类完整路径"
    )
    # 关联展示顶级分类名称（原材料/半成品/成品）
    root_category_label = serializers.CharField(
        source='category.get_root_category_display',
        read_only=True,
        help_text="物料所属顶级分类名称"
    )

    class Meta:
        model = Material
        # 包含模型所有字段 + 自定义展示字段
        fields = [
            'id', 'material_code', 'material_name',
            'category', 'category_name', 'category_full_path', 'root_category_label',
            'spec', 'unit', 'create_time', 'update_time', 'is_deleted', 'remark'
        ]
        # 字段权限配置
        extra_kwargs = {
            # 物料编码唯一，新增时必填，修改时只读
            'material_code': {'read_only': False, 'required': True},
            # 软删除字段仅管理员可修改
            'is_deleted': {'read_only': True},
            # 创建/更新时间只读
            'create_time': {'read_only': True},
            'update_time': {'read_only': True},
            # 备注字段可选
            'remark': {'required': False, 'allow_blank': True, 'allow_null': True}
        }

    def get_category_full_path(self, obj):
        """
        生成物料分类的完整树形路径（如：原材料 > 纸张 > A4纸）
        """
        path = []
        current_category = obj.category
        # 递归向上获取所有父分类名称
        while current_category:
            path.append(current_category.category_name)
            current_category = current_category.parent
        # 反转路径，从顶级到当前分类
        return ' > '.join(reversed(path)) if path else ''

    def validate_material_code(self, value):
        """
        校验物料编码：新增时唯一，修改时不重复（排除自身）
        """
        # 去除首尾空格
        value = value.strip()
        # 校验编码格式（可选：字母+数字，长度限制等）
        if not value.replace('-', '').replace('_', '').isalnum():
            raise serializers.ValidationError("物料编码仅支持字母、数字、下划线、横杠")

        # 新增场景：校验编码是否已存在
        if self.instance is None:
            if Material.objects.filter(material_code=value, is_deleted=False).exists():
                raise serializers.ValidationError("该物料编码已存在")
        # 修改场景：校验编码是否被其他物料占用
        else:
            if Material.objects.filter(
                    material_code=value,
                    is_deleted=False
            ).exclude(id=self.instance.id).exists():
                raise serializers.ValidationError("该物料编码已被其他物料占用")
        return value

    def validate_category(self, value):
        """
        校验物料分类：确保分类未被软删除
        """
        if value.is_deleted:
            raise serializers.ValidationError("所选物料分类已被删除，无法关联")
        return value


class MaterialListSerializer(MaterialSerializer):
    """
    基础物料列表序列化器（简化展示，提升列表接口性能）
    """

    class Meta(MaterialSerializer.Meta):
        # 列表仅展示核心字段
        fields = [
            'id', 'material_code', 'material_name',
            'category_name', 'root_category_label',
            'spec', 'unit'
        ]
        # 列表接口全只读
        read_only_fields = fields
