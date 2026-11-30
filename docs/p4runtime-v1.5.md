# P4Runtime v1.5 变更导读

P4Runtime v1.5.0 增加了自适应负载均衡、按设备查询 Capabilities 和组播故障切换所需的字段。完整变更见[规范的版本说明](https://p4lang.github.io/p4runtime/spec/v1.5.0/P4Runtime-Spec.html#_changes_in_v1_5_0)。

## Capabilities 带上 device_id

`CapabilitiesRequest.device_id` 用于查询指定设备的能力。填写有效 ID 时，响应包含服务器通用能力和该设备的能力。字段留空时，响应只包含服务器通用能力。实验 03~07 的 Python client 使用下列写法。

```python
request = p4runtime_pb2.CapabilitiesRequest(device_id=self.device_id)
```

`CapabilitiesResponse.experimental` 是 Protobuf `Any`，用于传递实验性能力，具体消息格式由实现方定义。

## 设备 ID 与零值

设备 ID 必须非零。`CapabilitiesRequest` 中的零值表示省略设备筛选条件。实验拓扑统一使用 `device_id=1`，Python client 在连接前校验设备 ID。

## ActionProfile 的新选择方式

v1.5 增加了三个与 action selector 有关的字段。

- P4Info 的 `weights_disallowed` 为 true 时，权重由交换机决定，控制器必须将 `weight` 留空。
- 一次性配置中的 `ActionProfileActionSet.action_selection_mode` 按 group 指定选择算法。
- 同一消息的 `size_semantics` 指定按 member 数量或权重总和计算 group 大小。

[实验 06](../labs/06-selector-replication/README.md)在 BMv2 上使用传统 member/group 编程。上述字段的消息构造由单元测试覆盖。

## Multicast backup replicas

每个组播 `Replica` 可以携带有序的 `backup_replicas`。支持这项能力的 target 会选择顺序最靠前且端口可用的副本。更靠前的端口恢复后会切回。本仓库通过单元测试验证该字段的 Protobuf 表示。见[组播副本规则](https://p4lang.github.io/p4runtime/spec/v1.5.0/P4Runtime-Spec.html#_multicastgroupentry)。

## 版本号不能代替能力探测

Python client 使用 1.5.0 bindings，Shell 0.0.6 使用 1.4.1 bindings。本教程验证的 BMv2 在 Capabilities 中返回 1.3.0。各项能力的实测情况见[兼容性说明](compatibility.md)。

[实验 07](../labs/07-stream-arbitration/README.md)对照了 v1.5 的历史最高 election ID 规则与本教程 BMv2 的接管行为。
