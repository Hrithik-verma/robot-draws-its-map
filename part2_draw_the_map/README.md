# SLAM part 2: draw the map

The laser says "something is 1.66 m away, 40 degrees to the left". This code turns 214 such scans into a map. Only numpy, 30 lines, explained line by line in the video. The position of the robot is given here. Finding it is part 3.

```bash
pip install numpy pillow
python main.py drive.npz        # the whole drive -> map.png
python main.py drive.npz 1      # only the first scan
```

| File | What it does |
|---|---|
| `draw_map.py` | beam -> point -> square -> vote |
| `main.py` | reads a recording and saves `map.png`. `MOUNT` = where the laser sits on the robot |
| `drive.npz` | one drive in MuJoCo: `poses`, `angles`, `distances`, `hits` |
| `puzzle1.npz` `puzzle2.npz` `puzzle3.npz` | another flat, each with one hidden fault |

## My map looks broken. Where do I look?

First draw one scan, standing still. Then drive straight. Then turn on the spot.

| What you see | Cause | Measured: wall squares more than 10 cm wrong |
|---|---|---|
| one scan is fine, all together are turned and double | the laser is turned (6 degrees) | 21 % |
| not turned, but thick walls | the laser does not sit in the middle (10 cm) | 8 % |
| one scan is a room in a mirror, all together are soup | the beams are counted the wrong way | 86 % |
| good when it drives straight, a broom when it turns | the position is 0.3 s older than the scan | 31 % |
| thin curves in empty rooms | "no hit" is drawn as a wall | 1 % |
| dots everywhere | no free votes (5 % of the beams are nonsense) | 41 % |
| everything right | | 0 % |

## The puzzles

`python main.py puzzle1.npz`, find the fault, repair it. What does the flat really look like?

<details><summary>Answers</summary>

1. The beams are counted the wrong way. Repair: `look = a + ma - angle` in `draw_map.py`.
2. The position is 0.2 seconds older than the scan. The scans are 0.3 seconds apart, so the right position is about two thirds of the way to the next one. Try `new = old + 2 / 3 * (next - old)`, and be careful with the angle: take the short way around.
3. The laser is turned by 8 degrees. Repair: `MOUNT = (0, 0, np.radians(8))`.

</details>

Code: MIT, see `../LICENSE`.
