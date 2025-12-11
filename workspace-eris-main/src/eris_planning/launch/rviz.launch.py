from ament_index_python import get_package_share_directory
from moveit_configs_utils import MoveItConfigsBuilder
from moveit_configs_utils.launches import generate_demo_launch
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    moveit_config = (
        MoveItConfigsBuilder("eris", package_name="eris_config")
        .robot_description(file_path=get_package_share_directory("eris_config") 
                           + "/config/manipulator_2025.urdf.xacro")
        .trajectory_execution(file_path=get_package_share_directory("eris_config")
                              + "/config/moveit_controllers.yaml")
        .moveit_cpp(
            file_path=get_package_share_directory("eris_planning")
            + "/config/eris.yaml"
        )
        .planning_pipelines(
            pipelines=["ompl", "chomp", "pilz_industrial_motion_planner", "stomp"]
        )
        .to_moveit_configs()
    )
    
    ld = generate_demo_launch(moveit_config)
    
    return ld