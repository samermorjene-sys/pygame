import random

from settings import (
    DIFFICULTY_SPEED_FACTOR,
    ITEM_SIZE,
    OBSTACLE_SIZE,
    TRACK_BOTTOM,
    TRACK_TOP,
    WIDTH,
)
from src.item import Item
from src.obstacle import Obstacle


class LevelManager:

    def __init__(self):
        self.level = 1
        self.frames = 0
        self.obstacle_spawn_timer = 0
        self.item_spawn_timer = 0

    @property
    def speed_factor(self):
        return 1.0 + (self.level - 1) * DIFFICULTY_SPEED_FACTOR

    def reset(self):
        self.level = 1
        self.frames = 0
        self.obstacle_spawn_timer = 0
        self.item_spawn_timer = 90

    def update(self, obstacles, items):
       
        self.frames += 1
        if self.frames % (60 * 20) == 0:
            self.level += 1

        self.obstacle_spawn_timer -= 1
        if self.obstacle_spawn_timer <= 0:
            obstacles.append(self._create_obstacle())
            base_delay = max(28, 74 - self.level * 3)
            self.obstacle_spawn_timer = random.randint(base_delay, base_delay + 24)

        self.item_spawn_timer -= 1
        if self.item_spawn_timer <= 0:
            items.append(self._create_item())
            self.item_spawn_timer = random.randint(260, 420)

    def _create_obstacle(self):
       
        w, h = OBSTACLE_SIZE
        x = WIDTH + random.randint(30, 220)
        y = random.randint(TRACK_TOP + 8, TRACK_BOTTOM - h - 8)
        speed = random.uniform(2.5, 4.5) * self.speed_factor
        return Obstacle(x, y, w, h, speed)

    def _create_item(self):
        
        kind = random.choice(["boost", "shield"])
        x = WIDTH + random.randint(80, 260)
        y = random.randint(TRACK_TOP + 12, TRACK_BOTTOM - ITEM_SIZE - 12)
        speed = random.uniform(1.5, 2.4) * self.speed_factor
        return Item(kind, x, y, ITEM_SIZE, speed)