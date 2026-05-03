import random
from pathlib import Path

import pygame

from settings import FINISH_LINE_X, FPS, HEIGHT, MAX_ROUNDS, TITLE, TRACK_BOTTOM, TRACK_TOP, WIDTH
from src.highscore import HighScoreManager
from src.item import Item
from src.level import LevelManager
from src.obstacle import Obstacle
from src.player import Player
from src.sound_manager import SoundManager
from src.ui import UI


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)

        icon_path = Path("assets/images/player1_idle.png")
        if icon_path.exists():
            pygame.display.set_icon(pygame.image.load(str(icon_path)))

        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "start"

        self.ui = UI()
        self.level = LevelManager()
        self.sound = SoundManager()
        self.high_score_manager = HighScoreManager()
        self.high_score = self.high_score_manager.load()
        self._bg = self._load_background()

        self.obstacles = []
        self.items = []
        self.round_no = 1
        self.round_message = ""
        self.round_message_timer = 0
        self.between_rounds = False
        self.final_winner = ""
        self.players = self._create_players()

    # ── Setup ──────────────────────────────────────────────────────────────

    def _load_background(self):
        path = Path("assets/images/background.png")
        if path.exists():
            try:
                bg = pygame.image.load(str(path)).convert()
                return pygame.transform.scale(bg, (WIDTH, HEIGHT))
            except pygame.error:
                pass
        return None

    def _create_players(self):
        p1_controls = {"left": pygame.K_q, "right": pygame.K_d,
                       "up": pygame.K_z,   "down":  pygame.K_s, "action": pygame.K_e}
        p2_controls = {"left": pygame.K_LEFT, "right": pygame.K_RIGHT,
                       "up":   pygame.K_UP,   "down":  pygame.K_DOWN,  "action": pygame.K_RSHIFT}
        return [
            Player("Joueur 1", (95, 200, 255),  p1_controls, y=220, player_id=1),
            Player("Joueur 2", (255, 170, 100),  p2_controls, y=360, player_id=2),
        ]

    # ── Reset ──────────────────────────────────────────────────────────────

    def _reset_full_match(self):
        self.players = self._create_players()
        self.obstacles.clear()
        self.items.clear()
        self.level.reset()
        self.round_no = 1
        self.final_winner = self.round_message = ""
        self.round_message_timer = 0
        self.between_rounds = False
        self.state = "playing"

    def _reset_round(self):
        lanes = [220, 360]
        random.shuffle(lanes)
        self.players[0].reset_for_round(lanes[0])
        self.players[1].reset_for_round(lanes[1])
        self.obstacles.clear()
        self.items.clear()
        self.level.reset()
        self.state = "playing"

    # ── Events ─────────────────────────────────────────────────────────────

    def _handle_event(self, event: pygame.event.Event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type != pygame.KEYDOWN:
            return

        key = event.key
        if   self.state == "start"    and key == pygame.K_RETURN: self._reset_full_match()
        elif self.state == "paused"   and key == pygame.K_p:      self.state = "playing"
        elif self.state == "game_over":
            if   key == pygame.K_r:      self.state = "start"
            elif key == pygame.K_ESCAPE: self.running = False
        elif self.state == "playing":
            if key == pygame.K_p: self.state = "paused"
            self._try_use_items(key)

    def _try_use_items(self, key: int):
        for player in self.players:
            if key != player.controls["action"]:
                continue
            used = player.use_item()
            if   used == "boost":  player.score += 5; self.sound.play("boost")
            elif used == "shield": player.score += 3; self.sound.play("shield")

    # ── Update ─────────────────────────────────────────────────────────────

    def _update_playing(self):
        if self.between_rounds:
            self.round_message_timer -= 1
            if self.round_message_timer <= 0:
                self.between_rounds = False
                self.round_message = ""
                self._reset_round()
            return

        keys = pygame.key.get_pressed()
        self.level.update(self.obstacles, self.items)

        for p in self.players:
            p.handle_input(keys)
            p.update()
        for o in self.obstacles: o.update()
        for i in self.items:     i.update()

        self.obstacles = [o for o in self.obstacles if o.rect.right > 0]
        self.items     = [i for i in self.items     if i.rect.right > 0]

        self._handle_collisions()
        self._check_round_outcome()

    def _handle_collisions(self):
        p1, p2 = self.players

        for obstacle in self.obstacles:
            for player in self.players:
                if player.rect.colliderect(obstacle.rect) and player.apply_hit():
                    player.score = max(0, player.score - 7)
                    self.sound.play("hit")

        for item in list(self.items):
            for player in self.players:
                if player.rect.colliderect(item.rect):
                    player.pickup_item(item.kind)
                    player.score += 4
                    self.sound.play("pickup")
                    self.items.remove(item)
                    break

        if p1.rect.colliderect(p2.rect):
            p1.pos.x -= 1.5
            p2.pos.x -= 1.5

    def _check_round_outcome(self):
        p1, p2 = self.players
        finished = [p for p in self.players if p.rect.right >= FINISH_LINE_X]
        dead     = [p for p in self.players if p.lives <= 0]

        winner = None
        if   len(finished) == 1: winner = finished[0]
        elif len(finished) == 2: winner = p1 if p1.rect.right >= p2.rect.right else p2
        elif len(dead)     == 1: winner = p2 if dead[0] is p1 else p1
        elif len(dead)     == 2: winner = p1 if p1.score >= p2.score else p2

        if winner is None:
            for p in self.players:
                if p.rect.right < FINISH_LINE_X:
                    p.score += 1
            return

        winner.round_wins += 1
        winner.score += 50
        self.round_message = f"{winner.name} gagne la manche {self.round_no} !"
        self.round_message_timer = FPS * 2
        self.sound.play("round_win")
        self.high_score = self.high_score_manager.save_if_better(
            max(p1.score, p2.score, self.high_score))

        if winner.round_wins >= 2 or self.round_no >= MAX_ROUNDS:
            self.final_winner = p1.name if p1.round_wins > p2.round_wins or p1.score >= p2.score else p2.name
            self.state = "game_over"
            self.sound.play("game_over")
            return

        self.round_no += 1
        self.between_rounds = True

    # ── Draw ───────────────────────────────────────────────────────────────

    def _draw_track(self):
        if self._bg:
            self.screen.blit(self._bg, (0, 0))
            return

        self.screen.fill((22, 28, 34))
        pygame.draw.rect(self.screen, (90, 85, 60),
                         (0, TRACK_TOP, WIDTH, TRACK_BOTTOM - TRACK_TOP))

        tile = 20
        for row in range(TRACK_TOP, TRACK_BOTTOM, tile):
            for col in range(2):
                c = (255, 255, 255) if ((row - TRACK_TOP) // tile + col) % 2 == 0 else (10, 10, 10)
                pygame.draw.rect(self.screen, c, (FINISH_LINE_X + col * tile, row, tile, tile))

        mid_y = TRACK_TOP + (TRACK_BOTTOM - TRACK_TOP) // 2
        pygame.draw.line(self.screen, (255, 215, 80), (0, mid_y), (WIDTH, mid_y), 3)

    def _draw_playing(self):
        self._draw_track()
        for o in self.obstacles: o.draw(self.screen)
        for i in self.items:     i.draw(self.screen)
        for p in self.players:   p.draw(self.screen)
        self.ui.draw_hud(self.screen, self.players[0], self.players[1],
                         self.level.level, self.high_score, self.round_no)

        if self.round_message and self.round_message_timer > 0:
            font   = pygame.font.Font(None, 44)
            msg    = font.render(self.round_message, True, (255, 230, 80))
            shadow = font.render(self.round_message, True, (0, 0, 0))
            cx = WIDTH // 2 - msg.get_width() // 2
            self.screen.blit(shadow, (cx + 2, 92))
            self.screen.blit(msg, (cx, 90))

    # ── Main loop ──────────────────────────────────────────────────────────

    def run(self):
        while self.running:
            for event in pygame.event.get():
                self._handle_event(event)

            if self.state == "playing":
                self._update_playing()

            if   self.state == "start":     self.ui.draw_start(self.screen)
            elif self.state == "playing":   self._draw_playing()
            elif self.state == "paused":    self._draw_playing(); self.ui.draw_pause(self.screen)
            elif self.state == "game_over": self.ui.draw_game_over(self.screen, self.final_winner, self.high_score)

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
