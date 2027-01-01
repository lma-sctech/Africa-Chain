#!/usr/bin/env python3
"""Supervise the dedicated SSH connection from the Compose network."""

import ipaddress
import json
import os
import re
import subprocess
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WAIT = (5, 15, 30, 60, 120)
BLOCK = Path("/state/blocked")
CONFIG = ROOT / ".vpn.local"
HOST = "sc-hub-runner@sc-hub-runner"
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def tailscale():

    status = json.loads(Path("/status/vpn.json").read_text())
    if abs(time.time() - status["timestamp"]) > 45:
        raise ValueError("Expired VPN state")
    return status


def resolve(status, config):
    if status.get("BackendState") != "Running" or not status["Self"].get("Online"):
        return "offline", "unknown"
    if not config or config.get("device") != status["Self"]["ID"]:
        return "unknown", "unknown"
    for peer in (status.get("Peer") or {}).values():
        if (
            peer.get("ID") != config["server"]
            or config["ip"] not in peer["TailscaleIPs"]
        ):
            continue
        if not peer["Online"]:
            return "offline", "unknown"
        direct = peer.get("CurAddr")
        return "online", "direct" if direct else "relay" if peer.get(
            "Active"
        ) and peer.get("Relay") else "unknown"
    return "offline", "unknown"


def classify(text):
    t = text.lower()
    if "host key" in t or "identification has changed" in t:
        return "identity"
    # A local socket refusal occurs before OpenSSH can present a key.
    # Leave any separate authentication errors intact.
    remaining = re.sub(
        r"(?m)^(?:ssh(?:\.exe)?: )?connect to host \S+ port \d+: permission denied\s*$",
        "",
        t,
    )
    if any(
        x in remaining
        for x in (
            "permission denied",
            "authentication",
            "bad permissions",
            "no such identity",
            "load key",
            "signing failed",
        )
    ):
        return "auth"
    if "forwarding failed" in t or "cannot listen" in t:
        return "port"
    if "prohibited" in t or "not allowed" in t:
        return "policy"
    return "network"


def should_block(error):
    # The previous remote listener can outlive its Windows client until sshd
    # expires the session. Retry binding without taking over any other process.
    return error in ("auth", "identity", "policy")


def notify(token, vpn, path, link, error):
    payload = {"version": 1, "vpn": vpn, "path": path, "link": link, "error": error}
    req = urllib.request.Request(
        "http://bridge:8080/api/v1/runner/status",
        json.dumps(payload).encode(),
        {"Content-Type": "application/json", "Authorization": "Bearer " + token},
    )
    try:
        with HTTP.open(req, timeout=3) as response:
            return bool(json.load(response)["online"])
    except (OSError, KeyError, ValueError):
        return None


def launch(config, token):
    addr = ipaddress.ip_address(config["ip"])
    if addr not in ipaddress.ip_network("100.64.0.0/10"):
        raise ValueError("VPN address expected")
    args = [
        "ssh",
        "-F",
        "/dev/null",
        "-i",
        "/tmp/key",
        "-o",
        "UserKnownHostsFile=/run/hosts",
        "-T",
        "-o",
        "BatchMode=yes",
        "-o",
        "StrictHostKeyChecking=yes",
        "-o",
        "IdentitiesOnly=yes",
        "-o",
        "ForwardAgent=no",
        "-o",
        "ExitOnForwardFailure=yes",
        "-o",
        "ConnectTimeout=8",
        "-o",
        "ServerAliveInterval=10",
        "-o",
        "ServerAliveCountMax=3",
        "-o",
        "HostName=" + str(addr),
        "-o",
        "HostKeyAlias=192.168.11.101",
        "-R",
        "127.0.0.1:18725:bridge:8080",
        HOST,
    ]
    proc = subprocess.Popen(
        args,
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        creationflags=FLAGS,
    )
    try:
        proc.stdin.write((token + "\n").encode())
        proc.stdin.flush()
    except BrokenPipeError:
        pass
    return proc


def close(proc):
    if not proc:
        return
    try:
        proc.stdin.close()
        proc.wait(timeout=8)
    except (OSError, subprocess.TimeoutExpired):
        proc.terminate()
        proc.wait(timeout=5)
    proc.stderr.close()


def supervise():
    token = os.environ.pop("RUNNER_TOKEN")
    key = Path("/tmp/key")
    key.write_bytes(Path("/run/key").read_bytes())
    key.chmod(0o600)
    proc = None
    error = ""
    attempt = 0
    deadline = started = 0
    vpn = path = "unknown"
    link = "waiting"
    try:
        while True:
            try:
                config = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
                vpn, path = resolve(tailscale(), config)
            except (KeyError, ValueError, OSError, subprocess.SubprocessError):
                vpn, path = "unknown", "unknown"
                config = {}
            if proc and proc.poll() is not None:
                error = classify(proc.stderr.read().decode(errors="replace"))
                close(proc)
                proc = None
                link = "waiting"
                if should_block(error):
                    BLOCK.write_text(error)
                deadline = time.monotonic() + WAIT[min(attempt, len(WAIT) - 1)]
                attempt += 1
            if BLOCK.exists():
                error = BLOCK.read_text().strip()
                link = "blocked"
            elif vpn != "online":
                close(proc)
                proc = None
                link = "waiting"
                error = "vpn" if config else "config"
            online = notify(token, vpn, path, link, error)
            if online is not None and vpn == "online" and not BLOCK.exists():
                if not proc and time.monotonic() >= deadline:
                    try:
                        proc = launch(config, token)
                        link = "connecting"
                        started = time.monotonic()
                    except (ValueError, OSError, KeyError):
                        BLOCK.write_text("config")
                elif proc and online and time.monotonic() - started > 4:
                    link = "connected"
                    attempt = 0
                    if error in ("vpn", "config", "port", "network", "agent"):
                        error = ""
                elif proc and not online and time.monotonic() - started > 45:
                    close(proc)
                    proc = None
                    link = "waiting"
                    error = "agent"
                    deadline = time.monotonic() + WAIT[min(attempt, len(WAIT) - 1)]
                    attempt += 1
            time.sleep(3)
    finally:
        close(proc)
        notify(token, vpn, path, "stopped", error)
        key.unlink(missing_ok=True)


if __name__ == "__main__":
    import signal
    import sys

    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    supervise()
