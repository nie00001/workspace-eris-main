#!/usr/bin/env python3
import numpy as np

# generic ros libraries
from rclpy.impl.rcutils_logger import RcutilsLogger
from geometry_msgs.msg import Point
from sensor_msgs.msg import JointState

import roboticstoolbox as rtb
import roboticstoolbox.robot.ERobot as er
from ament_index_python import get_package_share_directory

class MotionPlanner():
    # ["linear_rail", "shoulder", "elbow", "wrist_pitch", "wrist_roll"]
    positions = {
        "home": [0.0, -67.0, 0.0, 150.0, 0.0],
        "ready": [0.0, -67.0, 0.0, 150.0, 0.0],
        "ready_flip": [0.0, -67.0, 0.0, 150.0, 180.0],
    }
    
    def __init__(self, logger: RcutilsLogger):
        self.logger = logger
        self.logger.info("MoveItPy instance created")
        self.ready = True
        self.logger.info("Motion Planner Initialized...") 
        
    def get_jacobian(self, state:JointState, link="claw_rotator"):
        eris = er.URDF(get_package_share_directory("moveit_2025") + "/urdf/manipulator_2025_detailed.urdf")
        J = eris.jacob0(state.position, end=link)

        return J
    
    def fkine(self, state:JointState):
        eris = er.URDF(get_package_share_directory("moveit_2025") + "/urdf/manipulator_2025_detailed.urdf")
        T = eris.fkine(q=state.position, end="claw_rotator")
        return T
        
    def position_arm(self, position="home"):
        self.logger.info(f"Getting arm positions for the {position} position...")
        return self.positions[position]
        