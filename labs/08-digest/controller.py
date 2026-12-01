#!/usr/bin/env python3

from __future__ import annotations

import argparse
import queue
import sys
from pathlib import Path

import grpc
from p4.v1 import p4runtime_pb2

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from p4rt import P4ObjectNotFound, P4RuntimeClient, entity_update, parse_election_id


ACK_TIMEOUT_SECONDS = 120
PROBE_COMMAND = "h1 ping h2 1"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Digest 上报与确认实验")
    parser.add_argument("--grpc-addr", default="127.0.0.1:9559")
    parser.add_argument("--device-id", type=int, default=1)
    parser.add_argument("--election-id", type=parse_election_id, default=(0, 1))
    parser.add_argument("--p4info", type=Path, required=True)
    parser.add_argument("--device-config", type=Path, required=True)
    return parser.parse_args()


def enable_digest(client: P4RuntimeClient, digest_id: int) -> None:
    query = p4runtime_pb2.Entity()
    query.digest_entry.digest_id = digest_id

    configured = p4runtime_pb2.Entity()
    configured.CopyFrom(query)
    config = configured.digest_entry.config
    config.max_timeout_ns = 0
    config.max_list_size = 1
    config.ack_timeout_ns = ACK_TIMEOUT_SECONDS * 1_000_000_000
    client.write([entity_update(p4runtime_pb2.Update.INSERT, configured)])

    if list(client.read([query])) != [configured]:
        raise RuntimeError("读回的 DigestEntry 与写入的配置不一致")
    print(f"DigestEntry 已启用并读回，确认超时为 {ACK_TIMEOUT_SECONDS} 秒。", flush=True)


def receive_digest(
    client: P4RuntimeClient, digest_id: int, timeout: float = ACK_TIMEOUT_SECONDS
) -> p4runtime_pb2.DigestList:
    response = client.receive_stream(timeout=timeout)
    if response.HasField("error"):
        raise RuntimeError(f"StreamError：{response.error.message}")
    if not response.HasField("digest") or response.digest.digest_id != digest_id:
        raise RuntimeError("收到意外的 StreamChannel 消息")
    return response.digest


def print_digest(report: p4runtime_pb2.DigestList) -> None:
    if len(report.data) != 1 or len(report.data[0].struct.members) != 2:
        raise ValueError("DigestList 应包含一条由源 MAC 和入端口组成的记录")
    mac_field, port_field = report.data[0].struct.members
    mac = mac_field.bitstring
    port_bytes = port_field.bitstring
    port = int.from_bytes(port_bytes, "big")
    if not 1 <= len(mac) <= 6 or not 1 <= len(port_bytes) <= 2 or port >= 512:
        raise ValueError("Digest 记录的源 MAC 或入端口编码无效")
    mac_text = mac.rjust(6, b"\x00").hex(":")
    print(
        f"DigestList：list_id={report.list_id}, "
        f"src_mac={mac_text}, ingress_port={port}",
        flush=True,
    )


def acknowledge(client: P4RuntimeClient, report: p4runtime_pb2.DigestList) -> None:
    request = p4runtime_pb2.StreamMessageRequest()
    request.digest_ack.digest_id = report.digest_id
    request.digest_ack.list_id = report.list_id
    client.send_stream(request)
    print(f"已发送 DigestListAck：list_id={report.list_id}", flush=True)


def run_demo(client: P4RuntimeClient, digest_id: int) -> None:
    print(f"请在 P4Net 输入 {PROBE_COMMAND}。", flush=True)
    first = receive_digest(client, digest_id)
    print_digest(first)

    input(f"请再次输入 {PROBE_COMMAND}，完成后在这里按回车检查重复上报。")
    try:
        receive_digest(client, digest_id, timeout=1)
    except queue.Empty:
        print("确认前未收到重复的 DigestList。", flush=True)
    else:
        raise RuntimeError("确认前收到了重复上报，请重新开始并在确认超时前完成两次 ping")

    acknowledge(client, first)
    print(f"请在 P4Net 再次输入 {PROBE_COMMAND}。", flush=True)
    next_report = receive_digest(client, digest_id)
    if next_report.data != first.data:
        raise RuntimeError("确认后收到的事件与首次上报不一致")
    print_digest(next_report)
    acknowledge(client, next_report)
    input("确认后再次收到了相同事件。按回车退出 controller。")


def main() -> int:
    args = parse_args()
    try:
        with P4RuntimeClient(
            args.grpc_addr,
            device_id=args.device_id,
            election_id=args.election_id,
        ) as client:
            index = client.set_pipeline(args.p4info, args.device_config)
            digest_id = index.resolve("digest", "source_seen_t").id
            enable_digest(client, digest_id)
            run_demo(client, digest_id)
    except KeyboardInterrupt:
        print("\ncontroller 已退出")
    except queue.Empty:
        print(f"等待 DigestList 超时。请确认已执行 {PROBE_COMMAND}。", file=sys.stderr)
        return 1
    except grpc.RpcError as error:
        print(f"gRPC 失败：{error.code().name}: {error.details()}", file=sys.stderr)
        return 1
    except (EOFError, OSError, P4ObjectNotFound, RuntimeError, ValueError) as error:
        print(f"实验失败：{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
