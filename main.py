import pygame
import sys
import copy
from celestial import CelestialBody
from physics import calculate_gravitational_pull, check_collision

pygame.init()

# Cinematic Aesthetic Constants
WIDTH, HEIGHT = 900, 900  # Expanded canvas size
FPS = 60
BG_COLOR = (8, 8, 12)    # Dark moody space depth

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Solar System Sandbox Engine")
clock = pygame.time.Clock()

def forecast_trajectory(start_x, start_y, vx, vy, existing_bodies, steps=240):
    """Simulates a lightweight parallel timeline to project where the planet will go."""
    # Create a dummy test body
    test_planet = CelestialBody(start_x, start_y, radius=4, mass=10, color=(0,0,0), vx=vx, vy=vy)
    
    # Deep copy existing items so we don't accidentally move the real stars/planets
    sim_bodies = [copy.copy(b) for b in existing_bodies]
    
    points = []
    # Project forward across multiple frames
    for _ in range(0, steps, 2):  # Step by 2 to make computation faster
        fx_total, fy_total = 0.0, 0.0
        for body in sim_bodies:
            fx, fy = calculate_gravitational_pull(test_planet, body)
            fx_total += fx
            fy_total += fy
            
        ax = fx_total / test_planet.mass
        ay = fy_total / test_planet.mass
        test_planet.vx += ax
        test_planet.vy += ay
        test_planet.x += test_planet.vx
        test_planet.y += test_planet.vy
        
        # Break out early if it gets swallowed up or shoots completely away
        if abs(test_planet.x) > WIDTH*2 or abs(test_planet.y) > HEIGHT*2:
            break
            
        points.append((int(test_planet.x), int(test_planet.y)))
    return points

def main():
    bodies = []

    # Dynamic Star: Glowing golden core
    sun = CelestialBody(x=WIDTH//2, y=HEIGHT//2, radius=24, mass=15000, color=(255, 190, 60), is_star=True)
    bodies.append(sun)

    mouse_down = False
    start_pos = (0, 0)
    
    # Planet customization cycling colors
    color_palette = [
        (70, 160, 240),   # Oceanic Cyan
        (230, 90, 90),    # Crimson Terrestrial
        (140, 220, 120),  # Emerald Gas
        (200, 130, 230)   # Nebula Purple
    ]
    current_color_idx = 0

    running = True
    while running:
        clock.tick(FPS)
        current_mouse_pos = pygame.mouse.get_pos()
        
        # Velocity vector calculation from mouse drag
        vx_preview, vy_preview = 0.0, 0.0
        if mouse_down:
            vx_preview = (start_pos[0] - current_mouse_pos[0]) / 15.0
            vy_preview = (start_pos[1] - current_mouse_pos[1]) / 15.0

        # --- EVENT CAPTURE ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_c:
                    bodies = [sun]  # Purge sandbox back to standard state
                elif event.key == pygame.K_SPACE:
                    # Cycle through planet aesthetic colors!
                    current_color_idx = (current_color_idx + 1) % len(color_palette)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_down = True
                    start_pos = event.pos
            
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and mouse_down:
                    mouse_down = False
                    
                    new_planet = CelestialBody(
                        x=start_pos[0], y=start_pos[1], 
                        radius=7, mass=12, 
                        color=color_palette[current_color_idx], 
                        vx=vx_preview, vy=vy_preview
                    )
                    bodies.append(new_planet)

        # --- GRAV ENGINE CORE ---
        forces = {body: [0.0, 0.0] for body in bodies}
        for i in range(len(bodies)):
            for j in range(i + 1, len(bodies)):
                fx, fy = calculate_gravitational_pull(bodies[i], bodies[j])
                forces[bodies[i]][0] += fx
                forces[bodies[i]][1] += fy
                forces[bodies[j]][0] -= fx
                forces[bodies[j]][1] -= fy

        # --- KINEMATICS MOVEMENT ---
        for body in bodies:
            if body.is_star:
                continue
            ax = forces[body][0] / body.mass
            ay = forces[body][1] / body.mass
            body.vx += ax
            body.vy += ay
            body.update_position()

        # --- COLLISION INTEGRITY & DISPOSAL ---
        dead_bodies = set()
        for i in range(len(bodies)):
            for j in range(i + 1, len(bodies)):
                if check_collision(bodies[i], bodies[j]):
                    if bodies[i].mass >= bodies[j].mass:
                        dead_bodies.add(bodies[j])
                        bodies[i].radius = min(bodies[i].radius + 0.8, 60)
                    else:
                        dead_bodies.add(bodies[i])
                        bodies[j].radius = min(bodies[j].radius + 0.8, 60)

        # Out-of-bounds safety net
        PADDING = 1200
        for body in bodies:
            if body.is_star:
                continue
            if not (-PADDING < body.x < WIDTH + PADDING and -PADDING < body.y < HEIGHT + PADDING):
                dead_bodies.add(body)

        bodies = [b for b in bodies if b not in dead_bodies]

        # --- RENDERING ENGINE ---
        screen.fill(BG_COLOR)
        
        # Render celestial objects
        for body in bodies:
            body.draw(screen)
            
        # Draw Trajectory Projection Guide Lines while aiming slingshot
        if mouse_down:
            predicted_path = forecast_trajectory(start_x=start_pos[0], start_y=start_pos[1], vx=vx_preview, vy=vy_preview, existing_bodies=bodies)
            if len(predicted_path) > 1:
                # Draw a sleek dotted/dashed trail forecasting the orbit line
                for pt_idx in range(0, len(predicted_path) - 1, 2):
                    pygame.draw.line(screen, (100, 100, 130), predicted_path[pt_idx], predicted_path[pt_idx+1], 1)
            
            # Vector slingshot pulling indicator line
            pygame.draw.line(screen, (220, 70, 100), start_pos, current_mouse_pos, 1)
            pygame.draw.circle(screen, color_palette[current_color_idx], start_pos, 7)

        # Minimalist Technical UI overlay
        font = pygame.font.SysFont("Consolas", 14)
        
        ui_color = (130, 130, 150)
        screen.blit(font.render(f"ORBITAL UNIVERSE COUNT: {len(bodies) - 1}", True, ui_color), (25, 25))
        screen.blit(font.render(f"ACTIVE MATRIX ENGINE   : {int(clock.get_fps())} FPS", True, ui_color), (25, 45))
        screen.blit(font.render(f"CURRENT SYSTEM COLOR   : {['Cyan', 'Red', 'Green', 'Purple'][current_color_idx]}", True, color_palette[current_color_idx]), (25, 65))
        
        # Subtle key commands index banner
        banner_text = font.render("[SPACE] Switch Planet Style  |  [C] Clear Sandbox  |  [ESC] Exit", True, (70, 70, 85))
        screen.blit(banner_text, (25, HEIGHT - 40))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()