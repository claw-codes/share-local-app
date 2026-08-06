#!/usr/bin/env python3
"""Small, dependency-free probes used by the share-local-app skill."""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
import socket
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse


COMMON_PORTS = (80, 3000, 3001, 4173, 5000, 5173, 8000, 8080, 8081, 8888)
URL_PATTERNS = {
    "cloudflare": re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com", re.I),
    "natapp": re.compile(r"https?://[a-z0-9-]+\.(?:natappfree\.cc|mynatapp\.cc)", re.I),
}


def classify_body(status: int | None, body: str, error: str = "") -> str:
    text = f"{body}\n{error}".lower()
    if "error 1033" in text or "cloudflare tunnel error" in text:
        return "cloudflare_connector_offline"
    if "this host" in text and "is not allowed" in text:
        return "dev_server_host_blocked"
    if status == 502 or "bad gateway" in text:
        return "upstream_unreachable"
    if status == 404 and "tunnel" in text and "not found" in text:
        return "tunnel_not_found"
    if "name or service not known" in text or "getaddrinfo failed" in text:
        return "dns_failure"
    if status is not None and 200 <= status < 400:
        return "ok"
    return "http_error" if status is not None else "network_error"


def resolve_host(host: str) -> dict:
    try:
        addresses = sorted({item[4][0] for item in socket.getaddrinfo(host, None)})
    except OSError as exc:
        return {"host": host, "addresses": [], "suspicious": False, "error": str(exc)}

    suspicious = False
    for address in addresses:
        try:
            ip = ipaddress.ip_address(address)
            suspicious |= (
                ip.is_private
                or ip.is_loopback
                or ip.is_link_local
                or ip in ipaddress.ip_network("100.64.0.0/10")
                or ip in ipaddress.ip_network("198.18.0.0/15")
            )
        except ValueError:
            pass
    return {"host": host, "addresses": addresses, "suspicious": suspicious}


def fetch(url: str, timeout: float) -> dict:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "share-local-app-probe/1.0", "Accept": "*/*"},
    )
    status = None
    body = ""
    error = ""
    started = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = response.status
            body = response.read(8192).decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        status = exc.code
        body = exc.read(8192).decode("utf-8", errors="replace")
        error = str(exc)
    except Exception as exc:  # report the exact network failure to the calling agent
        error = str(exc)
    elapsed_ms = round((time.monotonic() - started) * 1000)
    return {
        "url": url,
        "status": status,
        "classification": classify_body(status, body, error),
        "elapsed_ms": elapsed_ms,
        "error": error or None,
        "body_preview": body[:300],
    }


def discover(args: argparse.Namespace) -> int:
    ports = tuple(dict.fromkeys(args.ports or COMMON_PORTS))
    results = []
    for port in ports:
        url = f"http://{args.host}:{port}/"
        result = fetch(url, args.timeout)
        if result["status"] is not None or result["classification"] != "network_error":
            results.append(result)
    print(json.dumps({"candidates": results}, ensure_ascii=False, indent=2))
    return 0 if results else 1


def verify(args: argparse.Namespace) -> int:
    parsed = urlparse(args.url)
    if not parsed.scheme or not parsed.hostname:
        print(json.dumps({"error": "URL must include a scheme and hostname"}))
        return 2

    dns = resolve_host(parsed.hostname)
    attempts = []
    for number in range(1, args.attempts + 1):
        result = fetch(args.url, args.timeout)
        result["attempt"] = number
        attempts.append(result)
        if result["classification"] == "ok":
            break
        if number < args.attempts:
            time.sleep(args.delay)

    path_results = []
    if attempts[-1]["classification"] == "ok":
        for path in args.path:
            path_results.append(fetch(urljoin(args.url.rstrip("/") + "/", path.lstrip("/")), args.timeout))

    output = {
        "dns": dns,
        "attempts": attempts,
        "paths": path_results,
        "verification_scope": "current_machine_only",
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    all_ok = attempts[-1]["classification"] == "ok" and all(
        result["classification"] == "ok" for result in path_results
    )
    return 0 if all_ok else 1


def extract(args: argparse.Namespace) -> int:
    pattern = URL_PATTERNS[args.provider]
    text = Path(args.source).read_text(encoding="utf-8", errors="replace") if args.source else sys.stdin.read()
    matches = list(dict.fromkeys(pattern.findall(text)))
    print(json.dumps({"provider": args.provider, "urls": matches}, indent=2))
    return 0 if matches else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Discover, extract, and verify local-app tunnel URLs")
    subparsers = parser.add_subparsers(dest="command", required=True)

    discover_parser = subparsers.add_parser("discover", help="Probe common localhost HTTP ports")
    discover_parser.add_argument("--host", default="127.0.0.1")
    discover_parser.add_argument("--ports", type=int, nargs="*")
    discover_parser.add_argument("--timeout", type=float, default=1.0)
    discover_parser.set_defaults(func=discover)

    verify_parser = subparsers.add_parser("verify", help="Retry and classify a public HTTP URL")
    verify_parser.add_argument("--url", required=True)
    verify_parser.add_argument("--path", action="append", default=[])
    verify_parser.add_argument("--attempts", type=int, default=12)
    verify_parser.add_argument("--delay", type=float, default=5.0)
    verify_parser.add_argument("--timeout", type=float, default=10.0)
    verify_parser.set_defaults(func=verify)

    extract_parser = subparsers.add_parser("extract", help="Extract a provider URL from a log")
    extract_parser.add_argument("--provider", choices=sorted(URL_PATTERNS), required=True)
    extract_parser.add_argument("--source")
    extract_parser.set_defaults(func=extract)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
