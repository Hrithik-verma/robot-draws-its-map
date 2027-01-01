# SLAM part 5: "I know this place!"

The robot drives around a round hallway. Small mistakes add up, and at the end the two ends of the map don't meet. Now it keeps a diary with every place and every scan. When it comes back, the laser proves "I was here before", and then all the old places move, until everything fits. Only numpy, explained line by line in the video.

```bash
pip install numpy pillow
python main.py round_hallway.npz         # before.png and repaired.png, takes one to two minutes
python main.py round_hallway.npz 0.75    # not strict enough: wrong loops destroy the map
python main.py round_hallway2.npz        # another drive
```

| File | What it does |
|---|---|
| `loop.py` | `step_between`, `old_place` (near on the map, long ago on the way), `check` (a wide match against the old scans), `stretch` (how much does a spring pull?), `repair` (least squares) |
| `main.py` | part 4, plus the diary, the loops and the repair |
| `mix.py`, `ekf.py`, `find_me.py`, `draw_map.py` | parts 2 to 4 |
| `*.npz` | recordings from MuJoCo |

## The idea, by hand

Four places in a line, every step is measured as 1.10 m, so the end is at 3.30 m. The laser says: from the first to the last it is 3.00 m. Four springs, equally strong, share the 30 cm: 7.5 cm each. So every step becomes 1.025 m, and the loop 3.075 m.

## Measured

| Drive | Before, at the end | Repaired, at the end | On average |
|---|---|---|---|
| `round_hallway.npz` | 64.8 cm | 6.3 cm | 32.5 -> 3.7 cm |
| `round_hallway2.npz` | 98.3 cm | 10.2 cm | 48.0 -> 15.5 cm |
| `round_hallway.npz`, 0.75 | 64.8 cm | 69.3 cm | 32.5 -> 102.4 cm |

**Limit:** the loop says how big the gap is, not where the mistake happened. In the middle of the way, up to 40 cm were left in my tests.

## What you see, and what it is

| What you see | What it is |
|---|---|
| walls and furniture are there two times | the loop was not found: search wider, or be less strict |
| the map was good, and suddenly it is broken | a wrong loop: be more strict |
| only the end gets better | only the last place was moved, not the whole chain |

In slam_toolbox: `loop_search_maximum_distance` (how far it looks) and `loop_match_minimum_response_fine` (how strict it is).

Code: MIT, see `LICENSE`.
