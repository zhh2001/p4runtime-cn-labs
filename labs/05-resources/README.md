# 实验 05：Counter 与 Meter

这一章给 `route_v4` 加上三类资源：每条路由自己的 direct counter、按输出端口索引的 indirect counter，以及 packet meter。

## 运行步骤

终端一：

```bash
sudo make run LAB=05
```

终端二：

```bash
make controller LAB=05
```

controller 配好 pipeline、路由和 meter 后会暂停。回到 P4Net：

```text
p4net> h1 ping h2 5
```

看到 `5 sent, 5 received, 0% loss` 后，在 controller 终端按回车。对应两个端口和两条路由的计数应各增加 5 个包，byte count 也会增加。controller 还会读回 index 1 和 2 的 meter 配置。在 P4Net 中输入 `exit` 结束实验。

## Direct 与 indirect counter

`route_hits` 通过 table 的 `counters` property 绑定到 `route_v4`。每个 table entry 自动拥有一个 counter cell，命中 entry 时由 v1model 更新，P4 action 不需要显式调用 `count()`。

`port_packets` 是一个大小为 4 的独立 counter array。`rewrite_and_forward` 根据输出端口调用 `count(port)`，所以 index 1 和 2 分别统计发往两个端口的流量。

两者的控制面寻址也不同：

- `CounterEntry` 按 `counter_id` 和 `index` 寻址。
- `DirectCounterEntry` 按关联 TableEntry 的匹配键寻址。

本实验的 wildcard direct-counter read 只填写 `route_v4` 的 table ID，因此会返回该表所有普通 entry 的 counter data。

## 配置 MeterEntry

`port_meter` 同样是大小为 4 的 array，单位是 packets。controller 对 index 1 和 2 发送 `MODIFY MeterEntry`：

```text
cir=1000, cburst=100, pir=1000, pburst=100
```

P4Info 中本 meter 的 `MeterSpec.unit` 是 `PACKETS`。`cir` 和 `pir` 的单位是包/秒，`cburst` 和 `pburst` 的单位是包。上述参数足以让本章的手工 ping 保持 green。报文被标记为 red 时，action 会丢弃它。

meter cell 随 extern array 创建，控制器通过 `MODIFY` 更新配置。规范规定 cell 的默认配置会将所有报文标记为 green。

本实验验证 meter 配置和计数行为。若要测量限速精度，需要另行控制流量和测量发包速率。
