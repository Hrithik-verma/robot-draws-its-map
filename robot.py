"""The robot in MuJoCo: wheels, wheel sensors and a laser."""
import mujoco
import numpy as np

WHEEL, WIDTH = 0.05, 0.28         # radius of a wheel, distance between the wheels (m)
BEAMS, FAR = 180, 6.0             # the laser sends 180 beams around, and sees 6 m far


class Robot:
    def __init__(self, seed=0, wheel_error=0.02, laser_noise=0.01):
        self.m = mujoco.MjModel.from_xml_path("house.xml")
        self.d = mujoco.MjData(self.m)
        mujoco.mj_step(self.m, self.d, 200)
        self.rng, self.err, self.noise = np.random.default_rng(seed), wheel_error, laser_noise
        self.angles = np.arange(BEAMS) * 2 * np.pi / BEAMS
        self.me = self.m.body("robot").id
        self.old = self.d.qpos[7:9].copy()

    def true_pose(self):
        w, x, y, z = self.d.qpos[3:7]
        return np.array([*self.d.qpos[:2], np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))])

    def drive(self, speed, turn, seconds=0.1):
        self.d.ctrl[:] = (speed - turn * WIDTH / 2) / WHEEL, (speed + turn * WIDTH / 2) / WHEEL
        mujoco.mj_step(self.m, self.d, round(seconds / self.m.opt.timestep))

    def wheels(self, pose):
        """Count the wheel turns since the last call, and move the believed pose by that much."""
        now = self.d.qpos[7:9].copy()
        left, right = (now - self.old) * WHEEL
        self.old = now
        right *= 1 + self.err                     # one wheel is a bit smaller than we believe
        go, turn = (left + right) / 2, (right - left) / WIDTH
        x, y, a = pose
        return np.array([x + go * np.cos(a + turn / 2), y + go * np.sin(a + turn / 2), a + turn])

    def laser(self):
        """180 distances, one every 2 degrees."""
        x, y, a = self.true_pose()
        at = self.d.site("laser").xpos
        out, hit = np.full(BEAMS, FAR), np.zeros(BEAMS, bool)
        for i, b in enumerate(self.angles):
            r = mujoco.mj_ray(self.m, self.d, at, [np.cos(a + b), np.sin(a + b), 0], None, 1, self.me, np.zeros(1, np.int32))
            if 0 < r < FAR:
                out[i], hit[i] = r + self.rng.normal(0, self.noise), True
        return self.angles, out, hit
