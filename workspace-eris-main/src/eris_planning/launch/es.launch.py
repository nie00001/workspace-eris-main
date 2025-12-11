
from ament_index_python import get_package_share_directory
from launch import LaunchDescription
from moveit_configs_utils import MoveItConfigsBuilder
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from moveit_configs_utils.launches import generate_demo_launch
from launch_param_builder import ParameterBuilder
import launch_ros
import yaml
import os
from launch.launch_description_sources import PythonLaunchDescriptionSource


from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
)

namespace = "eris"
def load_yaml(package_name, file_path):
    package_path = get_package_share_directory(package_name)
    absolute_file_path = os.path.join(package_path, file_path)

    try:
        with open(absolute_file_path, "r") as file:
            return yaml.safe_load(file)
    except EnvironmentError:  # parent of IOError, OSError *and* WindowsError where available
        return None

def generate_launch_description():    
    # This sets the update rate and planning group name for the acceleration limiting filter.
    acceleration_filter_update_period = {"update_period": 0.01}
    planning_group_name = {"planning_group_name": "arm_controller"}

    
    ld = LaunchDescription()
    
    visual_servo = DeclareLaunchArgument(
        "servo_helper",
        default_value="servo_helper.py",
        description="Visual servo script",
    )
    
    vs_node = Node(
        name="visual_servo_node",
        package="eris_planning",
        
        executable=LaunchConfiguration("servo_helper"),
        output="both",
        parameters=[]
    )
    return ld