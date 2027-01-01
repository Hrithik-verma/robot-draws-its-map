"""How sure is the match, and in which direction? And then: mix it with the wheels."""
import numpy as np
from ekf import short_way
from find_me import fit


def match_doubt(soft, best, angles, distances):
    places, fits = [], []
    for dx in np.linspace(-0.24, 0.24, 9):
        for dy in np.linspace(-0.24, 0.24, 9):
            for da in np.linspace(-0.1, 0.1, 7):
                places.append((dx, dy, da))
                fits.append(fit(soft, best + (dx, dy, da), angles, distances))
    places, fits = np.array(places), np.array(fits)
    weight = np.exp(40 * (fits - fits.max()))
    weight /= weight.sum()
    middle = weight @ places
    off = places - middle
    nobody_is_perfect = np.diag([0.01, 0.01, 0.004]) ** 2
    doubt = off.T @ (weight[:, None] * off) + nobody_is_perfect
    flat = places.T @ places / len(places) + nobody_is_perfect          # what a completely flat mountain would give
    doubt = np.linalg.inv(np.linalg.inv(doubt) - 0.99 * np.linalg.inv(flat))
    return best + middle, doubt


def mix(place, doubt, seen, seen_doubt):
    wrong = seen - place
    wrong[2] = short_way(wrong[2])
    trust = doubt @ np.linalg.inv(doubt + seen_doubt)
    return place + trust @ wrong, (np.eye(3) - trust) @ doubt
