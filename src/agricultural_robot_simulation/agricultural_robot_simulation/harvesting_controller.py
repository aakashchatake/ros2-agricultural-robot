#!/usr/bin/env python3
"""
Agricultural Robot Harvesting Controller
Based on Projects 2 & 3: Autonomous harvesting with maturity detection

This node controls the robot to:
1. Navigate through crop rows (L-shaped pattern like Project 2)
2. Detect and approach vegetables (tomatoes/aubergines)
3. Analyze maturity level (ripe/unripe/overripe)
4. Harvest using the arm and sort into carriages
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Float64, String
from sensor_msgs.msg import JointState
import math
import time


class FruitData:
    """Represents a detected fruit with maturity analysis (from Project 3)"""
    def __init__(self, fruit_type, position, maturity_level):
        self.fruit_type = fruit_type  # 'tomato' or 'aubergine'
        self.position = position       # (x, y) coordinates
        self.maturity_level = maturity_level  # 'unripe', 'ripe', 'overripe'
        self.harvested = False
    
    def __str__(self):
        return f"{self.maturity_level.upper()} {self.fruit_type} at {self.position}"


class HarvestingController(Node):
    """
    ROS2 Node for controlling agricultural robot harvesting operations
    Implements L-shaped field navigation from Project 2
    """

    def __init__(self):
        super().__init__('harvesting_controller')
        
        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.arm_pub = self.create_publisher(Float64, '/harvesting_arm_controller/command', 10)
        self.status_pub = self.create_publisher(String, '/harvesting_status', 10)
        
        # Robot state
        self.robot_x = -15.0
        self.robot_y = -8.0
        self.robot_yaw = 0.0
        
        # Harvesting statistics (like Project 2)
        self.carriages = {
            'unripe': [],
            'ripe': [],
            'overripe': []
        }
        self.total_harvested = 0
        self.analysis_data = []
        
        # Field configuration (matching our Gazebo world)
        self.crop_rows = [
            {'y': -8, 'type': 'tomato', 'x_start': -12, 'x_end': 0},
            {'y': -4, 'type': 'aubergine', 'x_start': -12, 'x_end': -3},
            {'y': 0, 'type': 'tomato', 'x_start': -12, 'x_end': -6},
            {'y': 4, 'type': 'aubergine', 'x_start': -12, 'x_end': -9}
        ]
        
        # Simulated vegetables with maturity levels (based on Gazebo world)
        self.vegetables = [
            # Row 1: Tomatoes at y=-8
            FruitData('tomato', (-12, -8), 'ripe'),
            FruitData('tomato', (-9, -8), 'ripe'),
            FruitData('tomato', (-6, -8), 'unripe'),
            FruitData('tomato', (-3, -8), 'ripe'),
            FruitData('tomato', (0, -8), 'ripe'),
            # Row 2: Aubergines at y=-4
            FruitData('aubergine', (-12, -4), 'ripe'),
            FruitData('aubergine', (-9, -4), 'ripe'),
            FruitData('aubergine', (-6, -4), 'unripe'),
            FruitData('aubergine', (-3, -4), 'ripe'),
            # Row 3: Tomatoes at y=0
            FruitData('tomato', (-12, 0), 'ripe'),
            FruitData('tomato', (-9, 0), 'ripe'),
            FruitData('tomato', (-6, 0), 'ripe'),
            # Row 4: Aubergines at y=4
            FruitData('aubergine', (-12, 4), 'ripe'),
            FruitData('aubergine', (-9, 4), 'ripe'),
        ]
        
        # Navigation state
        self.current_waypoint = 0
        self.waypoints = self._generate_waypoints()
        self.harvesting_in_progress = False
        self.arm_position = 0.0
        
        # Timers
        self.control_timer = self.create_timer(0.1, self.control_loop)
        self.status_timer = self.create_timer(1.0, self.publish_status)
        
        self.get_logger().info("=" * 60)
        self.get_logger().info("🌾 AGRICULTURAL HARVESTING ROBOT INITIALIZED 🌾")
        self.get_logger().info("=" * 60)
        self.get_logger().info(f"Field has {len(self.crop_rows)} crop rows")
        self.get_logger().info(f"Total vegetables to harvest: {len(self.vegetables)}")
        self.get_logger().info("Starting harvesting operation...")
        self.get_logger().info("=" * 60)

    def _generate_waypoints(self):
        """Generate L-shaped navigation waypoints through crop rows (like Project 2)"""
        waypoints = []
        
        # Start position
        waypoints.append((-15, -8, 'start'))
        
        # Navigate through each row
        for i, row in enumerate(self.crop_rows):
            y = row['y']
            x_start = row['x_start']
            x_end = row['x_end']
            crop_type = row['type']
            
            if i % 2 == 0:  # Even rows: go left to right
                waypoints.append((x_start - 1, y, f'approach_row_{i+1}'))
                # Add harvesting points along the row
                x = x_start
                while x <= x_end:
                    waypoints.append((x, y, f'harvest_{crop_type}'))
                    x += 3  # Every 3 meters
                waypoints.append((x_end + 1, y, f'end_row_{i+1}'))
            else:  # Odd rows: go right to left
                waypoints.append((x_end + 1, y, f'approach_row_{i+1}'))
                x = x_end
                while x >= x_start:
                    waypoints.append((x, y, f'harvest_{crop_type}'))
                    x -= 3
                waypoints.append((x_start - 1, y, f'end_row_{i+1}'))
            
            # Transition to next row
            if i < len(self.crop_rows) - 1:
                next_y = self.crop_rows[i + 1]['y']
                waypoints.append((waypoints[-1][0], (y + next_y) / 2, 'transition'))
        
        # Return to warehouse (collection bins)
        waypoints.append((5, 0, 'return_to_base'))
        waypoints.append((10, 0, 'at_warehouse'))
        
        return waypoints

    def control_loop(self):
        """Main control loop for navigation and harvesting"""
        if self.current_waypoint >= len(self.waypoints):
            # Harvesting complete
            self.stop_robot()
            self.print_harvest_report()
            self.control_timer.cancel()
            return
        
        target_x, target_y, action = self.waypoints[self.current_waypoint]
        
        # Calculate distance and angle to target
        dx = target_x - self.robot_x
        dy = target_y - self.robot_y
        distance = math.sqrt(dx * dx + dy * dy)
        target_angle = math.atan2(dy, dx)
        angle_diff = self._normalize_angle(target_angle - self.robot_yaw)
        
        cmd = Twist()
        
        if distance < 0.3:
            # Reached waypoint
            if 'harvest' in action:
                self.perform_harvesting(action)
            
            self.current_waypoint += 1
            progress = (self.current_waypoint / len(self.waypoints)) * 100
            self.get_logger().info(f"📍 Waypoint {self.current_waypoint}/{len(self.waypoints)} "
                                   f"({progress:.1f}%) - {action}")
        else:
            # Navigate to waypoint
            if abs(angle_diff) > 0.2:
                # Turn towards target
                cmd.angular.z = 0.5 if angle_diff > 0 else -0.5
                cmd.linear.x = 0.1
            else:
                # Move forward
                cmd.linear.x = min(0.5, distance)
                cmd.angular.z = angle_diff * 0.5
        
        # Simulate robot movement
        self.robot_x += cmd.linear.x * math.cos(self.robot_yaw) * 0.1
        self.robot_y += cmd.linear.x * math.sin(self.robot_yaw) * 0.1
        self.robot_yaw += cmd.angular.z * 0.1
        self.robot_yaw = self._normalize_angle(self.robot_yaw)
        
        self.cmd_vel_pub.publish(cmd)

    def perform_harvesting(self, action):
        """Harvest vegetables near current position (like Project 2 & 3)"""
        scan_range = 2.0  # Detection range in meters
        
        for veg in self.vegetables:
            if veg.harvested:
                continue
            
            # Check if vegetable is within range
            dx = veg.position[0] - self.robot_x
            dy = veg.position[1] - self.robot_y
            dist = math.sqrt(dx * dx + dy * dy)
            
            if dist <= scan_range:
                # Perform maturity analysis (from Project 2)
                maturity = self.analyze_maturity(veg)
                
                # Actuate harvesting arm
                self.actuate_arm()
                
                # Sort into appropriate carriage
                self.carriages[maturity].append(veg)
                veg.harvested = True
                self.total_harvested += 1
                
                # Log harvest
                emoji = '🍅' if veg.fruit_type == 'tomato' else '🍆'
                status_emoji = {'ripe': '✅', 'unripe': '⏳', 'overripe': '⚠️'}
                self.get_logger().info(
                    f"  {emoji} Harvested {veg.maturity_level.upper()} {veg.fruit_type} "
                    f"{status_emoji.get(maturity, '')} → {maturity} carriage"
                )
                
                # Record analysis data
                self.analysis_data.append({
                    'type': veg.fruit_type,
                    'position': veg.position,
                    'maturity': maturity,
                    'timestamp': time.time()
                })

    def analyze_maturity(self, fruit):
        """
        Analyze fruit maturity level (based on Project 2 & 3 logic)
        In real implementation, this would use camera + ML
        """
        # For simulation, use the pre-assigned maturity level
        return fruit.maturity_level

    def actuate_arm(self):
        """Move harvesting arm to pick fruit"""
        # Lower arm
        arm_cmd = Float64()
        arm_cmd.data = -0.5
        self.arm_pub.publish(arm_cmd)
        
        # Wait briefly
        time.sleep(0.1)
        
        # Raise arm
        arm_cmd.data = 0.0
        self.arm_pub.publish(arm_cmd)

    def stop_robot(self):
        """Stop all robot motion"""
        cmd = Twist()
        self.cmd_vel_pub.publish(cmd)

    def publish_status(self):
        """Publish current harvesting status"""
        msg = String()
        msg.data = (
            f"Harvested: {self.total_harvested}/{len(self.vegetables)} | "
            f"Ripe: {len(self.carriages['ripe'])} | "
            f"Unripe: {len(self.carriages['unripe'])} | "
            f"Progress: {(self.current_waypoint/len(self.waypoints))*100:.0f}%"
        )
        self.status_pub.publish(msg)

    def print_harvest_report(self):
        """Print final harvest report (like Project 2)"""
        self.get_logger().info("")
        self.get_logger().info("=" * 60)
        self.get_logger().info("🌾 HARVESTING OPERATION COMPLETE 🌾")
        self.get_logger().info("=" * 60)
        self.get_logger().info("")
        self.get_logger().info("📊 HARVEST SUMMARY:")
        self.get_logger().info(f"  Total vegetables harvested: {self.total_harvested}")
        self.get_logger().info("")
        self.get_logger().info("📦 CARRIAGE CONTENTS:")
        
        # Ripe carriage
        ripe_count = len(self.carriages['ripe'])
        self.get_logger().info(f"  ✅ RIPE Carriage: {ripe_count} items")
        for veg in self.carriages['ripe']:
            emoji = '🍅' if veg.fruit_type == 'tomato' else '🍆'
            self.get_logger().info(f"     {emoji} {veg}")
        
        # Unripe carriage
        unripe_count = len(self.carriages['unripe'])
        self.get_logger().info(f"  ⏳ UNRIPE Carriage: {unripe_count} items")
        for veg in self.carriages['unripe']:
            emoji = '🍅' if veg.fruit_type == 'tomato' else '🍆'
            self.get_logger().info(f"     {emoji} {veg}")
        
        # Overripe carriage
        overripe_count = len(self.carriages['overripe'])
        self.get_logger().info(f"  ⚠️  OVERRIPE Carriage: {overripe_count} items")
        
        self.get_logger().info("")
        self.get_logger().info("📍 DELIVERY STATUS:")
        self.get_logger().info("  Robot has returned to warehouse with harvest")
        self.get_logger().info("  Ready for unloading at collection bins")
        self.get_logger().info("")
        self.get_logger().info("=" * 60)

    def _normalize_angle(self, angle):
        """Normalize angle to [-pi, pi]"""
        while angle > math.pi:
            angle -= 2 * math.pi
        while angle < -math.pi:
            angle += 2 * math.pi
        return angle


def main(args=None):
    rclpy.init(args=args)
    
    print("\n" + "=" * 60)
    print("   🚜 AGRICULTURAL ROBOT HARVESTING SYSTEM 🚜")
    print("   Based on Projects 2 & 3: Fruit Harvesting Robot")
    print("=" * 60 + "\n")
    
    node = HarvestingController()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        print("\nHarvesting operation interrupted by user")
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
