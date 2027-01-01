"""Where am I on this map? Hold the scan against the map, and try. Only numpy."""
import numpy as np
from draw_map import CELL, SIZE


def scan_points(pose, angles, distances):
    x, y, a = pose
    return x + distances * np.cos(a + angles), y + distances * np.sin(a + angles)


def blur(score):
    walls = np.clip(score, 0, 2) / 2
    for _ in range(2):
        p = np.pad(walls, 1)
        around = np.max([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]], axis=0)
        walls = np.maximum(walls, 0.6 * around)
    return walls


def fit(soft, pose, angles, distances):
    x, y = scan_points(pose, angles, distances)
    i = np.clip(np.floor(x / CELL).astype(int) + SIZE // 2, 0, SIZE - 1)
    j = np.clip(np.floor(y / CELL).astype(int) + SIZE // 2, 0, SIZE - 1)
    return soft[i, j].mean()


def find_me(soft, guess, angles, distances):
    best, top = np.array(guess), fit(soft, guess, angles, distances)
    for step, turn in ((0.05, 0.03), (0.02, 0.01), (0.01, 0.004)):
        middle = best.copy()
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                for da in range(-3, 4):
                    pose = middle + (dx * step, dy * step, da * turn)
                    points = fit(soft, pose, angles, distances)
                    if points > top:
                        best, top = pose, points
    return best, top
