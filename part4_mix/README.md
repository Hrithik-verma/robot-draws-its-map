# SLAM part 4: laser and wheels, mixed by a Kalman filter

In part 3 the robot got lost in an empty hallway, because the laser sees the same everywhere. Now it also asks: how sure is the laser, in every direction? And then it mixes the laser with the wheels. Only numpy, explained line by line in the video.

```bash
pip install numpy pillow
python main.py hallway.npz             # the empty hallway -> map.png
python main.py drive.npz               # the flat
python main.py hallway_cupboards.npz   # the hallway with six cupboards
```

| File | What it does |
|---|---|
| `mix.py` | `match_doubt`: tries 567 places around the best one and makes a 3 x 3 doubt table. `mix`: the Kalman step |
| `ekf.py` | `move`: the wheels move the robot and make the doubt bigger (from my [EKF series](https://github.com/Hrithik-verma/extended-kalman-filter-from-zero)) |
| `find_me.py`, `draw_map.py` | part 3 and part 2 |
| `main.py` | move, find_me, match_doubt, mix, draw |
| `*.npz` | recordings from MuJoCo |

## What it prints, and what the others do

| Recording | laser + wheels | laser alone (part 3) | wheels alone |
|---|---|---|---|
| `hallway.npz` | 3.1 cm wrong | 786 cm | 330 cm |
| `drive.npz` | 2.4 cm | 3.4 cm | 303 cm |
| `hallway_cupboards.npz` | 7.5 cm | 3.5 cm | |

On four fresh drives in the empty hallway the mix was 30, 23, 8 and 8 cm wrong, and the laser alone 5.5 to 7.7 m. Where the laser sees enough, the mix is not always better.

**Known limit:** the filter is too sure. It never believes it is more than 4 cm wrong, but it was up to 30 cm wrong. It compares the scan with its own map, and it can't see the old mistakes in that map. That needs loop closure, part 5.

## What you see, and where to look

| What you see | Where to look |
|---|---|
| the hallway is too short | the laser is trusted too much, or its doubt is the same in every direction |
| the hallway is a banana | the wheels are trusted too much |
| it jumps with every scan | the laser doubt is too small |

Code: MIT, see `LICENSE`.
