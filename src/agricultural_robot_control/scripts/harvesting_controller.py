#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Image, JointState
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32, Bool
import numpy as np
import cv2
from cv_bridge import CvBridge

class HarvestingController(Node):
    def __init__(self):
        super().__init__('harvesting_controller')
        
        # Subscribers
        self.lidar_sub = self.create_subscription(
            LaserScan, 'scan', self.lidar_callback, 10
        )
        self.camera_sub = self.create_subscription(
            Image, 'camera/image_raw', self.camera_callback, 10
        )
        
        # Publishers
        self.arm_position_pub = self.create_publisher(Float32, 'harvesting_arm_position', 10)
        self.harvest_status_pub = self.create_publisher(Bool, 'harvest_detected', 10)
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        
        # CV Bridge for image processing
        self.bridge = CvBridge()
        
        # Harvesting parameters
        self.crop_detection_distance = 1.5  # meters
        self.harvest_threshold_area = 500  # pixels
        self.arm_position = 0.0  # radians
        self.harvesting_active = False
        
        # Crop detection parameters
        self.green_lower = np.array([40, 50, 50])  # HSV lower bound for green
        self.green_upper = np.array([80, 255, 255])  # HSV upper bound for green
        
        self.get_logger().info('Harvesting Controller Started')
        
    def lidar_callback(self, msg):
        """Process LIDAR data for crop row detection and obstacle avoidance"""
        ranges = np.array(msg.ranges)
        
        # Replace inf values with max range
        ranges[np.isinf(ranges)] = msg.range_max
        
        # Check front sector (±30 degrees) for obstacles
        front_sector_size = len(ranges) // 6  # ±30 degrees
        front_ranges = ranges[-front_sector_size//2:] if front_sector_size > 0 else ranges[:front_sector_size//2]
        
        # Detect potential crops (objects at moderate distance)
        crop_candidates = []
        for i, distance in enumerate(ranges):
            if 0.5 < distance < self.crop_detection_distance:
                angle = msg.angle_min + i * msg.angle_increment
                crop_candidates.append((distance, angle))
        
        # Log crop detection
        if len(crop_candidates) > 5:  # Multiple detections suggest crop row
            self.get_logger().info(f'Detected {len(crop_candidates)} potential crops')
            
            # Activate harvesting if not already active
            if not self.harvesting_active:
                self.start_harvesting()
        
    def camera_callback(self, msg):
        """Process camera image for mature crop detection"""
        try:
            # Convert ROS image to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
            
            # Convert to HSV for better color detection
            hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
            
            # Create mask for green crops
            green_mask = cv2.inRange(hsv, self.green_lower, self.green_upper)
            
            # Find contours (potential crops)
            contours, _ = cv2.findContours(green_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            mature_crops_detected = False
            
            for contour in contours:
                area = cv2.contourArea(contour)
                
                if area > self.harvest_threshold_area:
                    # Large green area detected - potentially mature crop
                    mature_crops_detected = True
                    
                    # Get bounding rectangle
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Simple maturity check based on color intensity
                    roi = hsv[y:y+h, x:x+w]
                    mean_saturation = np.mean(roi[:,:,1])
                    
                    if mean_saturation > 100:  # High saturation suggests maturity
                        self.get_logger().info(f'Mature crop detected at ({x}, {y}) with area {area}')
                        self.activate_harvesting_arm()
            
            # Publish harvest detection status
            harvest_msg = Bool()
            harvest_msg.data = mature_crops_detected
            self.harvest_status_pub.publish(harvest_msg)
            
        except Exception as e:
            self.get_logger().error(f'Error processing camera image: {str(e)}')
    
    def start_harvesting(self):
        """Start the harvesting sequence"""
        self.harvesting_active = True
        self.get_logger().info('Starting harvesting sequence')
        
        # Slow down the robot for precise harvesting
        cmd = Twist()
        cmd.linear.x = 0.2  # Reduced speed
        cmd.angular.z = 0.0
        self.cmd_vel_pub.publish(cmd)
        
    def activate_harvesting_arm(self):
        """Activate the harvesting arm to collect crops"""
        # Move arm to harvesting position
        self.arm_position = 1.0  # Extend arm
        
        arm_msg = Float32()
        arm_msg.data = self.arm_position
        self.arm_position_pub.publish(arm_msg)
        
        self.get_logger().info('Harvesting arm activated')
        
        # Create timer to retract arm after harvesting
        self.create_timer(2.0, self.retract_arm)  # Retract after 2 seconds
        
    def retract_arm(self):
        """Retract the harvesting arm"""
        self.arm_position = 0.0  # Retract arm
        
        arm_msg = Float32()
        arm_msg.data = self.arm_position
        self.arm_position_pub.publish(arm_msg)
        
        self.get_logger().info('Harvesting arm retracted')
        
        # Resume normal speed
        cmd = Twist()
        cmd.linear.x = 0.5
        cmd.angular.z = 0.0
        self.cmd_vel_pub.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    
    harvesting_controller = HarvestingController()
    
    try:
        rclpy.spin(harvesting_controller)
    except KeyboardInterrupt:
        pass
    
    harvesting_controller.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()