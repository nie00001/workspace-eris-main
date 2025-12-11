from ament_index_python import get_package_share_directory
from launch import LaunchDescription
from moveit_configs_utils import MoveItConfigsBuilder
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from moveit_configs_utils.launches import generate_demo_launch


def generate_launch_description():
    moveit_config = (
        MoveItConfigsBuilder("manipulator_2025", package_name="eris_config")
        .robot_description(file_path=get_package_share_directory("eris_config") 
                           + "/config/manipulator_2025.urdf.xacro")
        .trajectory_execution(file_path=get_package_share_directory("eris_config")
                              + "/config/moveit_controllers.yaml")
        .moveit_cpp(
            file_path=get_package_share_directory("eris_planning")
            + "/config/eris.yaml"
        )
        .planning_pipelines(
            pipelines=["ompl"]
        )
        .to_moveit_configs()
    )   
    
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
        parameters=[moveit_config.to_dict()]
    )
    
    ld = LaunchDescription()
    ld.add_action(visual_servo)
    ld.add_action(vs_node)
    
    return ld