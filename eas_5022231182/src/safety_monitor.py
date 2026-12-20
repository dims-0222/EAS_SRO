#!/usr/bin/env python3

import math
import rospy
from sensor_msgs.msg import LaserScan
from eas_5022231182.msg import ObstacleStatus


class SafetyMonitor:
    def __init__(self):
        rospy.init_node('safety_monitor')

        self.threshold = rospy.get_param('~obstacle_threshold', 0.5)

        self.publisher = rospy.Publisher(
            '/obstacle_status',
            ObstacleStatus,
            queue_size=10
        )

        self.subscriber = rospy.Subscriber(
            '/scan',
            LaserScan,
            self.scan_callback
        )

        rospy.loginfo("Safety Monitor aktif.")
        rospy.loginfo("Batas deteksi obstacle: %.2f meter", self.threshold)

    def scan_callback(self, scan):
        valid_ranges = [
            r for r in scan.ranges
            if math.isfinite(r)
            and scan.range_min <= r <= scan.range_max
        ]

        msg = ObstacleStatus()
        msg.header = scan.header

        if not valid_ranges:
            msg.nearest_distance = float('inf')
            msg.obstacle_detected = False
            msg.status = "NO_VALID_SCAN"
        else:
            nearest = min(valid_ranges)

            msg.nearest_distance = nearest
            msg.obstacle_detected = nearest < self.threshold
            msg.status = "OBSTACLE" if msg.obstacle_detected else "CLEAR"

        self.publisher.publish(msg)


if __name__ == '__main__':
    try:
        SafetyMonitor()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
