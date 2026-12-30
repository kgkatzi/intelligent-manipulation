# Architecture

```mermaid
flowchart TD
  CAM[Camera] --> PER[manip_perception]
  PER -->|poses and features| TASK[manip_task]
  TASK --> PLAN[manip_planning]
  TASK --> SERVO[manip_servoing]
  PLAN --> CTRL[ros2_control and manip_control]
  SERVO --> CTRL
  CTRL <--> HW[Gazebo or real FR3]
```

| Package | Responsibility | Introduced in |
|---|---|---|
| manip_bringup | System entry points | Phase 0 |
| manip_description, manip_simulation, manip_kinematics | Model, worlds, kinematics | Phase 1 |
| manip_control | Controllers | Phase 2 |
| manip_planning, manip_task, manip_interfaces | Planning and task execution | Phase 3 |
| manip_perception | Calibration and pose estimation | Phase 4 |
| manip_servoing | IBVS and PBVS | Phase 5 |
| manip_evaluation | Experiments and metrics | Phases 1 to 6 |

Rules: one active command controller at a time, TF2 is the single source of
transforms, and control loops are written in C++.