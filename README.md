# Intelligent Robotic Manipulation and Visual Servoing

Manipulation system for the Franka Research 3 (7-DOF) on ROS 2 Jazzy and
Gazebo Harmonic: perception, motion planning, control and visual servoing.

**Status:** Phase 0 (environment and foundations). Perception, control and
servoing are not implemented yet.

## Quick start

Requirements: x86_64 Linux, Docker with Compose, X11, 30 GB free disk space.

```bash
./scripts/check_env.sh
./scripts/setup_env.sh
./scripts/dev.sh build
./scripts/dev.sh up
./scripts/dev.sh run ./scripts/build_ws.sh
./scripts/dev.sh run ./scripts/test_ws.sh
./scripts/dev.sh shell
ros2 launch manip_bringup sim.launch.py
```

| Gazebo | MoveIt 2 |
|---|---|
| ![FR3 in Gazebo](docs/images/fr3_gazebo.png) | ![FR3 in RViz](docs/images/fr3_moveit.png) |

## Documentation

- [Architecture](docs/architecture.md)
- [Environment and measurements](docs/environment.md)
- [ADR 0001: Jazzy and FR3](docs/adr/0001-jazzy-fr3.md)

## License

Apache-2.0. Third-party dependencies keep their own licenses.