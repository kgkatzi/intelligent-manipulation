# ADR 0001: ROS 2 Jazzy in Docker and Franka Research 3

Status: accepted

## Context
The host runs Ubuntu 22.04. ROS 2 Humble reaches end of life in May 2027 and
its Gazebo release (Fortress) is at end of life. The Panda (FER) model is no
longer supported by franka_description.

## Decision
Develop in an Ubuntu 24.04 container with ROS 2 Jazzy and Gazebo Harmonic,
using the FR3 model and franka_ros2 pinned to v3.6.2.

## Consequences
- The host stays unchanged and the environment is reproducible in CI.
- GPU access and X11 forwarding have to be configured for the container.
- franka_ros2 changes quickly, so upgrades are deliberate and tested.
- A real robot would also need a real-time kernel and hardware calibration.