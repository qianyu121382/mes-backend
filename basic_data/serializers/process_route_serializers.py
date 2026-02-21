# basic_data/serializers/process_route_serializers.py
from rest_framework import serializers
from basic_data.models import ProcessRoute, ProcessRouteItem


class ProcessRouteItemSerializer(serializers.ModelSerializer):
    """
    工艺路线明细序列化器（极简版，仅实现基础序列化/反序列化）
    暂时无额外校验限制，保留模型核心字段
    """

    class Meta:
        model = ProcessRouteItem
        # 序列化所有字段（暂时无筛选，贴合"不加限制"需求）
        fields = "__all__"


class ProcessRouteSerializer(serializers.ModelSerializer):
    """
    工艺路线序列化器（带明细嵌套，极简版，无额外校验限制）
    嵌套关联工艺路线明细，方便一次性查询/创建完整工艺路线数据
    """
    # 嵌套序列化工艺路线明细，many=True表示一对多关联，read_only=False支持反序列化创建
    route_items = ProcessRouteItemSerializer(many=True, read_only=False)

    class Meta:
        model = ProcessRoute
        # 序列化所有字段（暂时无筛选，贴合"不加限制"需求）
        fields = "__all__"

    def create(self, validated_data):
        """
        重写create方法，支持嵌套创建工艺路线+明细
        因DRF默认不支持嵌套关联模型的批量创建，需手动处理route_items数据
        """
        # 1. 从验证后的数据中提取工艺路线明细数据（弹出，不参与主表创建）
        route_items_data = validated_data.pop('route_items', [])

        # 2. 创建工艺路线主表记录
        process_route = ProcessRoute.objects.create(**validated_data)

        # 3. 批量创建工艺路线明细记录，关联已创建的工艺路线
        for item_data in route_items_data:
            ProcessRouteItem.objects.create(
                process_route=process_route,
                **item_data
            )

        # 4. 返回创建完成的工艺路线对象（包含嵌套明细）
        return process_route