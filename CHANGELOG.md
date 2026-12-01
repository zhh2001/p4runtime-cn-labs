# 更新日志

## v1.2.0

- 新增[实验 08：Digest 事件上报](labs/08-digest/README.md)。通过三次 `ping` 观察 `DigestList` 的首次上报、确认前去重，以及发送 `DigestListAck` 后的再次上报。
- 修正 `make inspect` 对 P4Info 中 Register 和 Digest 对象 ID 前缀的识别。
- 更新首页、学习路线和分享图，将实测工具版本集中到[兼容性说明](docs/compatibility.md)。

## v1.1.0

- 实验 02~07 改用 P4Net 1.12.0 启动拓扑和 BMv2，移除 Mininet 依赖。Shell 和 Python controller 继续负责安装各章的 pipeline。
- `make setup` 会为 P4Net 创建独立的 `.venv-p4net`。升级后先运行 `make setup`，再用 `sudo make run LAB=02` 启动实验，或用 `sudo make stop` 停止本仓库的实验。具体步骤见[环境准备](docs/setup.md)。
- 逐章核对七个实验的命令和输出，修正 Shell 查询示例、组播抓包示例和 BMv2 接管说明。
- GitHub Actions 增加 P4Net 拓扑定义检查。

验证环境为 WSL2 上的 Ubuntu 24.04，使用 P4Net 1.12.0、BMv2 1.15.0、P4 compiler 1.2.5.10 和 Python 3.12。

## v1.0.0

首版包含七个实验，从 Pipeline 与 P4Info 到 Packet I/O 与控制器仲裁，配套 P4Runtime v1.5 Python 示例、兼容性说明和排错清单。
