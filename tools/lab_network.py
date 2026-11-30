"""Run a P4Net lab and stop only the session started by this checkout."""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import os
import select
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import TextIO


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "build" / "logs"
RUN_DIR = Path("/run/p4runtime-cn-labs")
SESSION = RUN_DIR / f"{hashlib.sha256(os.fsencode(ROOT)).hexdigest()[:20]}.lock"
NETNS_DIR = Path("/run/netns")


def start_time(pid: int) -> str:
    # The process name in /proc/<pid>/stat may contain spaces or parentheses.
    stat = Path(f"/proc/{pid}/stat").read_text()
    return stat.rsplit(")", maxsplit=1)[1].split()[19]


def try_lock(file: TextIO) -> bool:
    try:
        fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    return True


def run(topology: Path, no_shell: bool) -> None:
    RUN_DIR.mkdir(mode=0o700, exist_ok=True)
    with SESSION.open("a+") as file:
        if not try_lock(file):
            raise RuntimeError("本仓库已有实验运行。结束后再启动，或执行 sudo make stop。")
        pid = os.getpid()
        file.seek(0)
        file.truncate()
        file.write(f"{pid} {start_time(pid)}\n")
        file.flush()
        os.set_inheritable(file.fileno(), True)

        # Keep the lab's named namespaces and processes in a private session.
        NETNS_DIR.mkdir(exist_ok=True)
        os.execvp("unshare", [
            "unshare", "--mount", "--pid", "--mount-proc", "--propagation", "private",
            "--kill-child", sys.executable, "-B", __file__, "worker",
            str(topology.resolve()), *(["--no-shell"] if no_shell else []),
        ])


def stopped(_signum: int, _frame: object) -> None:
    raise SystemExit(0)


def worker(topology: Path, no_shell: bool) -> int:
    signal.signal(signal.SIGTERM, stopped)
    subprocess.run(["mount", "-t", "tmpfs", "tmpfs", str(NETNS_DIR)], check=True)

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log = LOG_DIR / "s1.log"
    log.write_text("", encoding="utf-8")
    uid = os.environ.get("SUDO_UID")
    gid = os.environ.get("SUDO_GID")
    if uid is not None and gid is not None:
        for path in (LOG_DIR.parent, LOG_DIR, log):
            if path.stat().st_uid == 0:
                os.chown(path, int(uid), int(gid))

    sys.path.insert(0, str(ROOT))
    from p4net.cli.main import main as p4net_main

    args = [str(topology), "--external-controller", "--log-dir", str(LOG_DIR)]
    if no_shell:
        args.extend(["--no-shell", "-v"])
    return p4net_main(args)


def signal_worker(supervisor_pid: int, supervisor_exit: select.poll) -> bool:
    children = Path(f"/proc/{supervisor_pid}/task/{supervisor_pid}/children")
    try:
        pids = children.read_text().split()
        if len(pids) != 1:
            return False
        worker_pid = int(pids[0])
        fd = os.pidfd_open(worker_pid)
        try:
            if children.read_text().split() != pids or supervisor_exit.poll(0):
                return False
            signal.pidfd_send_signal(fd, signal.SIGTERM)
        finally:
            os.close(fd)
    except (FileNotFoundError, ProcessLookupError):
        return False
    return True


def stop_supervisor(pid: int, started_at: str) -> bool:
    if pid <= 1:
        return False
    try:
        fd = os.pidfd_open(pid)
        try:
            if start_time(pid) != started_at:
                return False
            exited = select.poll()
            exited.register(fd, select.POLLIN)
            if not exited.poll(0) and (not signal_worker(pid, exited) or not exited.poll(5000)):
                # Killing the supervisor also kills the PID namespace's init.
                signal.pidfd_send_signal(fd, signal.SIGKILL)
                if not exited.poll(5000):
                    raise RuntimeError("等待本仓库的实验进程退出超时。")
        finally:
            os.close(fd)
    except (FileNotFoundError, ProcessLookupError):
        return False
    return True


def stop() -> None:
    try:
        file = SESSION.open()
    except FileNotFoundError:
        print("本仓库当前没有运行中的实验。")
        return

    with file:
        deadline = time.monotonic() + 5
        requested = False
        while not try_lock(file):
            if not requested:
                file.seek(0)
                fields = file.read().split()
                if len(fields) == 2 and fields[0].isdigit():
                    requested = stop_supervisor(int(fields[0]), fields[1])
                    if requested:
                        deadline = time.monotonic() + 5
            if time.monotonic() >= deadline:
                raise RuntimeError("等待本仓库的实验释放运行锁超时。")
            time.sleep(0.05)
        print("本仓库的实验已停止。")


def main() -> int:
    parser = argparse.ArgumentParser(description="启动或停止本仓库的 P4Net 实验")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("stop")
    for action in ("run", "worker"):
        command = actions.add_parser(action)
        command.add_argument("topology", type=Path)
        command.add_argument("--no-shell", action="store_true")
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.exit(1, "启动和停止实验需使用 sudo。\n")

    try:
        if args.action == "stop":
            stop()
        elif args.action == "run":
            run(args.topology, args.no_shell)
        else:
            return worker(args.topology, args.no_shell)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
