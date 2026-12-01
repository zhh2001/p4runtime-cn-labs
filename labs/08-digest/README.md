# 实验 08：Digest 事件上报

本章用 Digest 把源 MAC 和入端口上报给控制器。交换机仍在数据面转发原始报文，控制器通过实验 07 用过的 `StreamChannel` 接收结构化记录。

```text
h1 10.0.1.1 ──(1) s1 (2)── h2 10.0.1.2
```

拓扑预置了静态 ARP。P4 程序在端口 1 和 2 之间双向转发，并在端口 1 收到 IPv4 帧时生成 `source_seen_t` 记录。

## 1. 启用 Digest

在仓库根目录运行 `make setup` 准备环境。第一个终端启动拓扑。

```bash
sudo make run LAB=08
```

看到 `p4net>` 后，在第二个终端运行 controller。

```bash
make controller LAB=08
```

controller 取得 primary 权限并安装 pipeline。它从 P4Info 查找 `source_seen_t` 的 ID，用 `INSERT DigestEntry` 启用上报，再用 `Read` 核对配置。

## 2. 收到第一条记录

看到 `DigestEntry 已启用并读回` 后，在 P4Net 里执行：

```text
p4net> h1 ping h2 1
```

P4Net 应显示 `OK`，controller 会打印一条类似的记录：

```text
DigestList：list_id=1, src_mac=00:00:00:00:01:01, ingress_port=1
```

`list_id` 由服务器生成。首次上报后，controller 等待你在第二次 ping 后按回车。

## 3. 比较确认前后的上报

在首次上报后的 120 秒内，再执行一次 `h1 ping h2 1`，然后在 controller 终端按回车。两次请求的源 MAC 和入端口相同。第二次 ping 仍然成功，controller 会显示 `确认前未收到重复的 DigestList`，并发送第一次上报的 ACK。

看到 `已发送 DigestListAck` 后，第三次执行 `h1 ping h2 1`。controller 会打印一个新的 `list_id`，源 MAC 和入端口与第一次相同，然后确认这个新列表。

在 controller 终端按回车退出，再在 P4Net 中输入 `exit`。终端不可用时可运行 `sudo make stop`。

## 对照 P4Info 和消息字段

[P4 程序](main.p4)通过 v1model 的 `digest<T>` 生成记录。

```p4
digest<source_seen_t>(1, {hdr.ethernet.src_addr, standard_meta.ingress_port});
```

第一个参数是 `receiver`，BMv2 忽略其值。控制器通过 P4Info 查找 Digest ID。

```bash
make inspect LAB=08
```

`make inspect` 会列出类型为 `digest` 的 `source_seen_t`，其 ID 前缀为 `0x17`。在编译生成的 `build/08-digest/p4info.txtpb` 中，`digests` 给出 Digest ID 和记录类型。`type_info.structs` 中的 `source_seen_t` 定义了字段顺序和位宽，依次为 `bit<48>` 的 `src_mac` 和 `bit<9>` 的 `ingress_port`。controller 按这个顺序解码 `DigestList.data` 中的 `P4Data`。

`DigestEntry` 配置交换机如何上报。实验把 `max_list_size` 设为 1，`max_timeout_ns` 设为 0，便于观察单条上报。`ack_timeout_ns` 是未确认记录的去重缓存期限，本章设为 120 秒。

`DigestListAck` 使用与上报相同的 `digest_id` 和 `list_id`，服务器收到后清除该列表的去重缓存。Digest 按尽力而为发送。确认后收到的新列表由第三次 ping 触发。
