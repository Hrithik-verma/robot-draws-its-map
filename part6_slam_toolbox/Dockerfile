FROM ros:jazzy-ros-base
RUN apt-get update && apt-get install -y --no-install-recommends \
      ros-jazzy-slam-toolbox ros-jazzy-nav2-map-server ros-jazzy-tf2-tools ros-jazzy-rmw-cyclonedds-cpp python3-numpy \
    && rm -rf /var/lib/apt/lists/*
ENV RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
RUN echo "source /opt/ros/jazzy/setup.bash" >> /root/.bashrc
WORKDIR /work
