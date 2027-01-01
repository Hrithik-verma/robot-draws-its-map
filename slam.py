"""SLAM in small pieces: a map made of squares, and a robot that finds itself in it."""
import numpy as np

CELL = 0.05                       # one square of the map is 5 cm
SIZE = 240                        # the map is 240 x 240 squares = 12 x 12 m


def points(pose, angles, dist):
    """Laser distances -> points in the room, seen from a robot at pose (x, y, direction)."""
    x, y, a = pose
    return np.stack([x + dist * np.cos(a + angles), y + dist * np.sin(a + angles)], -1)


def square(p):
    """A place in meters -> which square of the map."""
    return np.clip((np.asarray(p) / CELL + SIZE // 2).astype(int), 0, SIZE - 1)


class Map:
    def __init__(self):
        self.score = np.zeros((SIZE, SIZE))          # 0 = unknown, plus = wall, minus = free

    def add(self, pose, angles, dist, hit):
        """Draw one laser scan into the map."""
        free = np.zeros((SIZE, SIZE), bool)
        wall = np.zeros((SIZE, SIZE), bool)
        for step in np.arange(0, dist.max(), CELL / 2):          # walk along all the beams
            on = step < dist - CELL
            s = square(points(pose, angles[on], np.full(on.sum(), step)))
            free[s[:, 0], s[:, 1]] = True
        s = square(points(pose, angles[hit], dist[hit]))
        wall[s[:, 0], s[:, 1]] = True
        self.score[free & ~wall] -= 0.4              # the beam passed: probably free
        self.score[wall] += 0.9                      # the beam stopped: probably a wall
        self.score = np.clip(self.score, -5, 5)

    def soft(self):
        """The walls, a little blurred, so that 'almost right' also gets points."""
        w = np.clip(self.score, 0, 2) / 2
        for _ in range(2):
            p = np.pad(w, 1)
            w = np.maximum(w, 0.6 * np.max([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]], 0))
        return w


def match(the_map, guess, angles, dist, hit):
    """Try many small moves of the scan. Keep the one that fits best on the walls."""
    if not hit.any(): return np.array(guess, float), 0.0                  # the laser sees nothing: keep the guess
    walls, best = the_map.soft(), np.array(guess, float)
    angles, dist = angles[hit], dist[hit]
    for shift, turn in ((0.05, 0.03), (0.02, 0.01), (0.01, 0.004)):       # big steps first, then small
        center, top = best.copy(), -1
        for da in np.arange(-3, 4) * turn:
            p = points((center[0], center[1], center[2] + da), angles, dist)
            for dx in np.arange(-3, 4) * shift:
                for dy in np.arange(-3, 4) * shift:
                    s = square(p + (dx, dy))
                    fit = walls[s[:, 0], s[:, 1]].mean() - 0.02 * (abs(dx) + abs(dy) + abs(da))
                    if fit > top:
                        top, best = fit, center + (dx, dy, da)
    return best, top
