#!/usr/bin/env bash
# OpenMontage VPS discovery — READ-ONLY.
# Changes nothing, installs nothing, restarts nothing. Prints no secret values:
# environment variables and .env files are reported by NAME only.
# Run as the user that runs Claude CLI:  bash vps-discovery.sh 2>&1 | tee ~/vps-discovery.txt
set -u
h() { printf '\n===== %s =====\n' "$1"; }
have() { command -v "$1" >/dev/null 2>&1; }

h "1. Host"
uname -srm; (lsb_release -ds 2>/dev/null || grep PRETTY_NAME /etc/os-release)
echo "uptime: $(uptime -p 2>/dev/null)"; echo "timezone: $(cat /etc/timezone 2>/dev/null || timedatectl show -p Timezone --value 2>/dev/null)"
h "2. CPU / RAM / swap"
echo "vCPU: $(nproc)"; grep -m1 'model name' /proc/cpuinfo; free -h
h "3. Disk"
df -hT -x tmpfs -x devtmpfs -x overlay 2>/dev/null
h "4. User and permissions"
id; echo "sudo without password: $(sudo -n true 2>/dev/null && echo yes || echo no)"
echo "in docker group: $(id -nG | grep -qw docker && echo yes || echo no)"
h "5. Claude CLI"
if have claude; then
  echo "path: $(command -v claude)"; claude --version 2>/dev/null
  for f in ~/.claude/.credentials.json ~/.claude.json ~/.claude/settings.json; do [ -e "$f" ] && echo "exists: $f" || echo "missing: $f"; done
  for v in ANTHROPIC_API_KEY CLAUDE_CODE_OAUTH_TOKEN; do [ -n "${!v:-}" ] && echo "$v: set" || echo "$v: not set"; done
else echo "claude: NOT FOUND on PATH"; fi
h "6. Runtimes and media tools"
for c in python3 pip3 node npm npx git ffmpeg ffprobe psql jq uv; do printf '%-8s ' "$c"; if have "$c"; then "$c" --version 2>&1 | head -1; else echo "not found"; fi; done
python3 -c 'import fastapi,uvicorn;print("fastapi+uvicorn importable (system python)")' 2>/dev/null || echo "fastapi not importable in system python"
fc-list 2>/dev/null | wc -l | xargs echo "fonts installed:"
h "7. Docker"
if have docker; then
  docker version --format 'docker server {{.Server.Version}}' 2>/dev/null || echo "docker: no access for this user"
  docker compose version 2>/dev/null
  docker ps -a --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}' 2>/dev/null
  echo; docker network ls 2>/dev/null
  for c in $(docker ps --format '{{.Names}}' 2>/dev/null); do
    echo; echo "--- container: $c"
    docker inspect "$c" --format 'image={{.Config.Image}} restart={{.HostConfig.RestartPolicy.Name}} compose_file={{index .Config.Labels "com.docker.compose.project.config_files"}}' 2>/dev/null
    docker inspect "$c" --format 'networks:{{range $k,$v := .NetworkSettings.Networks}} {{$k}}(gw {{$v.Gateway}}){{end}}' 2>/dev/null
    docker inspect "$c" --format 'mounts:{{range .Mounts}} {{.Source}}->{{.Destination}}{{end}}' 2>/dev/null
    docker inspect "$c" --format 'mem_limit={{.HostConfig.Memory}} cpus={{.HostConfig.NanoCpus}}' 2>/dev/null
    echo "env var NAMES:"; docker inspect "$c" --format '{{range .Config.Env}}{{println .}}{{end}}' 2>/dev/null | cut -d= -f1 | grep -v '^$' | sort | tr '\n' ' '; echo
  done
  docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' 2>/dev/null
else echo "docker: NOT FOUND"; fi
h "8. Databases"
systemctl is-active postgresql 2>/dev/null | xargs echo "host postgresql service:"
docker ps --format '{{.Names}} {{.Image}}' 2>/dev/null | grep -iE 'postgres|mysql|maria|redis|sqlite' || echo "no database containers by image name"
h "9. Listening ports (no process args)"
ss -tlnH 2>/dev/null | awk '{print $4}' | sort -u
h "10. Firewall"
sudo -n ufw status 2>/dev/null || echo "ufw status needs sudo (skipped)"
h "11. Services"
systemctl list-units --type=service --state=running --no-pager --no-legend 2>/dev/null | awk '{print $1}' | grep -vE '^(systemd|dbus|getty|user@)' | head -40
h "12. OpenMontage checkouts"
for d in $(find / -xdev -maxdepth 5 -name AGENT_GUIDE.md -path '*OpenMontage*' 2>/dev/null | xargs -r -n1 dirname); do
  echo "--- $d"; git -C "$d" branch --show-current; git -C "$d" log --oneline -3
  git -C "$d" remote -v | sed -E 's#://[^@/]+@#://***@#' | sort -u
  git -C "$d" status --short | head -20
  [ -d "$d/.venv" ] && echo ".venv: present" || echo ".venv: absent"
  [ -d "$d/remotion-composer/node_modules" ] && echo "remotion node_modules: present" || echo "remotion node_modules: absent"
  [ -d "$d/projects" ] && du -sh "$d/projects" 2>/dev/null
  if [ -f "$d/.env" ]; then echo ".env key NAMES (value set/empty):"; grep -E '^[A-Za-z_][A-Za-z0-9_]*=' "$d/.env" | awk -F= '{print $1 (length($2)>0?"=set":"=empty")}' | tr '\n' ' '; echo; else echo ".env: absent"; fi
done
h "13. Backups and cron"
crontab -l 2>/dev/null | grep -v '^#' | sed -E 's/(token|key|pass)[^ ]*/\1=***/Ig' || echo "no user crontab"
ls /etc/cron.d 2>/dev/null
echo; echo "DONE. Review the output for anything sensitive before pasting it."
