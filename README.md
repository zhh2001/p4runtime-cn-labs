# P4Runtime 中文教程

[![check](https://github.com/zhh2001/p4runtime-cn-labs/actions/workflows/check.yml/badge.svg)](https://github.com/zhh2001/p4runtime-cn-labs/actions/workflows/check.yml)

这套教程通过八个实验讲解 P4Runtime 控制平面。你将编译 P4 程序，在 [P4Net](https://github.com/zhh2001/p4net) 和 BMv2 环境中安装 pipeline、读写表项，并验证 Packet I/O、控制器主备切换和 Digest 上报。

教程面向了解 Ethernet、IPv4 和路由表的读者。第一次接触 P4 可以从实验 01 开始，遇到语法问题可查 [P4 中文语法指南](https://github.com/zhh2001/p4-language-guide-zh)。

## 会做哪些实验

1. 编译一条最小 pipeline，查看 P4Info。
2. 用 P4Runtime Shell 安装 pipeline、读写表项。
3. 用 Python 建立 gRPC session。
4. 处理 Read、Write、batch 和错误详情。
5. 读取 counter，配置 meter。
6. 使用 ActionProfile、ECMP 和 multicast。
7. 收发 PacketIn、PacketOut，并观察两个 controller 之间的 arbitration。
8. 接收 Digest 事件，观察确认前的去重和确认后的再次上报。

## 开始之前

推荐在 Ubuntu 24.04 上运行实验。所需工具和版本见[环境准备](docs/setup.md)。在仓库根目录检查本机工具。

```bash
make check-env
```

从第一个实验开始：

```bash
make build LAB=01
make inspect LAB=01
```

实验正文见 [Pipeline 与 P4Info](labs/01-pipeline/README.md)。本章用普通用户权限编译并查看产物。

进入实验 02 前，先准备 P4Net、P4Runtime Shell 和 Python controller 的环境：

```bash
make setup
```

然后按 [P4Runtime Shell 与 TableEntry](labs/02-table-entry/README.md) 中的双终端步骤启动 P4Net 拓扑、安装 pipeline，并写入第一组转发表项。P4Net 以外部控制器模式启动 BMv2，每个实验通过 Shell 或 Python controller 安装自己的 pipeline。

完成 Shell 实验后，可以在[自己建立 P4Runtime session](labs/03-python-client/README.md)中用 Python bindings 观察 arbitration、Capabilities 和 pipeline RPC 的实际消息流。

接下来的 [Read、Write 与逐项错误](labs/04-write-read/README.md)会直接构造 `TableEntry`，并解释一个 batch 中部分 update 失败时怎样找到真正的错误。

[Counter 与 Meter](labs/05-resources/README.md)把控制面读写和真实流量接起来，比较 direct resource 与独立 extern array 的寻址方式。

[Action Selector 与 Multicast](labs/06-selector-replication/README.md)使用 member/group 配置 ECMP，并通过抓包验证 PRE 的组播复制。

[Packet I/O 与控制器仲裁](labs/07-stream-arbitration/README.md)把 StreamChannel 用起来：转发 PacketIn/PacketOut，并实际观察 primary、backup 和接管过程。

[Digest 事件上报](labs/08-digest/README.md)通过 StreamChannel 接收源 MAC 和入端口记录，并演示如何确认每个列表。

完成实验后，可以用 [v1.5 变更导读](docs/p4runtime-v1.5.md)核对新字段。工具之间的版本边界见[兼容性说明](docs/compatibility.md)，遇到环境或运行问题先查[排错清单](docs/troubleshooting.md)。

## 阅读方式

每章给出运行步骤和可观察的结果。跑通后可以结合表项、计数或 RPC 输出，回读对应的规范章节。

完整顺序放在[学习路线](docs/roadmap.md)，常见名称可查[术语表](docs/glossary.md)。

## 提交前检查

```bash
make check
```

`make check` 重新编译全部 P4 程序，运行 Python 单元测试，检查脚本语法和仓库内 Markdown 链接。GitHub Actions 还会检查 P4Net 拓扑和外部链接。需要 root 权限的拓扑运行验证在本机进行。

## 许可

仓库代码和文字采用 [Apache License 2.0](LICENSE)。引用规范或其他项目时，以[参考资料](docs/references.md)列出的原始来源为准。
