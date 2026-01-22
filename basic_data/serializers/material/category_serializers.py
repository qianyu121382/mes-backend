from rest_framework import serializers

from basic_data.models import MaterialCategory
from basic_data.models.enums import MaterialRootCategoryEnum


class MaterialCategorySerializer(serializers.ModelSerializer):
    """
    物料分类基础序列化器（适用于详情、新增、修改）
    """
    # 额外返回顶级分类的中文名称（方便前端展示）
    root_category_label = serializers.CharField(
        source='get_root_category_display',
        read_only=True,
        help_text="顶级分类中文名称"
    )
    # 父分类名称（只读，方便前端展示）
    parent_name = serializers.CharField(
        source='parent.category_name',
        read_only=True,
        allow_null=True,
        help_text="父分类名称"
    )
    # 子分类列表（只读，树形结构展示）
    children = serializers.SerializerMethodField(read_only=True, help_text="子分类列表")

    class Meta:
        model = MaterialCategory
        # 字段包含：模型所有字段 + 自定义的展示字段
        fields = [
            'id', 'category_name', 'parent', 'parent_name',
            'root_category', 'root_category_label', 'category_desc',
            'children', 'create_time', 'update_time'
        ]
        # 父分类仅在创建/修改时传入ID，前端展示用parent_name
        extra_kwargs = {
            'parent': {'write_only': False, 'allow_null': True},
            'root_category': {
                'choices': MaterialRootCategoryEnum.choices,
                'default': MaterialRootCategoryEnum.RAW_MATERIAL.value
            }
        }

    def get_children(self, obj):
        """递归序列化子分类，形成树形结构"""
        # 子分类查询集
        children = obj.children.all()
        if children:
            # 递归使用当前序列化器序列化子分类
            return MaterialCategorySerializer(children, many=True).data
        return []

    def validate(self, data):
        """
        数据校验：保证树形分类规则
        1. 顶级分类（parent=None）：root_category必须是枚举值，且无需手动传（自动匹配）
        2. 子分类（parent≠None）：root_category必须和父分类一致（自动继承）
        """
        parent = data.get('parent')
        root_category = data.get('root_category')

        # 1. 顶级分类（无父分类）
        if parent is None:
            # 强制顶级分类的root_category为枚举值（兜底校验）
            valid_root_values = [item[0] for item in MaterialRootCategoryEnum.choices]
            if root_category not in valid_root_values:
                raise serializers.ValidationError({
                    "root_category": f"顶级分类只能选择：{valid_root_values}（对应：原材料/半成品/成品）"
                })
            # 可选：强制顶级分类名称和枚举名称一致
            root_label = dict(MaterialRootCategoryEnum.choices).get(root_category)
            if data.get('category_name') != root_label:
                raise serializers.ValidationError({
                    "category_name": f"顶级分类名称必须为：{root_label}"
                })

        # 2. 子分类（有父分类）
        else:
            # 子分类自动继承父分类的root_category，忽略前端传入的值
            data['root_category'] = parent.root_category
            # 校验父分类是否存在
            if not MaterialCategory.objects.filter(id=parent.id).exists():
                raise serializers.ValidationError({"parent": "父分类不存在"})

        return data


class MaterialCategoryListSerializer(MaterialCategorySerializer):
    """
    物料分类列表序列化器（简化展示，仅保留核心字段）
    """

    class Meta(MaterialCategorySerializer.Meta):
        fields = [
            'id', 'category_name', 'parent_name',
            'root_category_label', 'create_time'
        ]
        # 列表接口只读
        read_only_fields = fields
