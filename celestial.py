import pygame
import math

class CelestialBody:
    def __init__(self, x, y, radius, mass, color, vx=0.0, vy=0.0, is_star=False):
        self.x = x
        self.y = y
        self.radius = radius
        self.mass = mass
        self.color = color
        self.vx = vx
        self.vy = vy
        self.is_star = is_star
        
        # Extended trail capacity for long, elegant orbits
        self.trail = []
        self.max_trail_len = 300 

    def draw(self, screen):
        # 1. Elegant Gradient Fading Trail
        trail_len = len(self.trail)
        if trail_len > 1:
            for i in range(trail_len - 1):
                # Calculate an alpha/intensity fade factor based on age
                fade_factor = i / trail_len
                
                # Blend the trail color from the body's natural color down to the deep background dark blue
                r = int(self.color[0] * fade_factor + 10 * (1 - fade_factor))
                g = int(self.color[1] * fade_factor + 10 * (1 - fade_factor))
                b = int(self.color[2] * fade_factor + 15 * (1 - fade_factor))
                
                # Dynamic width: Thinner at the back, thicker near the planet
                thickness = max(1, int(self.radius * 0.25 * fade_factor))
                
                pygame.draw.line(screen, (r, g, b), self.trail[i], self.trail[i+1], thickness)
                    
        # 2. Add an Atmospheric Chiaroscuro Glow if it's a massive Star
        if self.is_star:
            for glow_layer in range(3, 0, -1):
                glow_radius = int(self.radius + (glow_layer * 8))
                # Soft layer transparency blend
                glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
                alpha = int(45 / glow_layer)
                pygame.draw.circle(glow_surface, (self.color[0], self.color[1], self.color[2], alpha), (glow_radius, glow_radius), glow_radius)
                screen.blit(glow_surface, (int(self.x) - glow_radius, int(self.y) - glow_radius))

        # 3. Draw the crisp central body
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(self.radius))

    def update_position(self):
        self.x += self.vx
        self.y += self.vy
        
        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > self.max_trail_len:
            self.trail.pop(0)