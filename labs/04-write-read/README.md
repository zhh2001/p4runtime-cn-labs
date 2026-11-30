# 实验 04：Read、Write 与逐项错误

上一章只安装 pipeline。这一章开始用 Python 直接构造 `TableEntry`，一次写入多条 update，并把 Write RPC 的嵌套错误拆开。

## 先跑起来

第一个终端：

```bash
sudo make run LAB=04
```

第二个终端：

```bash
make controller LAB=04
```

controller 最后会恢复完整的双向表项。回到 P4Net 验证：

```text
p4net> h1 ping h2 3
```

P4Net 应显示 `3 sent, 3 received, 0% loss`。

## TableEntry builder 做了什么

`TableEntryBuilder` 不保存硬编码 ID。它先用 `P4InfoIndex` 找到 table、match field、action 和 action parameter，再把名称变成 P4Runtime 消息中的数字 ID。

本章的 builder 支持以下字段和编码。

- 无符号 `bit<W>` 的 canonical bytestring。
- IPv4 和 MAC 字符串。
- EXACT 与 LPM。
- direct action 及其参数。

本章的端口字段是 `bit<9>`。端口 2 的补零编码是 `00 02`，canonical 编码是 `02`，零值编码为一个 `00`。对 LPM 输入 `10.0.1.99/24` 时，builder 会清零主机位，发送 `10.0.1.0` 的字节序列，另用 `prefix_len=24` 表示前缀长度。

## Batch Write

第一次 Write 包含四条 `INSERT`：两个 exact `allow_src` 和两个 LPM `route_v4`。`WriteRequest.atomicity` 使用规范要求所有 server 都支持的 `CONTINUE_ON_ERROR`。

`CONTINUE_ON_ERROR` 会尝试每条 update，成功的操作会保留，转发中的包可能看到中间状态。另有两种可选模式。`ROLLBACK_ON_ERROR` 在失败后恢复批次开始前的状态，`DATAPLANE_ATOMIC` 让每个包只看到批次开始前或完成后的状态。

## Wildcard Read

`read_table("route_v4")` 只设置 table ID，不填写 match fields，因此会读回这张表的普通 entry。Read RPC 返回 stream，公共 client 会逐个展开 `ReadResponse.entities`。

本实验期望看到：

```text
wildcard Read：allow_src=2
wildcard Read：route_v4=2
```

default entry 不包含在这里的计数中。要读取它，需要构造 `is_default_action=true` 的查询，这在 Shell 章节已经演示过。

## 为什么一个 Write 错误有三层

controller 随后对两个已存在的匹配键再次执行 `INSERT`。gRPC 顶层状态是 `UNKNOWN`，各项错误位于响应的 trailing metadata。

```text
grpc-status-details-bin
└── google.rpc.Status
    ├── details[0] -> p4.v1.Error: ALREADY_EXISTS
    └── details[1] -> p4.v1.Error: ALREADY_EXISTS
```

`parse_write_error()` 按 `details` 的位置保留原 batch index，并跳过 canonical code 为 `OK` 的项目。正常输出类似：

```text
Write RPC 中有 update 失败：
  update[0] ALREADY_EXISTS: ...
  update[1] ALREADY_EXISTS: ...
```

排查失败项时，用 `update[i]` 对照原请求中相同位置的 update。

## CRUD 的剩余部分

controller 还会依次完成：

1. 用 `MODIFY` 把 h2 路由临时指向错误端口。
2. 再次 `MODIFY` 恢复 port 2。
3. `DELETE` h2 路由并确认表项数变成 1。
4. 重新 `INSERT`，确认表项数回到 2。

删除普通表项时，服务器按 table ID、match fields 和 priority 定位。实验复用了带 action 的对象，服务器只读取用于定位的字段。

在 P4Net 中输入 `exit` 后，forwarding state 随实验关闭而清除。终端不可用时使用 `sudo make stop`。
