#!/usr/bin/env bash
set -uo pipefail

readonly MIN_FREE_GB=30
readonly MIN_RAM_KB=12000000
failures=0

check() {
  local description="$1"
  shift
  if "$@" >/dev/null 2>&1; then
    echo "[PASS] ${description}"
  else
    echo "[FAIL] ${description}"
    failures=$((failures + 1))
  fi
}

has_free_space() {
  local free_gb
  free_gb="$(df -BG --output=avail "$1" | tail -n 1 | tr -dc '0-9')"
  [[ "${free_gb}" -ge "${MIN_FREE_GB}" ]]
}

has_enough_ram() {
  [[ "$(awk '/MemTotal/ {print $2}' /proc/meminfo)" -ge "${MIN_RAM_KB}" ]]
}

docker_root="$(docker info --format '{{.DockerRootDir}}' 2>/dev/null)"

check "x86_64 architecture" test "$(uname -m)" = x86_64
check "Docker daemon reachable without sudo" docker info
check "Docker Compose v2 or newer" docker compose version
check "Free space for repository >= ${MIN_FREE_GB} GB" has_free_space "${PWD}"
check "Free space for Docker >= ${MIN_FREE_GB} GB" has_free_space "${docker_root:-/var/lib/docker}"
check "RAM >= 12 GB" has_enough_ram
check "GPU render node present" test -e /dev/dri/renderD128
check "DISPLAY is set" test -n "${DISPLAY:-}"
check "xhost available" command -v xhost

echo "Failures: ${failures}"
[[ "${failures}" -eq 0 ]]