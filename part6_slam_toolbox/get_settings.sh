#!/bin/bash
# takes the settings file of the package and changes the lines that must fit to our robot
cp /opt/ros/jazzy/share/slam_toolbox/config/mapper_params_online_async.yaml settings.yaml
sed -i 's/base_frame: .*/base_frame: base_link/; s/max_laser_range: .*/max_laser_range: 2.5/; s/minimum_time_interval: .*/minimum_time_interval: 0.0/; s/map_update_interval: .*/map_update_interval: 1.0/' settings.yaml
