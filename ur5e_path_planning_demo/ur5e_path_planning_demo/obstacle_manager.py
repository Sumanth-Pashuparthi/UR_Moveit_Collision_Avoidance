#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from moveit_msgs.msg import PlanningScene, CollisionObject
from shape_msgs.msg import SolidPrimitive
from geometry_msgs.msg import Pose
from visualization_msgs.msg import Marker, MarkerArray

class SimpleObstacleManager(Node):
    def __init__(self):
        super().__init__('simple_obstacle_manager')
        
        self.planning_scene_pub = self.create_publisher(PlanningScene, '/planning_scene', 10)
        self.marker_pub = self.create_publisher(MarkerArray, '/table_visualization', 10)
        
        self.get_logger().info("Obstacle Manager ready")
        self.create_timer(3.0, self.add_obstacles)
    
    def create_box(self, name, position, dimensions):
        obj = CollisionObject()
        obj.header.frame_id = "base_link"
        obj.header.stamp = self.get_clock().now().to_msg()
        obj.id = name
        
        box = SolidPrimitive()
        box.type = SolidPrimitive.BOX
        box.dimensions = dimensions
        
        pose = Pose()
        pose.position.x, pose.position.y, pose.position.z = position
        pose.orientation.w = 1.0
        
        obj.primitives.append(box)
        obj.primitive_poses.append(pose)
        obj.operation = CollisionObject.ADD
        
        return obj
    
    def create_markers(self):
        markers = MarkerArray()
        
        # Table marker
        table = Marker()
        table.header.frame_id = "base_link"
        table.header.stamp = self.get_clock().now().to_msg()
        table.ns = "table"
        table.id = 0
        table.type = Marker.CUBE
        table.action = Marker.ADD
        
        table.pose.position.x = 0.0
        table.pose.position.y = 0.0
        table.pose.position.z = -0.05
        table.pose.orientation.w = 1.0
        
        table.scale.x, table.scale.y, table.scale.z = 1.2, 0.8, 0.1
        table.color.a, table.color.r, table.color.g, table.color.b = 0.8, 0.6, 0.4, 0.2
        
        markers.markers.append(table)
        
        # Box marker
        box = Marker()
        box.header.frame_id = "base_link"
        box.header.stamp = self.get_clock().now().to_msg()
        box.ns = "obstacles"
        box.id = 1
        box.type = Marker.CUBE
        box.action = Marker.ADD
        
        box.pose.position.x = -0.5
        box.pose.position.y = 0.0
        box.pose.position.z = 0.4
        box.pose.orientation.w = 1.0
        
        box.scale.x, box.scale.y, box.scale.z = 0.15, 0.1, 0.8
        box.color.a, box.color.r, box.color.g, box.color.b = 0.7, 1.0, 0.0, 0.0
        
        markers.markers.append(box)
        return markers
    
    def add_obstacles(self):
        scene = PlanningScene()
        scene.robot_state.is_diff = True
        scene.is_diff = True
        
        # Add table and box
        table = self.create_box("work_table", [0.0, 0.0, -0.06], [1.2, 0.8, 0.1])
        box = self.create_box("table_box", [-0.5, 0.0, 0.4], [0.15, 0.1, 0.8])
        
        scene.world.collision_objects.extend([table, box])
        
        self.planning_scene_pub.publish(scene)
        self.marker_pub.publish(self.create_markers())
        
        self.get_logger().info("Added obstacles")
        
        # Keep publishing for visibility
        self.create_timer(2.0, self.publish_updates)
    
    def publish_updates(self):
        scene = PlanningScene()
        scene.robot_state.is_diff = True
        scene.is_diff = True
        self.planning_scene_pub.publish(scene)
        self.marker_pub.publish(self.create_markers())

def main(args=None):
    rclpy.init(args=args)
    try:
        obstacle_manager = SimpleObstacleManager()
        rclpy.spin(obstacle_manager)
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.shutdown()

if __name__ == '__main__':
    main()