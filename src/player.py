from pathlib import Path

import pygame

from settings import PLAYER_LIVES, PLAYER_SIZE, PLAYER_SPEED, TRACK_BOTTOM, TRACK_TOP


# Cache global des sprites : charge chaque fichier une seule fois pour tout le programme
# Cle = nom de fichier, Valeur = Surface pygame (ou None si absent)
_SPRITE_CACHE = {}


def _load_sprite(path_str):
    """Charge un sprite PNG depuis le disque (avec cache global).

    Evite que le meme fichier soit charge plusieurs fois en memoire,
    ce qui causait la repetition visuelle des joueurs.
    """
    if path_str in _SPRITE_CACHE:
        return _SPRITE_CACHE[path_str]
    path = Path(path_str)
    surf = None
    if path.exists():
        try:
            surf = pygame.image.load(str(path)).convert_alpha()
            surf = pygame.transform.scale(surf, PLAYER_SIZE)
        except pygame.error:
            surf = None
    _SPRITE_CACHE[path_str] = surf
    return surf


class Player:
    """Represente un joueur dans la course de Pampelune.

    Gere les deplacements, les effets (boost/bouclier), les animations
    de course (idle vs run) et l'affichage via sprites PNG.
    """

    def __init__(self, name, color,
                 controls, y, player_id=1):
        self.name = name
        self.color = color
        self.controls = controls
        self.player_id = player_id          # 1 ou 2 — determine quel sprite charger
        self.start_pos = pygame.Vector2(60, y)
        self.pos = self.start_pos.copy()
        self.rect = pygame.Rect(int(self.pos.x), int(self.pos.y), *PLAYER_SIZE)

        self.speed = PLAYER_SPEED
        self.base_speed = PLAYER_SPEED

        self.lives = PLAYER_LIVES
        self.score = 0
        self.round_wins = 0
        self.item = None

        self.boost_timer  = 0
        self.shield_timer = 0
        self.hit_cooldown = 0

        self.anim_timer = 0
        self.anim_state = 0                 # 0 = idle, 1 = run
        self.last_velocity = pygame.Vector2(0, 0)

        # Chemins des sprites specifiques a ce joueur (player1_* ou player2_*)
        self._path_idle = f"assets/images/player{player_id}_idle.png"
        self._path_run  = f"assets/images/player{player_id}_run.png"

    # ------------------------------------------------------------------
    # Reinitialisation entre les manches
    # ------------------------------------------------------------------

    def reset_for_round(self, y):
        """Replace le joueur au depart pour une nouvelle manche."""
        self.start_pos.update(60, y)
        self.pos = self.start_pos.copy()
        self.rect.topleft = (int(self.pos.x), int(self.pos.y))
        self.lives = PLAYER_LIVES
        self.item = None
        self.boost_timer = self.shield_timer = self.hit_cooldown = 0
        self.anim_timer = self.anim_state = 0
        self.last_velocity.update(0, 0)

    # ------------------------------------------------------------------
    # Entrees clavier
    # ------------------------------------------------------------------

    def handle_input(self, keys):
        """Calcule et applique le deplacement selon les touches pressees."""
        vx = vy = 0.0
        if keys[self.controls["left"]]:  vx -= self.speed
        if keys[self.controls["right"]]: vx += self.speed
        if keys[self.controls["up"]]:    vy -= self.speed
        if keys[self.controls["down"]]:  vy += self.speed
        self.last_velocity.update(vx, vy)
        self.pos.x += vx
        self.pos.y += vy

    # ------------------------------------------------------------------
    # Mise a jour par frame
    # ------------------------------------------------------------------

    def update(self):
        """Met a jour vitesse, timers, position limite et animation."""
        # Boost actif : vitesse x1.8
        if self.boost_timer > 0:
            self.boost_timer -= 1
            self.speed = self.base_speed * 1.8
        else:
            self.speed = self.base_speed

        if self.shield_timer > 0: self.shield_timer -= 1
        if self.hit_cooldown  > 0: self.hit_cooldown  -= 1

        # Alternance des frames d'animation pendant le deplacement
        if self.last_velocity.length_squared() > 0.05:
            self.anim_timer += 1
            if self.anim_timer >= 8:
                self.anim_timer = 0
                self.anim_state = 1 - self.anim_state
        else:
            self.anim_timer = self.anim_state = 0

        # Clamp dans les limites de la piste
        self.pos.y = max(TRACK_TOP, min(TRACK_BOTTOM - self.rect.height, self.pos.y))
        self.pos.x = max(0, self.pos.x)
        self.rect.topleft = (int(self.pos.x), int(self.pos.y))

    # ------------------------------------------------------------------
    # Collisions et objets
    # ------------------------------------------------------------------

    def apply_hit(self, knockback=36):
        """Subi un coup si non protege. Retourne True si le coup est effectif."""
        if self.shield_timer > 0 or self.hit_cooldown > 0:
            return False
        self.lives -= 1
        self.hit_cooldown = 30
        self.pos.x = max(0, self.pos.x - knockback)
        return True

    def pickup_item(self, item_name):
        self.item = item_name

    def use_item(self):
        """Utilise et consomme l'objet tenu. Retourne son nom ou None."""
        if not self.item:
            return None
        used, self.item = self.item, None
        if used == "boost":   self.boost_timer  = 150
        elif used == "shield": self.shield_timer = 180
        return used

    # ------------------------------------------------------------------
    # Rendu
    # ------------------------------------------------------------------

    def draw(self, screen):
        """Dessine le sprite du joueur (idle ou run) avec halo de bouclier."""
        # Choisir le bon sprite selon la frame d'animation
        sprite = _load_sprite(self._path_run if self.anim_state == 1 else self._path_idle)

        if sprite:
            screen.blit(sprite, self.rect.topleft)
        else:
            # Fallback geometrique si le sprite est absent
            body = pygame.Rect(self.rect.x, self.rect.y + (2 if self.anim_state == 0 else 0),
                               self.rect.w, self.rect.h - (2 if self.anim_state == 0 else 0))
            pygame.draw.rect(screen, self.color, body, border_radius=8)
            stripe = pygame.Rect(body.x + 4,
                                 body.y + (body.h - 5) // 2 + (2 if self.anim_state else -2),
                                 body.w - 8, 5)
            pygame.draw.rect(screen, (245, 245, 245), stripe, border_radius=3)

        # Halo bleu autour du joueur quand le bouclier est actif
        if self.shield_timer > 0:
            pygame.draw.rect(screen, (180, 230, 255),
                             self.rect.inflate(10, 10), width=3, border_radius=10)