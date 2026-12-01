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

`make check-env` 会显示命令路径和版本。遇到编译或运行结果与文档不一致时，可以用这份输出对照[兼容性说明](compatibility.md)。该页列出了教程采用的协议规范、实测工具版本和功能覆盖。

Ubuntu 上用 `sudo apt install python3-venv` 准备虚拟环境支持。实验 06 还需要通过 `sudo apt install python3-scapy` 为系统 Python 安装 Scapy。

## Python 环境为何分开

在仓库根目录准备三个 Python 环境。

```bash
make setup
```

| 环境 | 用途 | 依赖文件 |
| --- | --- | --- |
| `.venv-p4net` | 启动拓扑 | [requirements-p4net.txt](../requirements-p4net.txt) |
| `.venv-shell` | 实验 02 的 P4Runtime Shell | [requirements-shell.txt](../requirements-shell.txt) |
| `.venv` | 实验 03~08 的 Python controller | [requirements.txt](../requirements.txt) |

三个环境各自安装所需的 Protobuf 版本。

重复执行 `make setup` 会复用现有 venv。只准备拓扑环境时可运行 `make p4net-env`。

## 关于 sudo

P4Net 创建网络命名空间和虚拟接口时需要 root 权限。运行 `sudo make run LAB=02`。看到 `Ready` 和 `p4net>` 后，可在另一终端以普通用户身份连接 `127.0.0.1:9559`。实验结束后，在 `p4net>` 输入 `exit`。

一份仓库同时运行一个实验。终端不可用时，用 `sudo make stop` 停止当前仓库的实验。脚本可以用 `sudo make run LAB=02 RUN_ARGS=--no-shell` 跳过交互终端。

如果端口仍被占用、Python 依赖冲突或 RPC 返回权限错误，按[排错清单](troubleshooting.md)逐项检查。
