# 实验 07：Packet I/O 与控制器仲裁

本实验用同一条 StreamChannel 演示 Packet I/O 和仲裁。交换机把普通端口收到的帧送到 CPU port，primary controller 根据目的 MAC 选择输出端口并发送 PacketOut。

## 先跑通 Packet I/O

终端一启动拓扑：

```bash
sudo make run LAB=07
```

终端二启动 primary。它使用 election ID `(0, 2)`，并负责安装 pipeline：

```bash
make controller LAB=07 ELECTION_ID=0,2 \
  CONTROLLER_ARGS="--name primary --install-pipeline"
```

回到 P4Net：

```text
p4net> h1 ping 10.0.0.2 3
```

拓扑已预置静态 ARP，所以每个 ICMP request 和 reply 都会走一次 PacketIn，再由 controller 发 PacketOut。primary 终端会打印 ingress port、egress port 和 punt reason。

## 接入 backup

终端三连接第二个 controller：

```bash
make controller LAB=07 ELECTION_ID=0,1 \
  CONTROLLER_ARGS="--name backup --promote-election-id 0,3"
```

backup 收到 `ALREADY_EXISTS`，表示同一 `(device_id, role)` 已有 primary。为了验证服务器端的权限检查，脚本通过 gRPC stub 发送一次测试 Write。BMv2 应返回 `PERMISSION_DENIED`。

此时再 ping，PacketIn 仍只到 primary，backup 保持安静。

## 模拟接管

在 primary 终端按 `Ctrl-C`。本教程验证的 BMv2 1.15 会给仍在线的 backup 发送 `OK`，先以 `(0, 1)` 将它提升为 primary。脚本随后主动把 election ID 更新为 `(0, 3)`。

原 backup 会写入并删除一条测试表项，确认 Write 权限。看到 `接管后的 Write 已成功` 后再次执行下列命令。

```text
p4net> h1 ping 10.0.0.2 3
```

流量应恢复，由原 backup 打印 PacketIn/PacketOut。结束时退出 controller，再在 P4Net 中输入 `exit`。

按 P4Runtime v1.5，原 primary 断开后，backup 此时会收到 `NOT_FOUND`。接管需要提交不小于该设备和 role 的历史最高值 `(0, 2)` 的 election ID。脚本也接受 `NOT_FOUND`，并同样提交 `(0, 3)`。

## ControllerPacketMetadata

P4 程序声明了两个 `@controller_header`：

| header | metadata ID | 字段 | bitwidth |
| --- | ---: | --- | ---: |
| `packet_in` | 1 | `ingress_port` | 16 |
| `packet_in` | 2 | `reason` | 8 |
| `packet_out` | 1 | `egress_port` | 16 |

编解码时从 P4Info 查找 metadata ID 和位宽。`PacketMetadata.value` 使用 canonical bytestring，端口 2 编码为单字节 `02`。

本实验把 BMv2 的 CPU port 设为 510。P4 程序用这个端口把报文交给控制器。

## Arbitration 要记住的边界

- 仲裁以 `(device_id, role)` 为单位。留空的默认 role 对应整个 pipeline。
- 默认 role 下，服务器将 PacketIn 发给 primary，只接受 primary 的 Write 和 PacketOut。
- Read 可直接通过 gRPC 连接发起。实验里的 backup 也能用 `GetForwardingPipelineConfig` 读取 P4Info。

[实验 08](../08-digest/README.md)接着用 `StreamChannel` 接收和确认 Digest 事件。
