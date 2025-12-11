ros2 topic pub --once /eris_goal_states sensor_msgs/msg/JointState "{
  header: {
    stamp: { sec: $(date +%s), nanosec: 0 },
    frame_id: ''
  },
  name: [
    'joint_arm_base',
    'joint_lower_arm',
    'joint_upper_arm',
    'joint_pitch_control',
    'joint_claw_rotator'
  ],
  position: [],
  velocity: [0.1, 0.1, 0.1, 0.1, 0.1],
  effort: []
}"
