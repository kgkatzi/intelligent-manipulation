#!/usr/bin/env bash
# Runs static and integration tests (run inside the container, after build_ws.sh).
set -eo pipefail
cd /ws

python3 -m pytest tests -v -p no:cacheprovider

source install/setup.bash
colcon test --base-paths src --packages-select manip_bringup \
  --event-handlers console_direct+
colcon test-result --verbose