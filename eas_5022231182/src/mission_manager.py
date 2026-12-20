
#!/usr/bin/env python3

import math
import rospy
import actionlib
import threading

from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from eas_5022231182.srv import (
    StartPatrol,
    StartPatrolResponse,
    StopPatrol,
    StopPatrolResponse
)


class MissionManager:
    def __init__(self):
        rospy.init_node('mission_manager')

        self.frame_id = rospy.get_param('~frame_id', 'map')
        self.patrol_points = rospy.get_param('~patrol_points', [])
        self.return_to_start = rospy.get_param(
            '~return_to_start', True
        )

        self.busy = False
        self.stop_event = threading.Event()

        if len(self.patrol_points) < 4:
            rospy.logerr("Minimal 4 waypoint diperlukan.")
            raise rospy.ROSInitException("Waypoint tidak mencukupi.")

        self.client = actionlib.SimpleActionClient(
            'move_base',
            MoveBaseAction
        )

        rospy.loginfo("Menunggu server move_base...")

        while not rospy.is_shutdown():
            if self.client.wait_for_server(rospy.Duration(5.0)):
                break

            rospy.logwarn("move_base belum siap. Mencoba kembali dalam 5 detik...")

        if rospy.is_shutdown():
            return

        self.service = rospy.Service(
            '/start_patrol',
            StartPatrol,
            self.start_patrol_callback
        )

        self.stop_service = rospy.Service(
            '/stop_patrol',
            StopPatrol,
            self.stop_patrol_callback
        )

        rospy.loginfo("Mission Manager siap.")
        rospy.loginfo("Jumlah waypoint: %d", len(self.patrol_points))
        rospy.loginfo("Service tersedia: /start_patrol")
        rospy.loginfo("Service tersedia: /stop_patrol")

    def create_goal(self, point):
        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = self.frame_id
        goal.target_pose.header.stamp = rospy.Time.now()

        goal.target_pose.pose.position.x = point['x']
        goal.target_pose.pose.position.y = point['y']
        goal.target_pose.pose.position.z = 0.0

        yaw = point['yaw']
        goal.target_pose.pose.orientation.z = math.sin(yaw / 2.0)
        goal.target_pose.pose.orientation.w = math.cos(yaw / 2.0)

        return goal

    def navigate_to_point(self, point):
        name = point.get('name', 'Waypoint')

        rospy.loginfo("Menuju %s...", name)

        goal = self.create_goal(point)
        self.client.send_goal(goal)

        while not rospy.is_shutdown():
            if self.stop_event.is_set():
                self.client.cancel_goal()
                self.client.wait_for_result(rospy.Duration(2.0))
                rospy.logwarn("Patroli dihentikan oleh operator.")
                return False

            finished = self.client.wait_for_result(rospy.Duration(0.2))

            if finished:
                break

        if rospy.is_shutdown():
            self.client.cancel_goal()
            return False

        state = self.client.get_state()

        if state == actionlib.GoalStatus.SUCCEEDED:
            rospy.loginfo("%s berhasil dicapai.", name)
            return True

        rospy.logerr("%s gagal dicapai. Status: %d", name, state)
        return False

    def start_patrol_callback(self, request):
        if not request.start:
            return StartPatrolResponse(
                success=False,
                message="Perintah start bernilai False."
            )

        if self.busy:
            return StartPatrolResponse(
                success=False,
                message="Misi patroli sedang berjalan."
            )

        self.busy = True
        self.stop_event.clear()

        try:
            rospy.loginfo("=== MISI PATROLI DIMULAI ===")

            for point in self.patrol_points:
                if not self.navigate_to_point(point):
                    if self.stop_event.is_set():
                        return StartPatrolResponse(
                            success=True,
                            message="Patroli berhasil dihentikan oleh operator."
                        )

                    return StartPatrolResponse(
                        success=False,
                        message="Patroli dihentikan karena waypoint gagal."
                    )

            if self.return_to_start:
                start_point = self.patrol_points[0]
                return_point = dict(start_point)
                return_point['name'] = 'Return_to_Start'

                if not self.navigate_to_point(return_point):
                    return StartPatrolResponse(
                        success=False,
                        message="Gagal kembali ke titik awal."
                    )

            rospy.loginfo("=== MISI PATROLI SELESAI ===")

            return StartPatrolResponse(
                success=True,
                message="Semua waypoint berhasil dicapai."
            )

        finally:
            self.busy = False

    def stop_patrol_callback(self, request):
        if not request.stop:
            return StopPatrolResponse(
                success=False,
                message="Perintah stop bernilai False."
            )

        if not self.busy:
            return StopPatrolResponse(
                success=False,
                message="Tidak ada patroli yang sedang berjalan."
            )

        self.stop_event.set()
        self.client.cancel_goal()

        rospy.logwarn("Perintah STOP PATROLI diterima.")

        return StopPatrolResponse(
            success=True,
            message="Perintah berhenti dikirim ke navigasi aktif."
        )

if __name__ == '__main__':
    try:
        MissionManager()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
