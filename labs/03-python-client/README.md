# 实验 03：自己建立 P4Runtime session

本章用 P4Runtime 的 Python bindings 调用 gRPC stub，建立会话、取得 primary 权限、查询 Capabilities，再安装 pipeline 并读回 P4Info。

## 代码分工

```text
controller.py
    │
    ├── P4RuntimeClient ── channel / StreamChannel / arbitration / RPC
    │
    └── P4InfoIndex ───── full name / alias / ID
```

仓库根目录的 `p4rt` 包提供公用的连接和索引代码。controller 使用 `p4.v1.p4runtime_pb2` 中的类型构造 RPC 请求。

## 1. 准备环境

```bash
make setup
make test
```

Python controller 的依赖安装在 `.venv`。工具版本见[兼容性说明](../../docs/compatibility.md)。

## 2. 启动 BMv2

第一个终端：

```bash
sudo make run LAB=03
```

交换机仍以 `--no-p4` 启动，默认使用 `device_id=1` 和 `127.0.0.1:9559`。

## 3. 运行 controller

第二个终端：

```bash
make controller LAB=03
```

正常输出大致如下，具体对象 ID 由 compiler 生成：

```text
controller 已成为 primary：device_id=1, election_id=(0, 1)
server 声明的 P4Runtime API：1.3.0
已安装并读回 pipeline：p4runtime-cn-labs/03-python-client
P4Info tables：
  0x02......  IngressPipe.route_v4 (alias: route_v4)
```

本章使用 P4Runtime `1.5.0` 的 Python bindings，在 `CapabilitiesRequest` 中填写该版本新增的 `device_id`。本教程验证的 BMv2 会忽略这个字段，返回示例中的服务器 API 版本。`PkgInfo.version` 由 P4 程序声明，表示该 pipeline 的版本。

## 4. Session 是怎样建立的

`P4RuntimeClient.connect()` 依次完成：

1. 建立明文 gRPC channel，等待连接就绪。
2. 启动双向 `StreamChannel`。
3. 发送带有 `device_id=1`、election ID `(0, 1)` 的 `MasterArbitrationUpdate`。
4. 等待 server 回应，只有 `status.code == OK` 才把自己标为 primary。

客户端从队列发送 `StreamChannel` 请求，在单独线程读取响应。实验 07 会复用这条 stream 收发 PacketIn 和 PacketOut。

## 5. 安装并读回 pipeline

`set_pipeline()` 构造 `SetForwardingPipelineConfigRequest`：

- `action` 使用 `VERIFY_AND_COMMIT`。
- `config.p4info` 来自 text-format P4Info。
- `config.p4_device_config` 是 BMv2 JSON 的原始字节。
- 写操作携带当前 primary 的 election ID。

安装成功后，controller 用 `P4INFO_AND_COOKIE` 调用 `GetForwardingPipelineConfig`，读回服务器保存的 P4Info，再用读回的结果建立索引。

拿到 `index` 后，可以用全名、别名或 ID 查找同一张表。

```python
route = index.table("route_v4")
assert index.table("IngressPipe.route_v4") == route
assert index.table(route.id) == route
```

运行结束时 context manager 会关闭 stream 和 channel。回到 P4Net 终端输入 `exit`。终端不可用时使用 `sudo make stop`。
