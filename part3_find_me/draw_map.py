"""Draw a map from laser scans, when we know where the robot is. Only numpy, no SLAM package."""
import numpy as np

CELL = 0.05                     # one square is 5 cm
SIZE = 240                      # 240 squares = 12 meters
WALL, FREE, LIMIT = 0.9, -0.4, 5.0


def beam_to_point(pose, angle, distance, mount=(0, 0, 0)):
    x, y, a = pose
    mx, my, ma = mount
    lx = x + mx * np.cos(a) - my * np.sin(a)
    ly = y + mx * np.sin(a) + my * np.cos(a)
    look = a + ma + angle
    return lx, ly, lx + distance * np.cos(look), ly + distance * np.sin(look)


def to_square(x, y):
    return int(np.floor(x / CELL)) + SIZE // 2, int(np.floor(y / CELL)) + SIZE // 2


def squares_on_beam(lx, ly, px, py):
    steps = int(np.hypot(px - lx, py - ly) / (CELL / 2)) + 1
    return {to_square(lx + (px - lx) * k / steps, ly + (py - ly) * k / steps) for k in range(steps)}


def add_scan(score, pose, angles, distances, hits, mount=(0, 0, 0)):
    free, wall = set(), set()
    for angle, distance, hit in zip(angles, distances, hits):
        lx, ly, px, py = beam_to_point(pose, angle, distance, mount)
        free |= squares_on_beam(lx, ly, px, py)
        if hit:
            wall.add(to_square(px, py))
    for i, j in free | wall:
        if 0 <= i < SIZE and 0 <= j < SIZE:
            vote = WALL if (i, j) in wall else FREE
            score[i, j] = np.clip(score[i, j] + vote, -LIMIT, LIMIT)


def how_sure(score):
    return 1 / (1 + np.exp(-score))
