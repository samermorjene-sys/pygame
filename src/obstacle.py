import random
from pathlib import Path

import pygame

from settings import OBSTACLE_SIZE


class Obstacle:

    _sprite_cache = None
    _sprite_loaded = False

    def __init__(self, x, y, w, h, speed):
        self.rect = pygame.Rect(x, y, w, h)
        self.speed = speed
        self.color = (120, 30, 30)
      
        self.vertical_speed = random.choice([-1, 1]) * random.uniform(0.3, 1.0)
        self.min_y = y - random.randint(10, 35)
        self.max_y = y + random.randint(10, 35)

        
        if not Obstacle._sprite_loaded:
            Obstacle._sprite_loaded = True
            path = Path("assets/images/obstacle.png")
            if path.exists():
                try:
                    img = pygame.image.load(str(path)).convert_alpha()
                    Obstacle._sprite_cache = pygame.transform.scale(img, OBSTACLE_SIZE)
                except pygame.error:
                    pass

    def update(self):
        
        self.rect.x -= int(self.speed)
        self.rect.y += int(self.vertical_speed)
        if self.rect.y <= self.min_y or self.rect.y >= self.max_y:
            self.vertical_speed *= -1

    def draw(self, screen):
        
        if Obstacle._sprite_cache:
            screen.blit(Obstacle._sprite_cache, self.rect.topleft)
        else:
            pygame.draw.rect(screen, self.color, self.rect, border_radius=6)