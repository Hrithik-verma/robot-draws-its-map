"""Drive, notice "I know this place", repair the map:   python main.py round_hallway.npz"""
import sys
import numpy as np
from PIL import Image
from draw_map import SIZE, add_scan, how_sure
from ekf import move
from find_me import blur, find_me
from loop import check, old_place, repair, step_between
from mix import match_doubt, mix

name = sys.argv[1] if len(sys.argv) > 1 else "round_hallway.npz"
strict = float(sys.argv[2]) if len(sys.argv) > 2 else 0.93          # try 0.75, and look at repaired.png
data = np.load(name)
angles, distances, hits, true = data["angles"], data["distances"], data["hits"], data["true"]

# part 4: laser + wheels. New: a diary with all the places
score = np.zeros((SIZE, SIZE))
place, doubt = true[0], np.zeros((3, 3))                            # the map starts where the robot starts
add_scan(score, place, angles, distances[0], hits[0])
places = [place]
for now in range(1, len(distances)):
    go, turn = data["wheels"][now]
    go_doubt, turn_doubt = (0.03 * abs(go) + 0.002) ** 2, (0.05 * abs(turn) + 0.5 * abs(go) + 0.01) ** 2
    place, doubt = move(place, doubt, go, turn, go_doubt, turn_doubt)
    soft, a, d = blur(score), angles[hits[now]], distances[now][hits[now]]
    seen, seen_doubt = match_doubt(soft, find_me(soft, place, a, d)[0], a, d)
    place, doubt = mix(place, doubt, seen, seen_doubt)
    add_scan(score, place, angles, distances[now], hits[now])
    places.append(place)
places = np.array(places)

# one spring for every step: doubt forward (m), left (m), turning (rad)
springs = [(k, k + 1, step_between(places[k], places[k + 1]), np.array([0.006, 0.004, 0.012])) for k in range(len(places) - 1)]
for now in range(0, len(places), 6):
    old = old_place(places, now)
    if old is None:
        continue
    seen, points = check(places, now, old, angles, distances, hits)
    sure = points > strict
    print(f"scan {now}: do I know this place from scan {old}? fit {points:.2f} {'YES' if sure else 'not sure, I say nothing'}")
    if sure:
        springs.append((old, now, step_between(places[old], seen), np.array([0.03, 0.03, 0.01])))
better = repair(places, springs)

for label, path in (("before", places), ("repaired", better)):
    wrong = 100 * np.hypot(*(path - true)[:, :2].T)
    print(f"{label}: {wrong.mean():.1f} cm wrong on average, {wrong[-1]:.1f} cm at the end")
    score = np.zeros((SIZE, SIZE))
    for k in range(len(path)):
        add_scan(score, path[k], angles, distances[k], hits[k])
    Image.fromarray((255 * (1 - how_sure(score))).astype(np.uint8).T[::-1]).resize((960, 960), 0).save(f"{label}.png")
