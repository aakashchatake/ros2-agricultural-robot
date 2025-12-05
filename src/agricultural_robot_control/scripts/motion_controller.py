#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import numpy as np
import math

class MotionController(Node):
    def __init__(self):
        super().__init__('motion_controller')
        
        # Publisher for velocity commands
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        
        # Timer for periodic motion updates
        self.timer = self.create_timer(0.1, self.motion_control_loop)
        
        # Motion parameters
        self.linear_vel = 0.5  # m/s
        self.angular_vel = 0.0  # rad/s
        self.motion_state = 'forward'
        self.start_time = self.get_clock().now()
        
        # Agricultural field parameters
        self.row_length = 20.0  # meters
        self.row_spacing = 3.0  # meters between rows
        self.current_row = 0
        self.max_rows = 4
        self.distance_traveled = 0.0
        
        self.get_logger().info('Agricultural Robot Motion Controller Started')
        
    def motion_control_loop(self):
        """Main motion control loop implementing row-following behavior"""
        cmd = Twist()
        
        current_time = self.get_clock().now()
        dt = (current_time - self.start_time).nanoseconds / 1e9
        
        if self.motion_state == 'forward':
            # Move forward along the row
            cmd.linear.x = self.linear_vel
            cmd.angular.z = 0.0
            
            self.distance_traveled += self.linear_vel * 0.1  # dt = 0.1s
            
            # Check if reached end of row
            if self.distance_traveled >= self.row_length:
                self.motion_state = 'turn'
                self.distance_traveled = 0.0
                self.get_logger().info(f'Completed row {self.current_row + 1}, turning...')
                
        elif self.motion_state == 'turn':
            # Turn to next row
            cmd.linear.x = 0.0
            cmd.angular.z = 0.5  # Turn at 0.5 rad/s
            
            # Turn for approximately 3 seconds to reach next row
            if dt > 3.0:
                self.current_row += 1
                if self.current_row >= self.max_rows:
                    self.motion_state = 'stop'
                    self.get_logger().info('Completed all rows, stopping.')
                else:
                    self.motion_state = 'forward'
                    self.start_time = current_time
                    self.get_logger().info(f'Starting row {self.current_row + 1}')
                    
        elif self.motion_state == 'stop':
            # Stop the robot
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0
            
        # Add motion uncertainty (simulating real-world conditions)
        noise_linear = np.random.normal(0, 0.01)  # Small linear velocity noise
        noise_angular = np.random.normal(0, 0.005)  # Small angular velocity noise
        
        cmd.linear.x += noise_linear
        cmd.angular.z += noise_angular
        
        # Publish command
        self.cmd_vel_pub.publish(cmd)
        
        # Log status periodically
        if int(dt) % 5 == 0 and dt > 0:
            self.get_logger().info(
                f'State: {self.motion_state}, Row: {self.current_row + 1}/{self.max_rows}, '
                f'Distance: {self.distance_traveled:.1f}m'
            )

def main(args=None):
    rclpy.init(args=args)
    
    motion_controller = MotionController()
    
    try:
        rclpy.spin(motion_controller)
    except KeyboardInterrupt:
        pass
    
    motion_controller.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()