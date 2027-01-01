# A robot draws its own map (SLAM from zero)

A small round robot wakes up in a flat it has never seen. It has wheels and a laser. It drives around, draws the map and finds its own place in it. Plain Python, no ROS, about 250 lines.

![Left the real flat, right what the robot knows](media/map.gif)

## The series
| Part | Folder | What it explains |
|---|---|---|
| 1 | this folder | the big picture: laser, map, wheels, matching, exploring |
| 2 | [`part2_draw_the_map`](part2_draw_the_map) | the map from an empty file, six broken maps, three puzzles |
| 3 | [`part3_find_me`](part3_find_me) | where am I on my own map? Scan matching, and the hallway where it gets lost |
| 4 | [`part4_mix`](part4_mix) | how sure is the laser, in every direction? Laser and wheels mixed by a Kalman filter |
| 5 | [`part5_loop`](part5_loop) | "I know this place!" Loop closure: the robot repairs its whole map, backwards |
| 6 | [`part6_slam_toolbox`](part6_slam_toolbox) | the same recordings in ROS 2: slam_toolbox, its settings, two errors, and one number that repairs the hallway |

## Start
```bash
pip install mujoco numpy pillow
python house.py              # writes house.xml: the flat and the robot
python main.py               # map with wheels + laser -> map.png
python main.py --no-match    # only the wheels: look what happens to map.png
```

`main.py` should print something like this:
```
finished after 64 s
the robot believes: x 3.30  y -1.21
the truth:          x 3.33  y -1.25   error 4 cm
```

## The files
| File | What it does |
|---|---|
| `house.py` | the flat: change walls and furniture here |
| `robot.py` | the robot in MuJoCo: driving, counting the wheels, 180 laser beams |
| `slam.py` | the map made of squares, and `match`: where does the new scan fit best? |
| `explore.py` | where to go next: the nearest edge between "free" and "unknown" |
| `main.py` | the loop: guess (wheels), correct (laser), draw |

## What I measured (simulation)
| Test | Wrong at the end |
|---|---|
| wheels + laser, 6 runs | 4, 4, 11, 4, 4, 4 cm |
| the same 6 drives, map drawn only with the wheels | 2.0 to 4.2 m |
| perfect wheels, no laser correction (1 run) | 34 cm |
| pushed by 50 cm (2 runs) | 4 cm |
| pushed by 1 m (2 runs) | 1.1 m, the map is broken |
| laser sees only 1 m (2 runs) | 3.6 to 3.9 m, lost |

With `--no-match` the robot also *drives* with its wrong map. It bumps into furniture, the wheels slip, and it gets worse even faster. For the "same drive" line I recorded the good drive and only drew the map in a different way.

## What is missing for a big building
There is no loop closure: the robot never goes back to repair old mistakes. Look at [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox) for that.

Code: see LICENSE. Floor picture: see `licenses/`.
