#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import MotionPlanRequest, PlanningOptions, Constraints, JointConstraint
from sensor_msgs.msg import JointState
import math
from rclpy.action import ActionClient


class URMoveItController(Node):
    def __init__(self):
        super().__init__('ur_moveit_controller')
        
        self.move_group_client = ActionClient(self, MoveGroup, '/move_action')
        self.joint_state_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_state_callback, 10
        )
        
        self.group_name = "ur_manipulator"
        self.current_joint_state = None
        
        # Define positions in radians
        self.home_position = [0, math.radians(-90), 0, math.radians(-90), math.radians(-90), 0]
        self.position_1 = [math.radians(-228), math.radians(-90), math.radians(90), math.radians(-90), math.radians(-90), 0]
        self.position_2 = [math.radians(-137), math.radians(-90), math.radians(90), math.radians(-90), math.radians(-90), 0]
        
        self.positions = [self.home_position, self.position_1, self.position_2]
        self.current_position_index = 0
        
        self.move_group_client.wait_for_server()
        self.get_logger().info("MoveGroup ready")
        
        self.create_timer(0.5, self.move_to_next_position)
        
    def joint_state_callback(self, msg):
        self.current_joint_state = msg
        
    def move_to_next_position(self):
        if self.current_joint_state is None:
            return
            
        target_joints = self.positions[self.current_position_index]
        self.get_logger().info(f"Moving to position {self.current_position_index + 1}")
        
        self.move_to_joints(target_joints)
        self.current_position_index = (self.current_position_index + 1) % 3
        
    def move_to_joints(self, joint_positions):
        req = MotionPlanRequest()
        req.group_name = self.group_name
        req.planner_id = "RRTConnect" 
        req.num_planning_attempts = 10
        req.allowed_planning_time = 10.0
        req.max_velocity_scaling_factor = 0.3
        req.max_acceleration_scaling_factor = 0.3
        
        req.start_state.joint_state = self.current_joint_state
        req.start_state.is_diff = False
        
        # Set joint constraints
        goal_constraints = Constraints()
        joint_names = ['shoulder_pan_joint', 'shoulder_lift_joint', 'elbow_joint',
                      'wrist_1_joint', 'wrist_2_joint', 'wrist_3_joint']
        
        for name, position in zip(joint_names, joint_positions):
            constraint = JointConstraint()
            constraint.joint_name = name
            constraint.position = float(position)
            constraint.tolerance_above = 0.05
            constraint.tolerance_below = 0.05
            constraint.weight = 1.0
            goal_constraints.joint_constraints.append(constraint)
            
        req.goal_constraints = [goal_constraints]
        
        planning_options = PlanningOptions()
        planning_options.plan_only = False
        planning_options.replan = True
        planning_options.replan_attempts = 5
        
        goal = MoveGroup.Goal()
        goal.request = req
        goal.planning_options = planning_options
        
        future = self.move_group_client.send_goal_async(goal)
        
        if not rclpy.spin_until_future_complete(self, future, timeout_sec=15.0):
            return False
            
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error("Goal rejected")
            return False
            
        result_future = goal_handle.get_result_async()
        if not rclpy.spin_until_future_complete(self, result_future, timeout_sec=60.0):
            self.get_logger().error("Execution timeout")
            return False
        
        result = result_future.result()
        if result.result.error_code.val == 1:
            self.get_logger().info("Movement completed")
            return True
        else:
            self.get_logger().error(f"Movement failed: {result.result.error_code.val}")
            return False


def main(args=None):
    rclpy.init(args=args)
    controller = URMoveItController()
    
    try:
        rclpy.spin(controller)
    except KeyboardInterrupt:
        controller.get_logger().info("Shutting down")
    finally:
        controller.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()              