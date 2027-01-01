import numpy as np


def short_way(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def slopes(go, a):
    F = np.array([[1, 0, -go * np.sin(a)],
                  [0, 1,  go * np.cos(a)],
                  [0, 0,  1]])
    W = np.array([[np.cos(a), -go / 2 * np.sin(a)],
                  [np.sin(a),  go / 2 * np.cos(a)],
                  [0,          1]])
    return F, W


def move(place, doubt, go, turn, go_doubt, turn_doubt):
    x, y, a = place
    half = a + turn / 2
    place = np.array([x + go * np.cos(half),
                      y + go * np.sin(half),
                      short_way(a + turn)])
    F, W = slopes(go, half)
    wheels = np.diag([go_doubt, turn_doubt])
    doubt = F @ doubt @ F.T + W @ wheels @ W.T
    return place, doubt


def look(place, doubt, post, distance, angle, distance_doubt, angle_doubt, gate=None):
    dx, dy = post[0] - place[0], post[1] - place[1]
    far = np.hypot(dx, dy)
    expect = np.array([far, np.arctan2(dy, dx) - place[2]])
    wrong = np.array([distance, angle]) - expect
    wrong[1] = short_way(wrong[1])
    H = np.array([[-dx / far,     -dy / far,     0],
                  [dy / far ** 2, -dx / far ** 2, -1]])
    both = H @ doubt @ H.T + np.diag([distance_doubt, angle_doubt])
    if gate and wrong @ np.linalg.inv(both) @ wrong > gate:
        return place, doubt
    trust = doubt @ H.T @ np.linalg.inv(both)
    place = place + trust @ wrong
    doubt = (np.eye(3) - trust @ H) @ doubt
    return place, doubt
