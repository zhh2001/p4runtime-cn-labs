# 实验 06：Action Selector 与 Multicast

这一章有三个主机：h1 访问 VIP `10.0.0.100`，Action Selector 在 h2、h3 两个 backend member 之间选择。目的地址 `239.1.1.1` 则通过 PRE 同时复制到两个 backend 端口。

## 运行

发组播包前，按[环境准备](../../docs/setup.md)安装系统 Python 的 Scapy。

终端一：

```bash
sudo make run LAB=06
```

终端二：

```bash
make controller LAB=06
```

controller 配置完成后会暂停。在 P4Net 中运行：

```text
p4net> h1 ping 10.0.0.100 20
```

P4Net 应显示 `20 sent, 20 received, 0% loss`。h2 和 h3 的 loopback 都配置了 VIP，selector 对源地址和 IPv4 identification 做哈希，把请求分到两个后端。两个端口的计数用于观察分流，具体比例随报文变化。回复通过单独的 member 3 返回 h1。

接着观察 multicast。先在 h2 和 h3 各启动一次限时抓包：

```text
p4net> h2 cmd sh -c 'timeout 60 tcpdump -lni h2-eth0 -c 1 "udp and dst 239.1.1.1" > build/logs/h2-mcast.log 2>&1 &'
p4net> h3 cmd sh -c 'timeout 60 tcpdump -lni h3-eth0 -c 1 "udp and dst 239.1.1.1" > build/logs/h3-mcast.log 2>&1 &'
```

用 `h2 cmd cat build/logs/h2-mcast.log` 和 `h3 cmd cat build/logs/h3-mcast.log` 确认两边都显示 `listening on`，再用系统 Python 中的 Scapy 从 h1 发一帧：

```text
p4net> h1 cmd /usr/bin/python3 -c "from scapy.all import Ether,IP,UDP,sendp; sendp(Ether(dst='01:00:5e:01:01:01')/IP(src='10.0.0.1',dst='239.1.1.1')/UDP(sport=9001,dport=9000), iface='h1-eth0', verbose=False)"
p4net> h2 cmd cat build/logs/h2-mcast.log
p4net> h3 cmd cat build/logs/h3-mcast.log
```

两个日志都应出现一条从 `10.0.0.1.9001` 发往 `239.1.1.1.9000` 的 UDP 抓包记录。回到 controller 终端按回车，它会读回 member、group、端口 counter 和 multicast replicas。最后在 P4Net 中输入 `exit`。

## Member、Group 与 TableEntry

`backend_selector` 是 `with_selector: true` 的 ActionProfile。controller 按依赖顺序配置：

1. INSERT 四个 `ActionProfileMember`。
2. INSERT group 100，其中 member 1、2 权重都为 1。
3. INSERT `MulticastGroupEntry` 1。
4. 最后 INSERT 引用 group/member 的 TableEntry。

表项引用的 group 或 member 必须先存在。清理时先删除表项，再删除 group 和 member。

VIP 表项的 action 是 `action_profile_group_id=100`。回程和 multicast 表项直接引用 member ID。P4Info 中标为 `selector` 的 fields 只参与动态选择，不进入 TableEntry match key。

## MulticastGroupEntry

group 1 包含 `(port=2, instance=1)` 和 `(port=3, instance=2)`。控制器通过 `Replica.port` 发送端口的 bytestring。

P4 action 设置 `standard_metadata.mcast_grp=1`。PRE 根据 group 1 的配置复制报文，`port` 指定输出端口，`instance` 标识副本。

## v1.5 新字段怎样处理

单元测试会构造这些 v1.5 消息：

- `ActionProfileActionSet.action_selection_mode=RANDOM`。
- `size_semantics=SUM_OF_MEMBERS`。
- P4Info `weights_disallowed=true`。
- multicast replica 的 `backup_replicas`。

本章在 BMv2 上运行的是传统 member/group 编程和默认哈希算法。上面的 v1.5 字段由单元测试覆盖其消息构造，见 [v1.5 变更导读](../../docs/p4runtime-v1.5.md)。
