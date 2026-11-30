# 排错清单

先运行：

```bash
make check-env
```

确认命令路径和版本后，按症状查找对应步骤。

## 编译找不到 include 或 target

确认 `p4c-bm2-ss` 已安装，并可在命令行调用。在仓库根目录重新编译。

```bash
make clean
make build LAB=01
```

实验 06 编译时会出现 action profile default action 的 `unsupported` warning。这是当前 BMv2 backend 的已知提示，编译返回 0 且后续 selector 实验可以运行。

## 连接 127.0.0.1:9559 超时

先确认 P4Net 终端仍在运行。可在 `p4net>` 输入 `switches` 查看 gRPC 地址、设备 ID 和日志路径，也可在另一个终端检查监听端口：

```bash
ss -ltn 'sport = :9559'
```

若端口未监听，查看 `build/logs/s1.log` 中的 BMv2 启动日志。

## 看到 ALREADY_EXISTS 或 PERMISSION_DENIED

`ALREADY_EXISTS` 要结合位置判断：Write 中出现时多半是重复 INSERT。arbitration response 中出现时表示当前 controller 是 backup。

backup 发送 Write 会得到 `PERMISSION_DENIED`。检查 election ID、role 和 primary 的 StreamChannel 是否仍在线。

## pipeline 配置失败

P4Info 和 device config 应来自同一次编译。停止当前拓扑后可重新生成产物。

```bash
make clean
make build LAB=03
```

如果 `device_id`、gRPC 地址或端口不是默认值，拓扑和 controller 两边要一起修改。

## Python 报 Protobuf descriptor 错误

Python controller 使用 `.venv` 中的解释器。用下面的命令重新安装固定版本的依赖。

```bash
make python-env
```

主环境固定 `p4runtime==1.5.0` 和 `protobuf==3.20.3`。P4Net、Shell 和 Python controller 各有独立的环境。

## ping 不通，但 RPC 没报错

按顺序看三件事：

1. 主机是否有实验要求的静态 ARP，可在 P4Net 中运行 `h1 cmd ip neigh` 检查。
2. controller 是否已经写完表项。实验 07 还要确认负责转发的 controller 仍为 primary。
3. `build/logs/s1.log` 是否有 parser、端口或 P4Runtime 错误。

实验 05 还要看 meter 配置，实验 06 要读 counter 判断 selector 选了哪个 port，实验 07 则只有 primary 会收到 PacketIn。

## batch 只返回 UNKNOWN

`UNKNOWN` 是 Write batch 的顶层状态，不代表每个 update 都是同一种错误。使用实验 04 的错误解析查看 `google.rpc.Status.details`。

较大的 batch 可能因错误详情超出 gRPC metadata 上限而返回 `RESOURCE_EXHAUSTED`。可先缩小 batch，或按规范附录调整客户端的 `grpc.max_metadata_size`。

## 退出后端口仍被占用

先在 P4Net 终端输入 `exit`。终端不可用时，在本仓库根目录执行：

```bash
sudo make stop
```

用 `sudo ss -ltnp 'sport = :9559'` 查看监听进程。`make stop` 只处理本仓库启动的实验。
