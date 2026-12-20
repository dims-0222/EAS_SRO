#!/usr/bin/env python3

import math
import rospy

from nav_msgs.msg import Odometry, Path
from geometry_msgs.msg import PoseStamped
from geometry_msgs.msg import PoseWithCovarianceStamped


class PathMetrics:
    def __init__(self):
        rospy.init_node('path_metrics')

        self.total_distance = 0.0
        self.previous_x = None
        self.previous_y = None

        self.path = Path()
        self.path.header.frame_id = "map"

        self.path_pub = rospy.Publisher(
            '/patrol_path',
            Path,
            queue_size=10
        )

        self.odom_sub = rospy.Subscriber(
            '/odom',
            Odometry,
            self.odom_callback
        )

        self.amcl_sub = rospy.Subscriber(
            '/amcl_pose',
            PoseWithCovarianceStamped,
            self.amcl_callback
        )

        rospy.loginfo("Path Metrics aktif.")

    def odom_callback(self, msg):
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y

        if self.previous_x is not None:
            dx = x - self.previous_x
            dy = y - self.previous_y
            self.total_distance += math.sqrt(dx**2 + dy**2)

        self.previous_x = x
        self.previous_y = y

        rospy.loginfo_throttle(
            5.0,
            "Jarak tempuh odometri: %.2f meter",
            self.total_distance
        )

    def amcl_callback(self, msg):
        pose = PoseStamped()
        pose.header = msg.header
        pose.pose = msg.pose.pose

        self.path.header.stamp = rospy.Time.now()
        self.path.poses.append(pose)

        self.path_pub.publish(self.path)


if __name__ == '__main__':
    try:
        PathMetrics()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
