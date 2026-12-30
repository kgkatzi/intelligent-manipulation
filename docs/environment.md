# Development environment

## Host (measured 2026-12-30)

| Item | Value |
|---|---|
| OS | Ubuntu 22.04.5 LTS, kernel 6.8.0-149 |
| CPU | AMD Ryzen 5 5500U, 12 threads |
| Memory | 14 GiB RAM, 7.4 GiB swap |
| GPU | AMD Lucienne (amdgpu), X11 session |
| Docker | Engine 29.10.2, Compose v5.8.1 |

## Container

ROS 2 Jazzy, Gazebo Harmonic, franka_ros2 v3.6.2. Third-party sources are
pinned in `docker/dependencies.repos`. apt packages are not pinned.

## Phase 0 measurements

| Metric | How to measure | Value |
|---|---|---|
| Image size | `docker images manip-dev` | not recorded yet |
| Real time factor (GUI) | `gz topic -e -n 1 -t /stats` | not recorded yet |
| Container memory, simulation with GUI | `docker stats --no-stream` | not recorded yet |
| Joint drift over 3 s | simulation smoke test log | not recorded yet |
| Planning time | MoveIt smoke test log | not recorded yet |