#!/usr/bin/env python3
"""Launch and manage one detached tunnel process without third-party packages."""

from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
from pathlib import Path


def read_pid(path: Path) -> int | None:
    try:
        return int(path.read_text(encoding="ascii").strip())
    except (FileNotFoundError, ValueError):
        return None


def is_running(pid: int | None) -> bool:
    if not pid:
        return False
    if os.name == "nt":
        import ctypes

        process_query_limited_information = 0x1000
        still_active = 259
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(process_query_limited_information, False, pid)
        if not handle:
            return False
        try:
            exit_code = ctypes.c_ulong()
            if not kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
                return False
            return exit_code.value == still_active
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except (OSError, PermissionError):
        return False


def start(args: argparse.Namespace) -> int:
    pid_file = Path(args.pid_file).resolve()
    log_file = Path(args.log_file).resolve()
    current = read_pid(pid_file)
    if is_running(current):
        print(json.dumps({"status": "already_running", "pid": current}))
        return 1
    if not args.command:
        raise SystemExit("A command is required after --")

    pid_file.parent.mkdir(parents=True, exist_ok=True)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    log_handle = log_file.open("ab", buffering=0)
    options: dict = {
        "stdin": subprocess.DEVNULL,
        "stdout": log_handle,
        "stderr": subprocess.STDOUT,
        "cwd": args.cwd or None,
    }
    if os.name == "nt":
        options["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
    else:
        options["start_new_session"] = True

    process = subprocess.Popen(args.command, **options)
    pid_file.write_text(str(process.pid), encoding="ascii")
    print(json.dumps({"status": "started", "pid": process.pid, "log": str(log_file)}))
    return 0


def status(args: argparse.Namespace) -> int:
    pid = read_pid(Path(args.pid_file))
    running = is_running(pid)
    print(json.dumps({"status": "running" if running else "stopped", "pid": pid}))
    return 0 if running else 1


def stop(args: argparse.Namespace) -> int:
    pid_file = Path(args.pid_file)
    pid = read_pid(pid_file)
    if not is_running(pid):
        pid_file.unlink(missing_ok=True)
        print(json.dumps({"status": "already_stopped", "pid": pid}))
        return 0
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], check=False, capture_output=True)
    else:
        try:
            os.killpg(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    pid_file.unlink(missing_ok=True)
    print(json.dumps({"status": "stopped", "pid": pid}))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Start, inspect, or stop a detached tunnel process")
    subparsers = parser.add_subparsers(dest="action", required=True)
    for name, handler in (("status", status), ("stop", stop)):
        child = subparsers.add_parser(name)
        child.add_argument("--pid-file", required=True)
        child.set_defaults(func=handler)

    child = subparsers.add_parser("start")
    child.add_argument("--pid-file", required=True)
    child.add_argument("--log-file", required=True)
    child.add_argument("--cwd")
    child.add_argument("command", nargs=argparse.REMAINDER)
    child.set_defaults(func=start)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if getattr(args, "command", None) and args.command[0] == "--":
        args.command = args.command[1:]
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
