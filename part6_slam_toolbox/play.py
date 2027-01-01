"""Plays one of our recordings as if it was a real robot: /clock, /scan and the wheels as a transform odom -> base_link."""
import sys
import numpy as np
import rclpy
from rclpy.node import Node
from builtin_interfaces.msg import Time
from geometry_msgs.msg import TransformStamped
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import LaserScan
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

FAR, STEP = 2.5, 0.3                       # the laser sees 2.5 m, one scan every 0.3 s


class Play(Node):
    def __init__(self, name, speed):
        super().__init__("play")
        data = np.load(name)
        self.wheels, self.angles, self.distances, self.hits = (data[k] for k in ("wheels", "angles", "distances", "hits"))
        self.clock, self.scan = self.create_publisher(Clock, "/clock", 10), self.create_publisher(LaserScan, "/scan", 10)
        self.tf, self.fixed = TransformBroadcaster(self), StaticTransformBroadcaster(self)
        self.place, self.now = np.zeros(3), 0
        self.fixed.sendTransform(self.arrow("base_link", "laser", np.zeros(3), Time()))
        self.create_timer(STEP / speed, self.tick)

    def arrow(self, parent, child, place, stamp):
        t = TransformStamped()
        t.header.stamp, t.header.frame_id, t.child_frame_id = stamp, parent, child
        t.transform.translation.x, t.transform.translation.y = float(place[0]), float(place[1])
        t.transform.rotation.z, t.transform.rotation.w = float(np.sin(place[2] / 2)), float(np.cos(place[2] / 2))
        return t

    def tick(self):
        if self.now >= len(self.distances):
            self.get_logger().info("the recording is finished")
            raise SystemExit
        seconds = 10 + self.now * STEP
        stamp = Time(sec=int(seconds), nanosec=int(seconds % 1 * 1e9))
        go, turn = self.wheels[self.now]
        x, y, a = self.place
        self.place = np.array([x + go * np.cos(a + turn / 2), y + go * np.sin(a + turn / 2), a + turn])
        self.clock.publish(Clock(clock=stamp))
        self.tf.sendTransform(self.arrow("odom", "base_link", self.place, stamp))
        scan = LaserScan()
        scan.header.stamp, scan.header.frame_id = stamp, "laser"
        scan.angle_min, scan.angle_increment = 0.0, 2 * np.pi / 180
        scan.angle_max = scan.angle_min + 179 * scan.angle_increment
        scan.range_min, scan.range_max, scan.scan_time = 0.05, FAR, STEP
        hits = self.hits[self.now]
        scan.ranges = np.where(hits, self.distances[self.now], np.inf).astype(np.float32).tolist()
        self.scan.publish(scan)
        self.now += 1


rclpy.init()
try:
    rclpy.spin(Play(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.0))
except SystemExit:
    pass
