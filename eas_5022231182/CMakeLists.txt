cmake_minimum_required(VERSION 3.0.2)
project(eas_5022231182)

find_package(catkin REQUIRED COMPONENTS
  actionlib
  geometry_msgs
  message_generation
  move_base_msgs
  nav_msgs
  rospy
  sensor_msgs
  std_msgs
  tf
)

add_message_files(
  FILES
  ObstacleStatus.msg
)

add_service_files(
  FILES
  StartPatrol.srv
  StopPatrol.srv
)

generate_messages(
  DEPENDENCIES
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS
  actionlib
  geometry_msgs
  message_runtime
  move_base_msgs
  nav_msgs
  rospy
  sensor_msgs
  std_msgs
  tf
)

include_directories(
  ${catkin_INCLUDE_DIRS}
)
catkin_install_python(PROGRAMS
  src/safety_monitor.py
  src/mission_manager.py
  src/path_metrics.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
