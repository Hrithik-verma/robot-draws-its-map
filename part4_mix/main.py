"""Laser + wheels, mixed by a Kalman filter:   python main.py hallway.npz"""
import sys
import numpy as np
from PIL import Image
from draw_map import SIZE, add_scan, how_sure
from ekf import move
from find_me import blur, find_me
from mix import match_doubt, mix

name = sys.argv[1] if len(sys.argv) > 1 else "hallway.npz"
data = np.load(name)
angles, true = data["angles"], data["true"]

score = np.zeros((SIZE, SIZE))
place, doubt = true[0], np.zeros((3, 3))                                     # the map starts where the robot starts
add_scan(score, place, angles, data["distances"][0], data["hits"][0])
for (go, turn), distances, hits in zip(data["wheels"][1:], data["distances"][1:], data["hits"][1:]):
    go_doubt = (0.03 * abs(go) + 0.002) ** 2                                 # how wrong can one step be?
    turn_doubt = (0.05 * abs(turn) + 0.5 * abs(go) + 0.01) ** 2
    place, doubt = move(place, doubt, go, turn, go_doubt, turn_doubt)        # 1. wheels
    soft = blur(score)
    best, _ = find_me(soft, place, angles[hits], distances[hits])            # 2. laser
    seen, seen_doubt = match_doubt(soft, best, angles[hits], distances[hits])  # 3. how sure?
    place, doubt = mix(place, doubt, seen, seen_doubt)                       # 4. mix
    add_scan(score, place, angles, distances, hits)                          # 5. draw

far = lambda a, b: np.hypot(*(b - a)[:2])
print(f"really {far(true[0], true[-1]):.2f} m, believes {far(true[0], place):.2f} m, {100 * far(true[-1], place):.1f} cm wrong")
Image.fromarray((255 * (1 - how_sure(score))).astype(np.uint8).T[::-1]).resize((960, 960), 0).save("map.png")
