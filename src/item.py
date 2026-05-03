from pathlib import Path

import pygame


# Couleurs de secours pour chaque type d'objet (si sprite absent)
ITEM_COLORS = {
    "boost": (255, 215, 0),
    "shield": (100, 190, 255),
}

# Cache des sprites (charge une seule fois par type)
_sprite_cache = {}


def _load_sprite(kind: str):
    """Charge le sprite d'un type d'objet depuis assets/images."""
    if kind in _sprite_cache:
        return _sprite_cache[kind]
    path = Path(f"assets/images/item_{kind}.png")
    surf = None
    if path.exists():
        try:
            surf = pygame.image.load(str(path)).convert_alpha()
        except pygame.error:
            pass
    _sprite_cache[kind] = surf
    return surf


class Item:
    """Objet ramassable qui donne un avantage temporaire au joueur.

    Deux types disponibles :
    - boost  : augmente la vitesse du joueur pendant ~2.5 s
    - shield : rend le joueur invincible aux obstacles pendant ~3 s
    """

    def __init__(self, kind, x, y, size, speed):
        self.kind = kind
        self.rect = pygame.Rect(x, y, size, size)
        self.speed = speed
        self.color = ITEM_COLORS.get(kind, (255, 255, 255))
        self._sprite = _load_sprite(kind)
        if self._sprite:
            self._sprite = pygame.transform.scale(self._sprite, (size, size))

    def update(self):
        """Deplace l'objet vers la gauche (meme sens que les obstacles)."""
        self.rect.x -= int(self.speed)

    def draw(self, screen):
        """Dessine l'objet avec son sprite ou un rectangle colore."""
        if self._sprite:
            screen.blit(self._sprite, self.rect.topleft)
        else:
            pygame.draw.rect(screen, self.color, self.rect, border_radius=8)