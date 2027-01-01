#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
docker image inspect sc-hub-runner:catalogue-v2 >/dev/null
docker run --rm --network none sc-hub-runner:catalogue-v2 python -c 'import scrapy, agent_v2, metrics; print(scrapy.__version__)'
cfg=/etc/ssh/sshd_config.d/99-sc-hub-runner.conf
backup=/root/sc-hub-before-containers
install -d -m700 "$backup"
if [[ ! -f $backup/original.conf ]]; then
    cp -a "$cfg" "$backup/original.conf"
    if [[ -d /opt/sc-hub-runner/env ]]; then
        tar -C /opt/sc-hub-runner -czf "$backup/env.tar.gz" env
    fi
fi
bash links.sh
install -o root -g root -m755 launch.sh /usr/local/sbin/sc-hub-agent
rule=/etc/sudoers.d/sc-hub-agent
echo 'sc-hub-runner ALL=(root) NOPASSWD: /usr/local/sbin/sc-hub-agent ""' > "$backup/runner.rule"
visudo -cf "$backup/runner.rule"
install -o root -g root -m440 "$backup/runner.rule" "$rule"
grep -q '^    ForceCommand .*agent' "$cfg"
sed -i 's|^    ForceCommand .*|    ForceCommand /usr/bin/flock -n /var/lib/sc-hub-runner/agent.lock /usr/bin/sudo -n /usr/local/sbin/sc-hub-agent|' "$cfg"
if ! sshd -t || ! systemctl reload ssh; then
    cp -a "$backup/original.conf" "$cfg"
    exit 1
fi
echo 'Collector configured'
