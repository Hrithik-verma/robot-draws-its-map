"""I know this place! Find the loop, and then repair all the old places. Only numpy."""
import numpy as np
from draw_map import SIZE, add_scan
from ekf import short_way
from find_me import blur, find_me, fit


def step_between(a, b):
    """How do I get from place a to place b? So much forward, so much left, so much turning."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    forward = np.cos(a[2]) * dx + np.sin(a[2]) * dy
    left = -np.sin(a[2]) * dx + np.cos(a[2]) * dy
    return np.array([forward, left, short_way(b[2] - a[2])])


def old_place(places, now):
    """Is there a place that is near on the map, but long ago on the way?"""
    steps = np.hypot(*np.diff(places[:now + 1, :2], axis=0).T)
    way_back = steps.sum() - np.concatenate([[0], np.cumsum(steps)])
    near = np.hypot(*(places[:now + 1, :2] - places[now, :2]).T)
    near[way_back < 10] = np.inf                                   # the last 10 meters don't count
    return near.argmin() if near.min() < 1 else None


def check(places, now, old, angles, distances, hits):
    """Hold today's scan against a small map, made only of the old scans around that place."""
    score = np.zeros((SIZE, SIZE))
    for k in range(max(0, old - 12), old + 13):
        add_scan(score, places[k], angles, distances[k], hits[k])
    soft = blur(score)
    a, d = angles[hits[now]], distances[now][hits[now]]
    best, top = places[now], -1
    for dx in np.arange(-0.75, 0.76, 0.1):                         # a wide search: the gap can be big
        for dy in np.arange(-0.75, 0.76, 0.1):
            for da in np.arange(-0.27, 0.28, 0.03):
                points = fit(soft, places[now] + (dx, dy, da), a, d)
                if points > top:
                    best, top = places[now] + (dx, dy, da), points
    return find_me(soft, best, a, d)


def stretch(a, b, length, doubt):
    wrong = step_between(a, b) - length
    wrong[2] = short_way(wrong[2])
    return wrong / doubt


def repair(places, springs, rounds=5):
    places = places.copy()
    for _ in range(rounds):
        table = np.zeros((3 * len(springs) + 3, places.size))
        wrong = np.zeros(3 * len(springs) + 3)
        for s, (i, j, length, doubt) in enumerate(springs):
            now = stretch(places[i], places[j], length, doubt)
            rows = slice(3 * s, 3 * s + 3)
            wrong[rows] = now
            for k in range(3):                                     # nudge it a little, and look what happens
                nudge = np.zeros(3)
                nudge[k] = 1e-6
                table[rows, 3 * i + k] = (stretch(places[i] + nudge, places[j], length, doubt) - now) / 1e-6
                table[rows, 3 * j + k] = (stretch(places[i], places[j] + nudge, length, doubt) - now) / 1e-6
        table[-3:, :3] = np.eye(3) * 1e4                           # the first place is nailed to the floor
        places += np.linalg.lstsq(table, -wrong, rcond=None)[0].reshape(-1, 3)
    return places
