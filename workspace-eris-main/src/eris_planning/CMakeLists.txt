cmake_minimum_required(VERSION 3.5)
project(eris_planning)

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

set(THIS_PACKAGE_INCLUDE_DEPENDS
    control_msgs
    geometry_msgs
    moveit_core
    moveit_msgs
    moveit_servo
    moveit_ros_planning
    moveit_ros_planning_interface
    pluginlib
    rclcpp
    rclcpp_components
    realtime_tools
    sensor_msgs
    std_msgs
    std_srvs
    tf2_eigen
    trajectory_msgs)

# Find dependencies
find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclpy REQUIRED)

foreach(dependency IN ITEMS ${THIS_PACKAGE_INCLUDE_DEPENDS})
  find_package(${dependency} REQUIRED)
endforeach()

# Include Cpp "include" directory
include_directories(include)
include_directories(${moveit_servo_INCLUDE_DIRS})
include_directories(${CMAKE_INSTALL_PREFIX}/include)

# Create Cpp executable
add_executable(joint_jog src/joint_jog.cpp)
ament_target_dependencies(joint_jog rclcpp moveit_servo moveit_ros_planning)


# Install Cpp executables
install(TARGETS
  joint_jog
  DESTINATION lib/${PROJECT_NAME}
)

# Install Python executables
install(PROGRAMS
  eris_planning/motion_planner.py
  DESTINATION lib/${PROJECT_NAME}
)
install(PROGRAMS
  eris_planning/servo_helper.py
  DESTINATION lib/${PROJECT_NAME}
)

# Install launch files
install(DIRECTORY launch/
  DESTINATION share/${PROJECT_NAME}/launch
)

# Install config files
install(DIRECTORY config/
  DESTINATION share/${PROJECT_NAME}/config
)

# Install Python modules
ament_python_install_package(${PROJECT_NAME})

ament_package()