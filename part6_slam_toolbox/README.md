# SLAM part 6: slam_toolbox in ROS 2

The same recordings as in the other parts, but now the big package draws the map. No robot needed: `play.py` plays a recording as `/clock`, `/scan` and the transform `odom -> base_link`.

## Start

```bash
docker build -t slam_ros .
docker run -it --rm --name slam -v $PWD:/work slam_ros
```

Inside (terminal 1):

```bash
bash get_settings.sh      # copies the settings file of the package and changes 4 lines
ros2 launch slam_toolbox online_async_launch.py slam_params_file:=/work/settings.yaml
```

Terminal 2, `docker exec -it slam bash`:

```bash
python3 play.py hallway.npz            # or drive.npz, hallway_cupboards.npz, round_hallway.npz, round_hallway2.npz
python3 play.py hallway.npz 4          # 4 times faster
ros2 run nav2_map_server map_saver_cli -f my_map
```

Start the launch command again before you play another recording.

| File | What it does |
|---|---|
| `Dockerfile` | ROS 2 Jazzy, slam_toolbox, map saver, tf2_tools |
| `get_settings.sh` | `base_frame: base_link`, `max_laser_range: 2.5`, `minimum_time_interval: 0.0`, `map_update_interval: 1.0` |
| `play.py` | plays a recording as if it was a real robot |

## What I measured (wrong at the end)

| Recording | default 0.5 | `distance_variance_penalty: 0.05` |
|---|---|---|
| `hallway.npz` | 121 cm | 7 cm |
| `drive.npz` | 3.0 cm | 4.7 cm |
| `hallway_cupboards.npz` | 17 cm | 20 cm |
| `round_hallway.npz` | 3 cm | 18 cm |

The package takes points away from places that are far from what the wheels say: `1 - 0.2 * distance² / penalty²`, but never more than `minimum_distance_penalty`. Five centimeters away costs 0.2 % with 0.5, and 20 % with 0.05.

`minimum_travel_distance: 0.1` (more scans) made the empty hallway much worse: 289 cm.

## What you see, and where to look

| What you see | Where to look |
|---|---|
| `Failed to compute odom pose`, no map | `base_frame` is not the name of your robot frame |
| `Message Filter dropping message: frame 'lidar' ...`, no map | the frame of the scan is not in the TF tree (the message talks about the time, but it was the name) |
| the hallway is too short | `distance_variance_penalty` smaller |
| the straight walls bend | `distance_variance_penalty` bigger |
| everything is there two times | loop not found: `loop_search_maximum_distance`, `loop_match_minimum_response_fine` |
| the map suddenly breaks | a wrong loop: be more strict |

Code: MIT, see `LICENSE`. slam_toolbox has its own license.
