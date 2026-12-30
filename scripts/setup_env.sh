#!/usr/bin/env bash
# Writes the host user and group ids consumed by docker-compose.yml.
set -euo pipefail
cd "$(dirname "$0")/.."

cat > .env <<EOF
USER_UID=$(id -u)
USER_GID=$(id -g)
VIDEO_GID=$(getent group video | cut -d: -f3)
RENDER_GID=$(getent group render | cut -d: -f3)
EOF

cat .env