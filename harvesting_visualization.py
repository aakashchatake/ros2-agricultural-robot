#!/usr/bin/env python3
"""
Agricultural Robot Farm Harvesting Visualization
Based on Projects 2 & 3: Shows robot moving through farm and harvesting vegetables

This creates a visual simulation using pygame to demonstrate the harvesting robot
navigating the farm and collecting ripe vegetables (tomatoes and aubergines).
"""

import argparse
import math
import time
import sys

import pygame

# Initialize pygame
pygame.init()

# Screen dimensions (representing 60x40m field)
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
SCALE = 20  # pixels per meter

# Colors
SOIL_BROWN = (139, 90, 43)
GREEN = (34, 139, 34)
DARK_GREEN = (0, 100, 0)
RED = (255, 0, 0)          # Ripe tomato
LIGHT_RED = (255, 100, 100)  # Slightly unripe
GREEN_TOMATO = (144, 238, 144)  # Unripe tomato
PURPLE = (128, 0, 128)     # Ripe aubergine
LIGHT_PURPLE = (200, 150, 200)  # Unripe aubergine
ROBOT_BLUE = (0, 100, 200)
ROBOT_YELLOW = (255, 200, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BROWN = (139, 69, 19)
BIN_GREEN = (0, 200, 0)
BIN_YELLOW = (255, 255, 0)

# World to screen conversion
def world_to_screen(x, y):
    """Convert world coordinates to screen pixels"""
    screen_x = int((x + 20) * SCALE)  # Offset to center the field
    screen_y = int(SCREEN_HEIGHT - (y + 15) * SCALE)  # Flip Y axis
    return screen_x, screen_y

class Vegetable:
    """Represents a vegetable in the field"""
    def __init__(self, x, y, veg_type, maturity):
        self.x = x
        self.y = y
        self.veg_type = veg_type  # 'tomato' or 'aubergine'
        self.maturity = maturity  # 'unripe', 'ripe', 'overripe'
        self.harvested = False
        self.harvest_time = None
    
    def get_color(self):
        if self.harvested:
            return None
        if self.veg_type == 'tomato':
            if self.maturity == 'ripe':
                return RED
            elif self.maturity == 'unripe':
                return GREEN_TOMATO
            else:
                return LIGHT_RED
        else:  # aubergine
            if self.maturity == 'ripe':
                return PURPLE
            elif self.maturity == 'unripe':
                return LIGHT_PURPLE
            else:
                return PURPLE
    
    def draw(self, screen):
        if self.harvested:
            return
        color = self.get_color()
        sx, sy = world_to_screen(self.x, self.y)
        if self.veg_type == 'tomato':
            pygame.draw.circle(screen, color, (sx, sy), 8)
            pygame.draw.circle(screen, DARK_GREEN, (sx, sy - 8), 4)  # stem
        else:  # aubergine
            pygame.draw.ellipse(screen, color, (sx - 5, sy - 12, 10, 24))
            pygame.draw.circle(screen, DARK_GREEN, (sx, sy - 14), 4)  # stem

class Plant:
    """Represents a plant (without fruit - just leaves)"""
    def __init__(self, x, y, plant_type):
        self.x = x
        self.y = y
        self.plant_type = plant_type
    
    def draw(self, screen):
        sx, sy = world_to_screen(self.x, self.y)
        # Draw plant stake/stem
        pygame.draw.rect(screen, BROWN, (sx - 2, sy - 30, 4, 30))
        # Draw leaves
        pygame.draw.circle(screen, GREEN, (sx, sy - 35), 15)
        pygame.draw.circle(screen, DARK_GREEN, (sx - 5, sy - 30), 10)
        pygame.draw.circle(screen, DARK_GREEN, (sx + 5, sy - 30), 10)

class Robot:
    """Agricultural harvesting robot"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = 0  # radians
        self.speed = 0.08  # m per frame
        self.turn_speed = 0.05
        self.arm_angle = 0
        self.arm_extended = False
        
        # Carriages
        self.carriages = {'ripe': [], 'unripe': [], 'overripe': []}
    
    def move_to(self, target_x, target_y):
        """Move robot towards target position"""
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance < 0.3:
            return True  # Reached target
        
        target_angle = math.atan2(dy, dx)
        angle_diff = target_angle - self.angle
        
        # Normalize angle
        while angle_diff > math.pi:
            angle_diff -= 2 * math.pi
        while angle_diff < -math.pi:
            angle_diff += 2 * math.pi
        
        # Turn towards target
        if abs(angle_diff) > 0.1:
            self.angle += self.turn_speed if angle_diff > 0 else -self.turn_speed
        else:
            # Move forward
            self.x += self.speed * math.cos(self.angle)
            self.y += self.speed * math.sin(self.angle)
        
        return False
    
    def harvest(self, vegetable):
        """Harvest a vegetable and sort it"""
        vegetable.harvested = True
        vegetable.harvest_time = time.time()
        self.carriages[vegetable.maturity].append(vegetable)
        self.arm_extended = True
    
    def draw(self, screen):
        sx, sy = world_to_screen(self.x, self.y)
        
        # Robot body (rectangle rotated)
        body_length = 40
        body_width = 24
        
        # Calculate corners
        cos_a = math.cos(self.angle)
        sin_a = math.sin(self.angle)
        
        corners = [
            (sx + cos_a * body_length/2 - sin_a * body_width/2,
             sy - sin_a * body_length/2 - cos_a * body_width/2),
            (sx + cos_a * body_length/2 + sin_a * body_width/2,
             sy - sin_a * body_length/2 + cos_a * body_width/2),
            (sx - cos_a * body_length/2 + sin_a * body_width/2,
             sy + sin_a * body_length/2 + cos_a * body_width/2),
            (sx - cos_a * body_length/2 - sin_a * body_width/2,
             sy + sin_a * body_length/2 - cos_a * body_width/2),
        ]
        
        # Draw robot body
        pygame.draw.polygon(screen, ROBOT_BLUE, corners)
        pygame.draw.polygon(screen, WHITE, corners, 2)
        
        # Draw wheels
        wheel_positions = [
            (0.35, 0.4), (0.35, -0.4), (-0.35, 0.4), (-0.35, -0.4)
        ]
        for wx, wy in wheel_positions:
            wheel_x = sx + (cos_a * wx - sin_a * wy) * body_length
            wheel_y = sy - (sin_a * wx + cos_a * wy) * body_length
            pygame.draw.circle(screen, BLACK, (int(wheel_x), int(wheel_y)), 6)
        
        # Draw harvesting arm
        arm_length = 30 if self.arm_extended else 15
        arm_x = sx + cos_a * (body_length/2 + arm_length)
        arm_y = sy - sin_a * (body_length/2 + arm_length)
        pygame.draw.line(screen, ROBOT_YELLOW, 
                        (sx + cos_a * body_length/2, sy - sin_a * body_length/2),
                        (int(arm_x), int(arm_y)), 4)
        pygame.draw.circle(screen, ROBOT_YELLOW, (int(arm_x), int(arm_y)), 6)
        
        # Reset arm
        if self.arm_extended:
            self.arm_extended = False

class HarvestingSimulation:
    """Main simulation class"""
    def __init__(self, auto_loop=False, loop_delay=5.0):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("🚜 Agricultural Robot Harvesting Simulation - Project 5")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.title_font = pygame.font.Font(None, 36)
        self.auto_loop = auto_loop
        self.loop_delay = loop_delay
        self.setup_simulation_state()

    def setup_simulation_state(self):
        """Reset all mutable simulation state so demo can be replayed"""
        self.robot = Robot(-15, -8)
        self.plants = []
        self.vegetables = []
        self.create_farm()
        self.waypoints = self.generate_waypoints()
        self.current_waypoint = 0
        self.start_time = time.time()
        self.harvesting_active = True
        self.demo_complete = False
        self.demo_complete_time = None
        
    def create_farm(self):
        """Create the farm with plants and vegetables"""
        # Row 1: Tomatoes at y=-8
        row_y = -8
        for x in [-12, -9, -6, -3, 0]:
            self.plants.append(Plant(x, row_y, 'tomato'))
        self.vegetables.extend([
            Vegetable(-12, -8, 'tomato', 'ripe'),
            Vegetable(-9, -8, 'tomato', 'ripe'),
            Vegetable(-6, -8, 'tomato', 'unripe'),
            Vegetable(-3, -8, 'tomato', 'ripe'),
            Vegetable(0, -8, 'tomato', 'ripe'),
        ])
        
        # Row 2: Aubergines at y=-4
        row_y = -4
        for x in [-12, -9, -6, -3]:
            self.plants.append(Plant(x, row_y, 'aubergine'))
        self.vegetables.extend([
            Vegetable(-12, -4, 'aubergine', 'ripe'),
            Vegetable(-9, -4, 'aubergine', 'ripe'),
            Vegetable(-6, -4, 'aubergine', 'unripe'),
            Vegetable(-3, -4, 'aubergine', 'ripe'),
        ])
        
        # Row 3: Tomatoes at y=0
        row_y = 0
        for x in [-12, -9, -6]:
            self.plants.append(Plant(x, row_y, 'tomato'))
        self.vegetables.extend([
            Vegetable(-12, 0, 'tomato', 'ripe'),
            Vegetable(-9, 0, 'tomato', 'ripe'),
            Vegetable(-6, 0, 'tomato', 'ripe'),
        ])
        
        # Row 4: Aubergines at y=4
        row_y = 4
        for x in [-12, -9]:
            self.plants.append(Plant(x, row_y, 'aubergine'))
        self.vegetables.extend([
            Vegetable(-12, 4, 'aubergine', 'ripe'),
            Vegetable(-9, 4, 'aubergine', 'ripe'),
        ])
    
    def generate_waypoints(self):
        """Generate L-shaped navigation path through crop rows"""
        waypoints = [
            (-15, -8),   # Start
            (-12, -8),   # Row 1 start
            (-9, -8),
            (-6, -8),
            (-3, -8),
            (0, -8),     # Row 1 end
            (0, -6),     # Transition
            (0, -4),     # Row 2 start (reverse)
            (-3, -4),
            (-6, -4),
            (-9, -4),
            (-12, -4),   # Row 2 end
            (-12, -2),   # Transition
            (-12, 0),    # Row 3 start
            (-9, 0),
            (-6, 0),     # Row 3 end
            (-6, 2),     # Transition
            (-6, 4),     # Row 4 start (partial)
            (-9, 4),
            (-12, 4),    # Row 4 end
            (-12, 2),    # Return path
            (-5, 2),
            (5, 0),      # To warehouse
            (10, 0),     # At warehouse
        ]
        return waypoints
    
    def check_nearby_vegetables(self):
        """Check for vegetables near the robot and harvest them"""
        for veg in self.vegetables:
            if veg.harvested:
                continue
            dx = veg.x - self.robot.x
            dy = veg.y - self.robot.y
            dist = math.sqrt(dx*dx + dy*dy)
            if dist < 1.5:  # Within harvesting range
                self.robot.harvest(veg)
    
    def draw_background(self):
        """Draw the farm background"""
        self.screen.fill(SOIL_BROWN)
        
        # Draw crop rows (darker soil)
        for row_y in [-8, -4, 0, 4]:
            sx1, sy1 = world_to_screen(-15, row_y - 0.5)
            sx2, sy2 = world_to_screen(5, row_y + 0.5)
            pygame.draw.rect(self.screen, (100, 60, 30), 
                           (sx1, min(sy1, sy2), sx2-sx1, abs(sy2-sy1)))
        
        # Draw warehouse
        wx, wy = world_to_screen(15, 3)
        pygame.draw.rect(self.screen, (139, 90, 43), (wx-60, wy, 120, 100))
        pygame.draw.rect(self.screen, BROWN, (wx-60, wy, 120, 100), 3)
        
        # Draw warehouse label
        label = self.font.render("WAREHOUSE", True, WHITE)
        self.screen.blit(label, (wx - 40, wy + 40))
        
        # Draw collection bins
        bx1, by1 = world_to_screen(10, -3)
        pygame.draw.rect(self.screen, BIN_GREEN, (bx1-15, by1-15, 30, 30))
        pygame.draw.rect(self.screen, WHITE, (bx1-15, by1-15, 30, 30), 2)
        
        bx2, by2 = world_to_screen(10, 3)
        pygame.draw.rect(self.screen, BIN_YELLOW, (bx2-15, by2-15, 30, 30))
        pygame.draw.rect(self.screen, WHITE, (bx2-15, by2-15, 30, 30), 2)
        
        # Bin labels
        label1 = self.font.render("RIPE", True, WHITE)
        label2 = self.font.render("UNRIPE", True, BLACK)
        self.screen.blit(label1, (bx1-12, by1-5))
        self.screen.blit(label2, (bx2-20, by2-5))
        
        # Draw fence
        pygame.draw.rect(self.screen, BROWN, 
                        (world_to_screen(-18, 10)[0], world_to_screen(-18, 10)[1], 
                         world_to_screen(12, 10)[0] - world_to_screen(-18, 10)[0], 8))
        pygame.draw.rect(self.screen, BROWN,
                        (world_to_screen(-18, -10)[0], world_to_screen(-18, -10)[1],
                         world_to_screen(12, -10)[0] - world_to_screen(-18, -10)[0], 8))
    
    def draw_stats(self):
        """Draw harvesting statistics"""
        # Title
        title = self.title_font.render("🚜 Agricultural Robot Harvesting Demo", True, WHITE)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 10))
        
        # Stats panel
        panel_x = 10
        panel_y = 50
        pygame.draw.rect(self.screen, (50, 50, 50), (panel_x, panel_y, 250, 180))
        pygame.draw.rect(self.screen, WHITE, (panel_x, panel_y, 250, 180), 2)
        
        elapsed = time.time() - self.start_time
        total_veg = len(self.vegetables)
        harvested = sum(1 for v in self.vegetables if v.harvested)
        ripe_count = len(self.robot.carriages['ripe'])
        unripe_count = len(self.robot.carriages['unripe'])
        
        stats = [
            f"Time: {elapsed:.1f}s",
            f"Progress: {harvested}/{total_veg}",
            f"",
            "📦 Carriages:",
            f"  ✅ Ripe: {ripe_count}",
            f"  ⏳ Unripe: {unripe_count}",
            f"",
            f"Waypoint: {self.current_waypoint}/{len(self.waypoints)}"
        ]
        
        y = panel_y + 10
        for stat in stats:
            text = self.font.render(stat, True, WHITE)
            self.screen.blit(text, (panel_x + 10, y))
            y += 20
        
        # Legend
        legend_x = SCREEN_WIDTH - 200
        legend_y = 50
        pygame.draw.rect(self.screen, (50, 50, 50), (legend_x, legend_y, 190, 150))
        pygame.draw.rect(self.screen, WHITE, (legend_x, legend_y, 190, 150), 2)
        
        legend_items = [
            ("Legend:", WHITE),
            ("● Ripe Tomato", RED),
            ("● Unripe Tomato", GREEN_TOMATO),
            ("● Ripe Aubergine", PURPLE),
            ("● Unripe Aubergine", LIGHT_PURPLE),
            ("▬ Robot", ROBOT_BLUE),
        ]
        
        y = legend_y + 10
        for text, color in legend_items:
            rendered = self.font.render(text, True, color)
            self.screen.blit(rendered, (legend_x + 10, y))
            y += 22
    
    def run(self):
        """Main simulation loop"""
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key in (pygame.K_r, pygame.K_SPACE):
                        # Reset simulation while keeping window/resources alive
                        self.setup_simulation_state()
            
            # Update robot position
            if self.current_waypoint < len(self.waypoints):
                target = self.waypoints[self.current_waypoint]
                if self.robot.move_to(target[0], target[1]):
                    self.current_waypoint += 1
                    # Check for nearby vegetables at each waypoint
                    self.check_nearby_vegetables()
            elif self.harvesting_active:
                self.harvesting_active = False
                self.demo_complete = True
                self.demo_complete_time = time.time()
                print("\n" + "="*50)
                print("🌾 HARVESTING COMPLETE!")
                print("="*50)
                print(f"Ripe vegetables: {len(self.robot.carriages['ripe'])}")
                print(f"Unripe vegetables: {len(self.robot.carriages['unripe'])}")
                print(f"Total: {sum(1 for v in self.vegetables if v.harvested)}")
                print("="*50)
            elif self.demo_complete and self.auto_loop:
                if time.time() - self.demo_complete_time >= self.loop_delay:
                    self.setup_simulation_state()
            
            # Draw everything
            self.draw_background()
            
            # Draw plants first (behind vegetables)
            for plant in self.plants:
                plant.draw(self.screen)
            
            # Draw vegetables
            for veg in self.vegetables:
                veg.draw(self.screen)
            
            # Draw robot
            self.robot.draw(self.screen)
            
            # Draw stats
            self.draw_stats()
            
            # Instructions
            instr_text = "Press ESC to quit, SPACE/R to restart"
            instr = self.font.render(instr_text, True, WHITE)
            self.screen.blit(instr, (SCREEN_WIDTH//2 - instr.get_width()//2, SCREEN_HEIGHT - 30))

            if self.demo_complete:
                self.draw_completion_banner()
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()

    def draw_completion_banner(self):
        """Overlay banner prompting user to rerun the demo"""
        banner_width = 500
        banner_height = 140
        x = SCREEN_WIDTH//2 - banner_width//2
        y = SCREEN_HEIGHT//2 - banner_height//2
        overlay = pygame.Surface((banner_width, banner_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        self.screen.blit(overlay, (x, y))
        pygame.draw.rect(self.screen, WHITE, (x, y, banner_width, banner_height), 3)
        lines = [
            "Harvest complete!",
            "Robot docked at warehouse.",
            "Press SPACE or 'R' to rerun",
            "(or enable --auto-loop)",
        ]
        for i, text in enumerate(lines):
            color = WHITE if i == 0 else WHITE
            rendered = self.title_font.render(text, True, color) if i == 0 else self.font.render(text, True, WHITE)
            self.screen.blit(rendered, (SCREEN_WIDTH//2 - rendered.get_width()//2, y + 20 + i*30))

def parse_args():
    parser = argparse.ArgumentParser(description="Animated harvesting demo (pygame)")
    parser.add_argument(
        "--auto-loop",
        action="store_true",
        help="Automatically restart the demo a few seconds after completion",
    )
    parser.add_argument(
        "--loop-delay",
        type=float,
        default=5.0,
        help="Seconds to wait before auto-restart when --auto-loop is enabled",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    print("\n" + "="*60)
    print("🚜 AGRICULTURAL ROBOT HARVESTING SIMULATION 🚜")
    print("Based on Projects 2 & 3: Fruit Harvesting Robot")
    print("="*60)
    print("\nStarting visual simulation...")
    print("The robot will navigate the farm and harvest vegetables.")
    print("\nControls:")
    print("  ESC         - Quit")
    print("  SPACE or R  - Restart simulation")
    if args.auto_loop:
        print(f"  Auto-loop   - Enabled (delay {args.loop_delay:.1f}s)")
    print("="*60 + "\n")
    
    sim = HarvestingSimulation(auto_loop=args.auto_loop, loop_delay=args.loop_delay)
    sim.run()

if __name__ == '__main__':
    main()
