import math

def calculate_gravitational_pull(body1, body2, G=1.0):
    """Calculates and applies the gravitational force components between two bodies."""
    dx = body2.x - body1.x
    dy = body2.y - body1.y
    distance = math.sqrt(dx**2 + dy**2)

    # Prevent a division-by-zero disaster if two bodies merge completely
    if distance == 0:
        return 0, 0

    # Newton's Law of Universal Gravitation: F = G * (m1 * m2) / r^2
    force = G * (body1.mass * body2.mass) / (distance**2)

    # Break total force down into X and Y directional components using trigonometry
    angle = math.atan2(dy, dx)
    fx = math.cos(angle) * force
    fy = math.sin(angle) * force

    return fx, fy

def check_collision(body1, body2):
    """Returns True if two celestial bodies are overlapping."""
    dx = body2.x - body1.x
    dy = body2.y - body1.y
    distance = math.sqrt(dx**2 + dy**2)
    
    # If the distance is less than their combined sizes, a collision occurred!
    return distance < (body1.radius + body2.radius)