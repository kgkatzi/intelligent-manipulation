#!/usr/bin/env bash
# Development environment helper: build | up | shell | run <cmd...> | down
set -euo pipefail
cd "$(dirname "$0")/.."

case "${1:-}" in
  build)
    docker compose build
    ;;
  up)
    # Allow only the current local user to open windows on the X server.
    if [[ -n "${DISPLAY:-}" ]] && command -v xhost >/dev/null; then
      xhost "+SI:localuser:$(id -un)"
    fi
    docker compose up -d
    ;;
  shell)
    docker compose exec dev ros_env.sh bash
    ;;
  run)
    shift
    docker compose exec -T dev ros_env.sh "$@"
    ;;
  down)
    docker compose down
    ;;
  *)
    echo "Usage: $0 {build|up|shell|run <cmd...>|down}" >&2
    exit 2
    ;;
esac