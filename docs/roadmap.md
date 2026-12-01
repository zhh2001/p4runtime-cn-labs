# 学习路线

这条路线先让交换机动起来，再逐步拆开 P4Runtime 消息。章节顺序有意把复杂的 Python controller 放在 Shell 之后：先看清对象，再讨论代码怎么组织。

| 实验 | 主要问题 | 对应规范主题 |
| --- | --- | --- |
| 01 Pipeline 与 P4Info | P4 程序怎样变成控制面 API？ | Reference Architecture、P4Info、pipeline config |
| 02 TableEntry | controller 怎样写入和读回转发表？ | bytestring、TableEntry、Read、Write |
| 03 Python session | gRPC channel 和 controller session 如何建立？ | Capabilities、StreamChannel、arbitration |
| 04 批量操作与错误 | 一个 batch 部分失败时能看到什么？ | error reporting、atomicity |
| 05 Counter 与 Meter | 控制面如何观察并约束流量？ | CounterEntry、MeterEntry |
| 06 Selector 与复制 | ECMP 和 multicast 在 API 中怎样表达？ | ActionProfile、PRE |
| 07 Packet I/O 与主备 | 数据包怎样经过控制面，primary 失效后谁来接管？ | PacketIn、PacketOut、client arbitration |
| 08 Digest 事件上报 | 交换机怎样上报结构化事件，控制器怎样确认？ | DigestEntry、DigestList、DigestListAck |

## 每个实验的完成标准

完成实验后，可按下面的标准核对。

- P4 程序能从干净目录重新编译。
- 给出的命令可以按顺序运行。
- 结果可以通过编译产物、ping、抓包或 RPC 返回值观察。
- 涉及拓扑的实验关闭后会清理 BMv2、实验接口和主机命名空间。
- 规范要求与实测有差异时，文档说明 target 的实际行为。

## 后续阅读

本教程聚焦 BMv2 上的 P4Runtime 基础实验。硬件 target、厂商 SDK、完整 PSA extern、自定义 role config 和生产环境 TLS 可另查对应规范及设备文档。

完成这些实验后，继续阅读 [v1.5 变更导读](p4runtime-v1.5.md)和[兼容性说明](compatibility.md)。它们把规范新增字段与当前 BMv2 能运行的部分分开列出。
