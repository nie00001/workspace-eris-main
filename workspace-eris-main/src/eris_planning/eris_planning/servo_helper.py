#!/usr/bin/env python3
import numpy as np
import copy
import time
import rclpy
from rclpy.node import Node
from rclpy.logging import get_logger
from ultralytics import YOLO
from ament_index_python import get_package_share_directory

from sensor_msgs.msg import PointCloud2
from sensor_msgs.msg import JointState
from std_msgs.msg import String, Empty, Bool
from control_msgs.msg import JointJog

from motion_planner import MotionPlanner

from cv_bridge import CvBridge as bridge
import cv2
import torch

import json

USE_WEBCAM = False
DEVICE = torch.device('cpu')

#####################################
# Visual Servoing
# 1. Calculate XYZ error using pixels (Put into 3X1 Matrix)
# 2. Multiply by PID gains (3x3 diagonal * 3x1 = 6x1)
# 3. Multiply output by Jacobian Matrix
# 4. Send motor speeds to moveit in Joint_State message
#####################################
empty_state = JointState()
empty_state.name = ["linear_rail", "shoulder", "elbow", "wrist_pitch", "wrist_roll"]
empty_state.position = [0.0, 0.0, 0.0, 0.0, 0.0]
empty_state.velocity = [0.0, 0.0, 0.0, 0.0, 0.0]

KEY_MATRIX_R = np.array(
    [
        ['6', '7', '8', '9', '0', ''],
        ['T', 'Y', 'U', 'I', 'O', 'P'],
        ['G', 'H', 'J', 'K', 'L', ''],
        ['V', 'B', 'N', 'M', '', '']
    ]
)

KEY_MATRIX = np.array(
    [
        ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0'],
        ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
        ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', ''],
        ['Z', 'X', 'C', 'V', 'B', 'N', 'M', '', '', '']
    ]
)

# TODO: Find normalized goal point to line up solenoid

class Servo(Node):
    def __init__(self):
        super().__init__("visual_servo_node") 
        self.logger = get_logger("visual_servo_node")
                
        self.error_pub = self.create_publisher(
            String, 
            '/manipulator/error', 
            10)
        self.logger.info("Publishing to /manipulator/error")
        
        if not USE_WEBCAM:
            self.realsense_subscriber = self.create_subscription(
                Image, 
                '/camera/camera/color/image_rect_raw', 
                self.realsense_callback, 
                10)
            self.realsense_subscriber
            self.logger.info("Listening to /camera/camera/color/image_rect_raw")
            
            self.pointcloud_subscriber = self.create_subscription(
                PointCloud2, 
                '/camera/camera/depth/image_rect_raw', # TODO: Set correct topic for realsense pointcloud
                self.pointcloud_callback, 
                10)
            self.pointcloud_callback
            self.logger.info("Listening to /camera/camera/depth/image_rect_raw")
        
        self.goal_arrival = self.create_subscription(
                Bool, 
                '/manipulator/goal_arrival', 
                self.arrival_callback, 
                10)
        self.goal_arrival
        self.logger.info("Listening to /manipulator/goal_arrival")

        self.start = self.create_subscription(
            Empty, 
            '/manipulator/start', 
            self.start_callback, 
            10)
        self.start
        self.logger.info("Listening to /manipulator/start")
        
        self.joint_state = self.create_subscription(
            JointState, 
            '/manipulator/joint_pos', 
            self.joint_state_callback, 
            10)
        self.joint_state
        self.logger.info("Listening to /manipulator/joint_pos")

        self.type_key = self.create_subscription(
            String, 
            '/manipulator/start_key', 
            self.type_key_callback, 
            10)
        self.type_key
        self.logger.info("Listening to /manipulator/start_key")
        
        yolo_dir = get_package_share_directory("eris_planning") + "/config/Keyboard10kn.pt"
        self.yolo = YOLO(yolo_dir)
        
        self.realsense:Image = None
        self.pointcloud = None
        
        self.key = "Q" # Setup Key
        
    def start_callback(self, _):
        self.logger.info("Received Start Msg")
        self.status = True
        
        self.plan_yolo()
        
    def type_key_callback(self, msg):
        self.key = msg.capitalize()
        
    def realsense_callback(self, msg:Image):
        self.realsense = msg
        
    def pointcloud_callback(self, msg:PointCloud2):
        self.pointcloud = msg
        
    def joint_state_callback(self, msg:JointState):
        self.joint_state = msg
        
    def plan_yolo(self):
        detect = self.yolo_detect()
        width = self.realsense.width
        height = self.realsense.height
                
        x, y, w, h = detect
        
        # Get euclidean distance from center of bounding box to center of image
        x_center = (x + w/2) / width
        y_center = (y + h/2) / height
        goal_point:PointCloud2 = self.pointcloud[x, y]

        error = point - self.planner.fkine(self.joint_state)
        
        self.logger.info(str(output.position))
             
        self.error_pub.publish(str(output))

def main():
    rclpy.init()
    servo = Servo()
    rclpy.spin(servo)

if __name__ == '__main__':
    main()