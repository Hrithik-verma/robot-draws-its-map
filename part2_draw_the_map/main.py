"""Draw the map of a recorded drive:   python main.py drive.npz"""
import sys
import numpy as np
from PIL import Image
from draw_map import SIZE, add_scan, how_sure

MOUNT = (0, 0, 0)               # where the laser sits on the robot: forward, left, turned
name = sys.argv[1] if len(sys.argv) > 1 else "drive.npz"
many = int(sys.argv[2]) if len(sys.argv) > 2 else None          # how many scans? nothing = all

data = np.load(name)
score = np.zeros((SIZE, SIZE))
for pose, distances, hits in list(zip(data["poses"], data["distances"], data["hits"]))[:many]:
    add_scan(score, pose, data["angles"], distances, hits, MOUNT)

picture = (255 * (1 - how_sure(score))).astype(np.uint8)        # wall = black, free = white, unknown = gray
Image.fromarray(picture.T[::-1]).resize((960, 960), 0).save("map.png")
print("saved map.png,", (score > 0.5).sum(), "wall squares")
