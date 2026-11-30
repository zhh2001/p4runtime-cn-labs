# 实验 02：P4Runtime Shell 与 TableEntry

这一章把 controller 与 BMv2 接上，并用 Shell 配好一条双向 IPv4 路径。pipeline 中有两张表：`allow_src` 做 exact match，`route_v4` 做 LPM。

## 拓扑

```text
h1 10.0.1.1 ──(1) s1 (2)── h2 10.0.1.2
                   │
        P4Runtime 127.0.0.1:9559
        device_id 1, CPU port 510
```

BMv2 使用 `--no-p4` 启动。此时 gRPC service 已经可用，但交换机还没有 pipeline，经过端口的报文都会被丢弃。

## 1. 准备 Shell

第一次运行需要联网安装依赖：

```bash
make setup
```

Shell 安装在 `.venv-shell`。本章固定使用 `p4runtime-shell==0.0.6` 及其依赖的 `p4runtime==1.4.1`。

## 2. 启动交换机

打开第一个终端：

```bash
sudo make run LAB=02
```

看到 `p4net>` 后，输入一次 `h1 ping h2 1`，此时应显示 `FAIL`。pipeline 尚未安装。

## 3. 连接 Shell

打开第二个终端：

```bash
make shell LAB=02
```

这条命令会先编译 `main.p4`，然后由 Shell 顺序完成：

1. 打开 gRPC channel 和双向 `StreamChannel`。
2. 发送 `MasterArbitrationUpdate`，使用 election ID `(0, 1)`。
3. 以 `VERIFY_AND_COMMIT` 安装 P4Info 与 BMv2 JSON。
4. 调用 `GetForwardingPipelineConfig` 把 P4Info 读回来。

进入 `P4Runtime sh >>>` 后依次输入：

```python
APIVersion()
p4info.pkg_info
tables()
actions()
```

`APIVersion()` 查询 BMv2 的 `Capabilities` RPC。本文验证的 BMv2 返回 `1.3.0`。`p4info.pkg_info` 显示程序的名称和版本。`tables()` 和 `actions()` 列出从服务器读回的 P4Info 中的表名和动作名。

Shell 使用 v1.4.1 bindings，查询服务器的 API 版本。v1.5.0 在 `CapabilitiesRequest` 中增加了 `device_id`。[实验 03](../03-python-client/README.md)会用 v1.5.0 bindings 显式填写 `device_id=1`。

## 4. 写入 exact 表项

`allow_src` 默认丢包。先允许两个实验主机的源地址：

```python
allow_h1 = table_entry["allow_src"](action="permit")
allow_h1.match["src_addr"] = "10.0.1.1"
allow_h1.insert()

allow_h2 = table_entry["allow_src"](action="permit")
allow_h2.match["src_addr"] = "10.0.1.2"
allow_h2.insert()
```

exact match 必须给出完整字段值。这里没有 priority，因为相同 key 不会同时匹配多条 exact entry。

## 5. 写入 LPM 表项

再为两个方向各写一条 `/32` 路由：

```python
route_to_h1 = table_entry["route_v4"](action="rewrite_and_forward")
route_to_h1.match["dst_addr"] = "10.0.1.1/32"
route_to_h1.action["src_mac"] = "00:aa:00:00:00:01"
route_to_h1.action["dst_mac"] = "00:00:00:00:01:01"
route_to_h1.action["port"] = "1"
route_to_h1.insert()

route_to_h2 = table_entry["route_v4"](action="rewrite_and_forward")
route_to_h2.match["dst_addr"] = "10.0.1.2/32"
route_to_h2.action["src_mac"] = "00:aa:00:00:00:02"
route_to_h2.action["dst_mac"] = "00:00:00:00:01:02"
route_to_h2.action["port"] = "2"
route_to_h2.insert()
```

回到 P4Net 终端验证：

```text
p4net> h1 ping h2 3
```

P4Net 应显示 `3 sent, 3 received, 0% loss`。如果没有收到回复，检查请求和回包方向的 `allow_src` 与 `route_v4` 表项。

`route_v4` 按最长前缀匹配。发往 h2 的包同时匹配 `10.0.1.0/24` 和 `10.0.1.2/32` 时，优先命中 `/32`。本章的 EXACT 和 LPM 表项将 `priority` 留为 0。匹配键含 `TERNARY`、`RANGE` 或 `OPTIONAL` 的表要求非零优先级。

## 6. Read 与 default entry

只给出 table ID，将匹配字段留空，便可读取该表的所有普通表项。

```python
table_entry["allow_src"].read(lambda entry: print(entry))
table_entry["route_v4"].read(lambda entry: print(entry))
```

读取默认表项时，设置 `is_default=True`。

```python
default_route = table_entry["route_v4"](is_default=True)
default_route.read(lambda entry: print(entry))
```

读回的默认表项匹配键为空，action 为 `drop`。普通表项支持 `INSERT`、`MODIFY` 和 `DELETE`。本表的默认 action 可通过 `MODIFY` 更新。

打印结果中的 IP、MAC 和端口使用 Protobuf `bytes`。输入下列命令可查看 Shell 是否启用 canonical bytestring 编码。

```python
global_options["canonical_bytestrings"]
```

值应为 `True`。Shell 会把输入的字符串解析为整数，并为无符号值生成最短的非空字节序列。

## 7. MODIFY 与 DELETE

把去往 h2 的端口临时改成 1：

```python
route_to_h2.action["port"] = "1"
route_to_h2.modify()
```

此时 h1 的 ping 会失败。恢复端口后再次 `MODIFY`：

```python
route_to_h2.action["port"] = "2"
route_to_h2.modify()
```

也可以删除再插回同一个对象：

```python
route_to_h2.delete()
route_to_h2.insert()
```

此时再执行一次 `route_to_h2.insert()`，Shell 会显示 `ALREADY_EXISTS`。

## 8. 退出与清理

在 Shell 中输入 `exit`，再回到 P4Net 终端输入 `exit`。终端不可用时可执行：

```bash
sudo make stop
```

BMv2 日志保存在 `build/logs/s1.log`，属于本地运行产物，不会提交。停止拓扑后 forwarding state 也随 BMv2 进程消失，下次实验会从空状态开始。
