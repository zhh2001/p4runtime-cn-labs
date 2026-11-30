# 环境准备

教程的主环境是 Ubuntu 24.04。P4Net 负责拓扑和 BMv2 `simple_switch_grpc` 的启停，P4 程序由 `p4c-bm2-ss` 编译。

## 需要的工具

至少需要下面这些命令：

```text
p4c  p4c-bm2-ss  simple_switch_grpc
python3  protoc  make  ip  ping  tcpdump  timeout  mount  unshare  sudo
```

运行检查：

```bash
make check-env
```

`make check-env` 检查系统工具，并显示本仓库中已安装的 P4Net 版本。Ubuntu 的虚拟环境需要 `python3-venv`，实验 06 发包还需要系统 Python 的 `python3-scapy`。

## 推荐版本

本仓库优先验证以下组合：

| 组件 | 版本 |
| --- | --- |
| Ubuntu | 24.04 |
| P4 compiler | 1.2.5.x |
| BMv2 | 1.15.x |
| P4Net | 1.12.0 |
| Python | 3.12 |

小版本不完全一致通常没有关系。出现行为差异时，先记录 `p4c --version` 和 `simple_switch_grpc --version`，再对照实验中的已知限制。

仓库实际验证过的组合和功能边界见[兼容性说明](compatibility.md)。

## Python 环境为何分开

在仓库根目录准备环境：

```bash
make setup
```

| 环境 | 用途与依赖 |
| --- | --- |
| `.venv-p4net` | 启动拓扑。固定 `p4net==1.12.0`，需要 `protobuf>=5.0`。 |
| `.venv-shell` | 实验 02 的 `p4runtime-shell==0.0.6`，使用 P4Runtime 1.4.1 bindings。 |
| `.venv` | 实验 03~07 的 Python controller，使用 `p4runtime==1.5.0` 和与其生成代码兼容的 `protobuf==3.20.3`。 |

重复执行 `make setup` 会复用现有 venv。只准备拓扑环境时可运行 `make p4net-env`。

## 关于 sudo

P4Net 创建网络命名空间和虚拟接口时需要 root 权限。运行 `sudo make run LAB=02` 启动实验，在 `p4net>` 输入 `exit` 结束。实验的主机和交换机进程在本次运行的命名空间中，另一个终端仍可连接 `127.0.0.1:9559`。

`sudo make stop` 可在另一个终端停止本仓库的实验。一份仓库同时运行一个实验。用于脚本时，可用 `sudo make run LAB=02 RUN_ARGS=--no-shell` 跳过交互终端。

如果端口仍被占用、Python 依赖冲突或 RPC 返回权限错误，按[排错清单](troubleshooting.md)逐项检查。
