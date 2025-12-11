## Introduction
This the a repository for the WVU 2025 URC Equipment Servicing mission

## Servoing files
> `eris_planning/servo_helper.py`
- Main servoing file, controls Yolo detection and filtering, error calculation, and I/O
> `eris_planning/motion_planner.py`
- Old MoveIt2 file for movement between positions, now handles Jacobian Calculation and position-based states

## Prerequisites

Ultralytics

NumPy 2.x

RoboticsToolbox

Realsense depth camera

## Input/Output
- `/eris/start` : Empty - Enables autonomy process
- `/eris/stop` : Empty - Stops servoing and publishes zero JointState, software emergency stop
- `/eris/key_command` : String - String of characters to type
- `/manipulator/joint_pos` : JointState - Current state of each joint, used for Jacobian Matrix
- `/manipulator/joint_vel` : JointState - Send output velocities of servoing
- `/camera/camera/color/image_rect_raw` : Image - Realsense color image
- `/camera/camera/depth/image_rect_raw` : Image - Realsense depth image

## Usage
- Launch entire autonomy with `ros2 launch eris_planning es.launch.py`

## Troubleshooting
Common issues and their solutions.
> `A module that was compiled using NumPy 1.x cannot be run in NumPy 2.x.x`
- Try `pip install -U {package}`
> `exit code 1, cmd '/opt/ros/humble/lib/controller_manager/spawner gripper_controller --ros-args'].`
> `Failed to load arm_controller`
> `Failed to load gripper_controller`
- These are due to missing dependencies, check the `ros2_controllers.yaml` file for a list of types to install (Ex. `sudo apt install ros-humble-joint-trajectory-controller`)
> Unable to select OSMP or planning/executing does nothing
- Try adding `LC_NUMERIC=en_US.UTF-8` before your command
> `waiting for service /controller_manager/list_controllers to become available...`
- Can happen if you dont have your apt repository updated/upgraded. Will also happen if something goes wrong with rosdep, run the following to manually install the missing dependency `sudo apt install ros-humble-controller-manager`
