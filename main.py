"""The robot wakes up in a flat it has never seen, and draws the map alone."""
import sys
import numpy as np
from robot import Robot
from slam import Map, match, CELL
from explore import next_route


def steer(pose, route):
    """Look at a point 15 cm ahead on the route, turn to it, and drive."""
    near = np.argmin(np.hypot(*(route - pose[:2]).T))
    goal = route[min(near + 3, len(route) - 1)]
    a = np.arctan2(goal[1] - pose[1], goal[0] - pose[0]) - pose[2]
    a = (a + np.pi) % (2 * np.pi) - np.pi
    return (0.35 if abs(a) < 0.5 else 0.0), np.clip(2.5 * a, -1.5, 1.5)


def run(use_match=True, seed=0, wheel_error=0.02, seconds=400, log=None):
    robot, the_map = Robot(seed, wheel_error), Map()
    start = robot.true_pose()                       # the map uses the same zero point, so we can compare
    pose, route, avoid, age = start.copy(), None, [], 0
    the_map.add(pose, *robot.laser())              # the first look around
    for t in range(seconds * 10):
        if route is None or age > 30 or np.hypot(*(route[-1] - pose[:2])) < 0.15:       # new plan every 3 s
            route, age = next_route(the_map, pose, avoid), 0
            if route is None: break
        robot.drive(*steer(pose, route)); age += 1
        pose = robot.wheels(pose)                   # 1. guess with the wheels
        if t % 3 == 0:
            angles, dist, hit = robot.laser()
            if use_match:
                pose, fit = match(the_map, pose, angles, dist, hit)    # 2. correct with the laser
            the_map.add(pose, angles, dist, hit)    # 3. draw
        if log is not None: log.append((robot.d.qpos.copy(), robot.true_pose(), pose.copy(), the_map.score.astype(np.float16).copy() if t % 3 == 0 else None, route))
    return robot, the_map, pose, (t + 1) / 10


if __name__ == "__main__":
    robot, the_map, pose, t = run("--no-match" not in sys.argv)
    true = robot.true_pose()
    print(f"finished after {t:.0f} s")
    print(f"the robot believes: x {pose[0]:.2f}  y {pose[1]:.2f}")
    print(f"the truth:          x {true[0]:.2f}  y {true[1]:.2f}   error {np.hypot(*(pose - true)[:2]) * 100:.0f} cm")
    from PIL import Image
    s = the_map.score
    picture = np.where(s > 0.5, 0, np.where(s < -0.3, 255, 128)).astype(np.uint8)
    Image.fromarray(picture.T[::-1]).resize((960, 960), 0).save("map.png")
    print("saved map.png")
