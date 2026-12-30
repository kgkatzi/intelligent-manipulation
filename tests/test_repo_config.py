"""Static checks that protect the reproducibility of the development environment."""

import os
from pathlib import Path
import re

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
FRANKA_ROS2_COMMIT = 'e3dc9aca67ec0a8e0150bebe20ad6cbcf98fe50c'


def load_yaml(relative_path):
    return yaml.safe_load((ROOT / relative_path).read_text())


def test_dependencies_are_pinned_to_commits():
    repositories = load_yaml('docker/dependencies.repos')['repositories']
    unpinned = [name for name, repo in repositories.items()
                if not re.fullmatch(r'[0-9a-f]{40}', repo['version'])]
    assert unpinned == []


def test_franka_ros2_pin():
    repositories = load_yaml('docker/dependencies.repos')['repositories']
    assert repositories['franka_ros2']['version'] == FRANKA_ROS2_COMMIT


def test_compose_exposes_gpu_without_privileged_mode():
    service = load_yaml('docker-compose.yml')['services']['dev']
    assert '/dev/dri:/dev/dri' in service['devices']
    assert not service.get('privileged', False)


@pytest.mark.parametrize('script', ['check_env.sh', 'setup_env.sh', 'dev.sh',
                                    'build_ws.sh', 'test_ws.sh'])
def test_scripts_are_executable(script):
    assert os.access(ROOT / 'scripts' / script, os.X_OK)