# SLAM part 3: where am I on my own map?

In part 2 somebody told us the position of the robot. Now the robot finds it alone, while it draws the map. Only numpy, explained line by line in the video.

```bash
pip install numpy pillow
python main.py drive.npz                 # a flat -> map.png
python main.py drive.npz --only-wheels   # the same drive without the laser
python main.py hallway.npz               # an empty hallway: it gets lost
python main.py hallway_cupboards.npz     # the same hallway with six cupboards
```

| File | What it does |
|---|---|
| `draw_map.py` | part 2: beam -> point -> square -> vote |
| `find_me.py` | `scan_points`, `blur` (warm, warmer, hot), `fit` (how many dots lie on a wall), `find_me` (1029 tries in three rounds) |
| `main.py` | guess with the wheels, find me with the laser, draw |
| `*.npz` | recordings from MuJoCo: `wheels` (meters, radians per step), `angles`, `distances`, `hits`, and `true` only for the start and the check |

## What it prints

| Recording | Wrong at the end |
|---|---|
| `drive.npz` | 3.4 cm |
| `drive.npz --only-wheels` | 302.7 cm |
| `hallway.npz` | 786 cm |
| `hallway_cupboards.npz` | 3.5 cm |

The recordings here stop at the last laser scan, so their hallway is a few centimeters shorter than in the video (9.64 m, not 9.73 m).

## My robot gets lost. Where do I look?

| What happens | Why | What helps |
|---|---|---|
| it gets lost when it turns | it turns farther than the search reaches (24 cm, 7 degrees) | drive slower, more scans, search wider, use the wheels |
| somebody carried it | the guess is far away | search the whole map |
| it jumps to another room | two places look the same | use the wheels, look for longer |
| the hallway is too short | the laser sees the same everywhere | something to look at, a laser that sees farther, or mix it with the wheels (part 4) |

A good fit does not mean "I am at the right place". In the empty hallway the fit was 97 %.

Code: MIT, see `LICENSE`.
