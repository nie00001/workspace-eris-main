#include <chrono>
#include <moveit_servo/servo.hpp>
#include <moveit_servo/utils/common.hpp>
#include <rclcpp/rclcpp.hpp>
#include <control_msgs/msg/joint_jog.hpp>
#include <trajectory_msgs/msg/joint_trajectory.hpp>
#include <trajectory_msgs/msg/joint_trajectory_point.hpp>
#include <std_msgs/msg/string.hpp>
#include <moveit/robot_model_loader/robot_model_loader.h>
#include <moveit/robot_model/robot_model.h>
#include <moveit/robot_state/robot_state.h>

using namespace moveit_servo;

namespace {
  const rclcpp::Logger LOGGER = rclcpp::get_logger("moveit_py.joint_jog");
}

class JogTrajectoryNode : public rclcpp::Node {
public:
  JogTrajectoryNode() : Node("eris_config") {
    RCLCPP_INFO(LOGGER, "Starting Jog Trajectory Node...");

    // Get the servo parameters

    const rclcpp::Node::SharedPtr node = std::make_shared<rclcpp::Node>("eris_config");
    const std::string param_namespace = "eris_config";
    this->servo_param_listener = std::make_shared<servo::ParamListener>(node, param_namespace);
    this->servo_params = std::make_shared<servo::Params>(this->servo_param_listener->get_params());
    
    // Create a publisher for the computed trajectory
    this->trajectory_outgoing_cmd_pub = this->create_publisher<trajectory_msgs::msg::JointTrajectory>(
      this->servo_params->command_out_topic, rclcpp::SystemDefaultsQoS()
    );
    // Create Planning Scene Monitor
    this->planning_scene_monitor = createPlanningSceneMonitor(node, *this->servo_params);    
    this->servo = std::make_shared<moveit_servo::Servo>(node, this->servo_param_listener, this->planning_scene_monitor);

    // Set the command type for servo
    this->servo->setCommandType(CommandType::JOINT_JOG);

    // Subscribe to the /eris_jog topic (JointJog messages)
    this->jog_subscriber = this->create_subscription<control_msgs::msg::JointJog>(
        "/eris/jog", 10, std::bind(&JogTrajectoryNode::jogCallback, this, std::placeholders::_1));

    RCLCPP_INFO(LOGGER, "Jog Trajectory Node Initialized. Listening to /eris/jog...");
  }

private:
  void jogCallback(const control_msgs::msg::JointJog::SharedPtr msg) {
    RCLCPP_INFO(LOGGER, "Received JointJog message for %lu joints", msg->joint_names.size());

    if (msg->joint_names.empty() || msg->velocities.empty()) {
      RCLCPP_WARN(LOGGER, "Received an invalid JointJog message.");
      return;
    }

    // Construct JointJogCommand
    JointJogCommand joint_jog{{msg->joint_names}, {msg->velocities}};

    // Compute the next joint state using MoveIt Servo
    KinematicState joint_state = this->servo->getNextJointState(joint_jog);

    StatusCode status = this->servo->getStatus();

    if (status != StatusCode::INVALID) {
      // Publish computed trajectory
      RCLCPP_INFO(LOGGER, "Publishing command...");
      this->trajectory_outgoing_cmd_pub->publish(composeTrajectoryMessage(*this->servo_params, joint_state));
    }
  }

  std::shared_ptr<servo::ParamListener> servo_param_listener;
  std::shared_ptr<servo::Params> servo_params;
  std::shared_ptr<planning_scene_monitor::PlanningSceneMonitor>  planning_scene_monitor;
  std::shared_ptr<moveit_servo::Servo> servo;
  rclcpp::Publisher<trajectory_msgs::msg::JointTrajectory>::SharedPtr trajectory_outgoing_cmd_pub;
  rclcpp::Subscription<control_msgs::msg::JointJog>::SharedPtr jog_subscriber;
};

int main(int argc, char *argv[])
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<JogTrajectoryNode>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
