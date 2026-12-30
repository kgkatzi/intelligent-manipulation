#!/usr/bin/env bash
# Builds the project overlay (run inside the container).
set -eo pipefail
cd /ws

colcon build \
  --base-paths src \
  --symlink-install \
  --parallel-workers 2 \
  --cmake-args -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON