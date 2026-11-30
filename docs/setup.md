# 环境准备

教程的主环境是 Ubuntu 24.04。P4Net 负责拓扑和 BMv2 `simple_switch_grpc` 的启停，P4 程序由 `p4c-bm2-ss` 编译。

## 需要的工具

确认系统已安装下列命令。

```text
p4c  p4c-bm2-ss  simple_switch_grpc
python3  protoc  make  ip  ping  tcpdump  timeout  mount  unshare  sudo
```

在仓库根目录运行系统工具检查。

```bash
make check-env
```

`make check-env` 会显示命令路径和版本。Ubuntu 上用 `sudo apt install python3-venv` 准备虚拟环境支持。实验 06 还需要通过 `sudo apt install python3-scapy` 为系统 Python 安装 Scapy。

## 推荐版本

本仓库优先验证以下组合：

| 组件 | 版本 |
| --- | --- |
| Ubuntu | 24.04 |
| P4 compiler | 1.2.5.x |
| BMv2 | 1.15.x |
| P4Net | 1.12.0 |
| Python | 3.12 |

遇到编译或运行结果与文档不一致时，记录 `p4c --version` 和 `simple_switch_grpc --version`，并对照该实验的已知限制。

教程以 P4Runtime v1.5.0 规范为依据。各工具的实测版本和功能覆盖见[兼容性说明](compatibility.md)。

## Python 环境为何分开

在仓库根目录准备三个 Python 环境。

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

P4Net 创建网络命名空间和虚拟接口时需要 root 权限。运行 `sudo make run LAB=02`。看到 `Ready` 和 `p4net>` 后，可在另一终端以普通用户身份连接 `127.0.0.1:9559`。实验结束后，在 `p4net>` 输入 `exit`。

一份仓库同时运行一个实验。终端不可用时，用 `sudo make stop` 停止当前仓库的实验。脚本可以用 `sudo make run LAB=02 RUN_ARGS=--no-shell` 跳过交互终端。

如果端口仍被占用、Python 依赖冲突或 RPC 返回权限错误，按[排错清单](troubleshooting.md)逐项检查。
