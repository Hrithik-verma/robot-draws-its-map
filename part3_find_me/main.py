"""The robot finds itself on the map that it is drawing:   python main.py drive.npz"""
import sys
import numpy as np
from PIL import Image
from draw_map import SIZE, add_scan, how_sure
from find_me import blur, find_me

name = sys.argv[1] if len(sys.argv) > 1 else "drive.npz"
use_laser = "--only-wheels" not in sys.argv
data = np.load(name)
angles, true = data["angles"], data["true"]

score = np.zeros((SIZE, SIZE))
pose = true[0]                                                   # the map starts where the robot starts
add_scan(score, pose, angles, data["distances"][0], data["hits"][0])
for (go, turn), distances, hits in zip(data["wheels"][1:], data["distances"][1:], data["hits"][1:]):
    x, y, a = pose
    guess = np.array([x + go * np.cos(a + turn / 2), y + go * np.sin(a + turn / 2), a + turn])      # 1. wheels
    pose = find_me(blur(score), guess, angles[hits], distances[hits])[0] if use_laser else guess    # 2. laser
    add_scan(score, pose, angles, distances, hits)                                                  # 3. draw

wrong = np.hypot(pose[0] - true[-1, 0], pose[1] - true[-1, 1])
print(f"at the end: {100 * wrong:.1f} cm wrong")
Image.fromarray((255 * (1 - how_sure(score))).astype(np.uint8).T[::-1]).resize((960, 960), 0).save("map.png")
