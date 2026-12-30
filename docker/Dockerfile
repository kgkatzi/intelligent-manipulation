# syntax=docker/dockerfile:1
FROM ros:jazzy-ros-base

ARG USER_UID=1000
ARG USER_GID=1000
# Compiler processes per package. Lower this if the build runs out of memory.
ARG BUILD_JOBS=4

ENV DEBIAN_FRONTEND=noninteractive
SHELL ["/bin/bash", "-eo", "pipefail", "-c"]

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      build-essential \
      git \
      mesa-utils \
      python3-colcon-common-extensions \
      python3-pytest \
      python3-rosdep \
      python3-vcstool \
      python3-yaml \
      ros-jazzy-ament-cmake \
      ros-jazzy-launch-testing-ament-cmake \
      ros-jazzy-ros-gz \
 && rm -rf /var/lib/apt/lists/*

# Third-party sources, pinned to exact commits.
COPY docker/dependencies.repos /tmp/dependencies.repos
RUN mkdir -p /tmp/underlay/src \
 && cd /tmp/underlay \
 && vcs import src --recursive < /tmp/dependencies.repos

# Build only what the Gazebo bringup and the MoveIt config actually need.
RUN cd /tmp/underlay \
 && source /opt/ros/jazzy/setup.bash \
 && targets="franka_gazebo_bringup franka_fr3_moveit_config franka_bringup" \
 && apt-get update \
 && rosdep update --rosdistro jazzy \
 && rosdep install -y --rosdistro jazzy --ignore-src \
     --skip-keys=zed_wrapper \
     -t buildtool -t build -t build_export -t buildtool_export -t exec \
     --from-paths $(colcon list -p --packages-up-to $targets) \
 && MAKEFLAGS="-j${BUILD_JOBS}" colcon build \
      --merge-install \
      --install-base /opt/underlay \
      --executor sequential \
      --packages-up-to $targets \
      --cmake-args -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF -DBUILD_TESTS=OFF \
 && rm -rf /tmp/underlay /var/lib/apt/lists/*

RUN (userdel -r ubuntu 2>/dev/null || true) \
 && groupadd --non-unique --gid "${USER_GID}" dev \
 && useradd --non-unique --create-home --shell /bin/bash \
      --uid "${USER_UID}" --gid "${USER_GID}" dev \
 && echo 'source /opt/ros/jazzy/setup.bash' >> /home/dev/.bashrc \
 && echo 'source /opt/underlay/setup.bash' >> /home/dev/.bashrc \
 && echo '[ -f /ws/install/setup.bash ] && source /ws/install/setup.bash' >> /home/dev/.bashrc

COPY --chmod=755 docker/ros_env.sh /usr/local/bin/ros_env.sh

USER dev
WORKDIR /ws
ENTRYPOINT ["/usr/local/bin/ros_env.sh"]
CMD ["bash"]