"""Pin the verified LAN server's Tailscale address. No SSH fallback at runtime."""

import ipaddress
import json
import sys
from pathlib import Path
from tunnel import CONFIG

lan = "192.168.11.101"
ssh = Path("/config")
cfg = ssh / "config"
start = "# BEGIN SC-HUB VPN"
end = "# END SC-HUB VPN"


def alias(name, addr, user, key):
    return f"""Host {name}
  HostName {addr}
  HostKeyAlias {lan}
  User {user}
  IdentityFile ~/.ssh/{key}
  IdentitiesOnly yes
  ForwardAgent no
  StrictHostKeyChecking yes
  BatchMode yes
  ConnectTimeout 8
"""


def main():
    original = cfg.read_text(encoding="utf-8-sig") if cfg.exists() else ""
    if start in original:
        if original.count(start) != 1 or original.count(end) != 1:
            sys.exit("Verify managed SSH block")
        prefix, rest = original.split(start)
        original = prefix + rest.split(end)[1].lstrip("\n")
    if any(n in original.split() for n in ("sc-hub", "sc-hub-lan", "sc-hub-runner")):
        sys.exit("Existing alias outside managed SSH block")
    block = alias("sc-hub-lan", lan, "x", "id_ed25519")
    if "--lan-only" not in sys.argv:
        state = json.load(sys.stdin)
        if state["BackendState"] != "Running":
            sys.exit("Sign in to Tailscale first")
        ip = state["verified_ip"]
        if ipaddress.ip_address(ip) not in ipaddress.ip_network("100.64.0.0/10"):
            sys.exit("Expected Tailscale IPv4")
        peer = next(
            (
                p
                for p in (state.get("Peer") or {}).values()
                if ip in p["TailscaleIPs"] and p["HostName"] == "sc-hub-server"
            ),
            None,
        )
        if not peer or not peer["Online"]:
            sys.exit("Server not visible in this tailnet")
        block += alias("sc-hub", ip, "x", "id_ed25519")
        block += alias("sc-hub-runner", ip, "sc-hub-runner", "sc_hub_runner")
        CONFIG.write_text(
            json.dumps(dict(server=peer["ID"], device=state["Self"]["ID"], ip=ip))
        )
    cfg.write_text(
        start + "\n" + block + end + "\n\n" + original, encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    main()
