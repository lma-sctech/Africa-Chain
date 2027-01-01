#!/bin/bash
# Run from the staging directory as sudo bash setup.sh. Do not pass credentials.
set -euo pipefail
umask 077
test "$EUID" = 0
test "$SUDO_USER" = x
cd /home/x/sc-hub-pilot/vpn-install
base=/opt/sc-hub-runner
acct=sc-hub-runner
snapshot=/root/sc-hub-before-vpn
if [[ ! -d $snapshot ]]; then
  mkdir -m 700 "$snapshot"
  cp -a /etc/ssh/sshd_config /etc/ssh/sshd_config.d /etc/ufw /etc/fail2ban "$snapshot/"
  ufw status verbose > "$snapshot/firewall"
  docker ps -a --format '{{.Names}} {{.Status}}' > "$snapshot/docker"
  docker inspect --format '{{.Name}} {{.HostConfig.RestartPolicy.Name}}' $(docker ps -q) > "$snapshot/policies"
fi
sshd -t
fail2ban-client status
if fail2ban-client status sshd >/dev/null 2>&1; then
  for prop in maxretry findtime bantime; do echo "$prop $(fail2ban-client get sshd "$prop")"; done
fi
ufw status | head -12
ollama=$(ps -C ollama -o cgroup= | sed -n 's/.*docker-\([a-f0-9]\{64\}\).scope.*/\1/p' | head -1)
test -n "$ollama"
docker inspect --format '{{.Name}} {{.HostConfig.RestartPolicy.Name}} {{range .Mounts}}{{.Destination}} {{end}}' "$ollama"
case "$(docker inspect --format '{{.HostConfig.RestartPolicy.Name}}' "$ollama")" in
  always|unless-stopped) ;;
  *) docker update --restart=unless-stopped "$ollama" >/dev/null ;;
esac
if ! command -v tailscale >/dev/null; then
  . /etc/os-release
  test "$VERSION_CODENAME" = resolute
  tmp=$(mktemp -d)
  trap 'rm -f "$tmp/key" "$tmp/list"; rmdir "$tmp"' EXIT
  url=https://pkgs.tailscale.com/stable/ubuntu/resolute
  curl -fsSL "$url.noarmor.gpg" -o "$tmp/key"
  curl -fsSL "$url.tailscale-keyring.list" -o "$tmp/list"
  grep -q 'signed-by=/usr/share/keyrings/tailscale-archive-keyring.gpg' "$tmp/list"
  install -m644 "$tmp/key" /usr/share/keyrings/tailscale-archive-keyring.gpg
  install -m644 "$tmp/list" /etc/apt/sources.list.d/tailscale.list
  DEBIAN_FRONTEND=noninteractive apt-get -qq update
  DEBIAN_FRONTEND=noninteractive apt-get -qq install -y tailscale
fi
systemctl enable --now tailscaled
systemctl is-enabled ssh.socket docker fail2ban tailscaled
if ! id "$acct" >/dev/null 2>&1; then
  useradd --system --user-group --home-dir "$base" --no-create-home --shell /bin/sh "$acct"
fi
test "$(getent passwd "$acct" | cut -d: -f6)" = "$base"
test "$(id -Gn "$acct")" = "$acct"
install -d -m755 -o root -g root "$base"
# The catalogue agent and its dependencies are bundled in the v2 image.
docker image inspect sc-hub-runner:catalogue-v2 >/dev/null
install -d -m755 "$base/.ssh"
ssh-keygen -lf runner.pub
awk 'NR==1 && $1=="ssh-ed25519" {print "restrict,port-forwarding,permitlisten=\"127.0.0.1:18725\" " $1 " " $2}' runner.pub > "$base/.ssh/authorized_keys"
test -s "$base/.ssh/authorized_keys"
chmod 644 "$base/.ssh/authorized_keys"
install -d -o "$acct" -g "$acct" -m700 /var/lib/sc-hub-runner
cfg=/etc/ssh/sshd_config.d/99-sc-hub-runner.conf
cat > "$cfg" <<'CONF'
Match User sc-hub-runner
    ClientAliveInterval 15
    ClientAliveCountMax 3
    AuthenticationMethods publickey
    PasswordAuthentication no
    AllowTcpForwarding remote
    AllowStreamLocalForwarding no
    PermitListen 127.0.0.1:18725
    PermitOpen none
    GatewayPorts no
    AllowAgentForwarding no
    PermitTTY no
    X11Forwarding no
    PermitTunnel no
    PermitUserRC no
    MaxSessions 1
    ForceCommand /usr/bin/flock -n /var/lib/sc-hub-runner/agent.lock /usr/bin/sudo -n /usr/local/sbin/sc-hub-agent
Match all
CONF
chmod 644 "$cfg"
if ! sshd -t; then mv "$cfg" "$snapshot/invalid.conf"; exit 1; fi
sshd -T -C user=sc-hub-runner,host=localhost,addr=127.0.0.1 | grep -E '^(forcecommand|allowtcpforwarding|permitlisten|permittty|authenticationmethods|allowusers) '
bash install-container.sh
tailscale version | head -1
echo 'Preparation complete. Pair devices through the private console.'
