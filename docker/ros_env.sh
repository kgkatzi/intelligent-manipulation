#!/bin/bash
set -e

source /opt/ros/jazzy/setup.bash
source /opt/underlay/setup.bash

if [[ -f /ws/install/setup.bash ]]; then
  source /ws/install/setup.bash
fi

exec "$@"
