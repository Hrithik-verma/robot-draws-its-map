"""Where to go next? To the nearest edge between 'free' and 'unknown'."""
from collections import deque
import numpy as np
from slam import square, CELL, SIZE


def grow(a, n):
    for _ in range(n):
        p = np.pad(a, 1)
        a = a | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
    return a


def next_route(the_map, pose, avoid=()):
    """Spread out from the robot like water, until the water touches something unknown."""
    wall, free, unknown = the_map.score > 0.5, the_map.score < -0.3, np.abs(the_map.score) < 0.1
    p = np.pad(unknown, 1).astype(int)
    edge = free & (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] > 0)
    p = np.pad(edge, 2).astype(int)                                       # ignore tiny edges
    count = sum(np.roll(p, (i, j), (0, 1)) for i in range(-2, 3) for j in range(-2, 3))[2:-2, 2:-2]
    edge &= count >= 5
    edge = grow(edge, 4)                                                  # close to the edge is enough
    for g in avoid:
        i, j = square(g); edge[max(i - 8, 0):i + 9, max(j - 8, 0):j + 9] = False
    for room in (7, 5):                                                   # stay 35 cm (or 25 cm) away from walls
        ok = free & ~grow(wall, room)
        start = tuple(square(pose[:2])); i, j = start
        ok[i - 3:i + 4, j - 3:j + 4] |= free[i - 3:i + 4, j - 3:j + 4]
        came, water = {start: None}, deque([start])
        while water:
            c = water.popleft()
            if edge[c] and ok[c] and np.hypot(c[0] - i, c[1] - j) > 4:
                route = []
                while c: route.append(c); c = came[c]
                return (np.array(route[::-1]) + 0.5 - SIZE // 2) * CELL
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                n = c[0] + di, c[1] + dj
                if 0 < n[0] < SIZE - 1 and 0 < n[1] < SIZE - 1 and ok[n] and n not in came: came[n] = c; water.append(n)
    return None                                                          # nothing unknown left: the map is done
