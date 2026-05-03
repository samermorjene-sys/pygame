from pathlib import Path

import pygame

from settings import HEIGHT, WIDTH
from src.player import Player


def _load_img(path, size=None):
    p = Path(path)
    if not p.exists():
        return None
    try:
        surf = pygame.image.load(str(p)).convert_alpha()
        return pygame.transform.scale(surf, size) if size else surf
    except pygame.error:
        return None


class UI:
    """Gere le rendu de tous les ecrans et du HUD."""

    def __init__(self):
        self.font_hud   = pygame.font.Font(None, 28)
        self.font_med   = pygame.font.Font(None, 36)
        self.font_big   = pygame.font.Font(None, 72)
        self.font_small = pygame.font.Font(None, 22)
        self.font_title = pygame.font.Font(None, 96)
        self.font_cta   = pygame.font.Font(None, 54)

        self._victory_img = None  # charge au 1er appel

    def _get_victory_img(self):
        """Charge l'image de victoire une seule fois (apres pygame.init)."""
        if self._victory_img is None:
            self._victory_img = _load_img("assets/images/victory_char.png")
        return self._victory_img

    # ------------------------------------------------------------------
    # Utilitaires
    # ------------------------------------------------------------------

    def _shadow(self, screen, font, text, color, sx, sy, sh_color=(0,0,0), offset=3):
        """Dessine un texte avec ombre portee."""
        sh = font.render(text, True, sh_color)
        tx = font.render(text, True, color)
        screen.blit(sh, (sx + offset, sy + offset))
        screen.blit(tx, (sx, sy))

    def _centered(self, screen, font, text, color, y, sh_color=(0,0,0)):
        surf = font.render(text, True, color)
        x = WIDTH // 2 - surf.get_width() // 2
        sh = font.render(text, True, sh_color)
        screen.blit(sh, (x+2, y+2))
        screen.blit(surf, (x, y))

    # ------------------------------------------------------------------
    # Écran d'accueil
    # ------------------------------------------------------------------

    def draw_start(self, screen):
        """Ecran titre : image a gauche, texte sur fond sombre a droite."""

        # ── Fond entier sombre ──────────────────────────────────────
        screen.fill((10, 10, 16))

        vic = self._get_victory_img()
        img_w = vic.get_width() if vic else 0

        # ── Image du coureur : toute la hauteur, côté gauche ────────
        if vic:
            # L'image fait exactement 600px de haut, on la colle à (0,0)
            screen.blit(vic, (0, 0))

            # Dégradé de fondu UNIQUEMENT sur le bord droit de l'image
            fade_w = 120
            fade = pygame.Surface((fade_w, HEIGHT), pygame.SRCALPHA)
            for x in range(fade_w):
                a = int((x / fade_w) ** 1.2 * 255)
                pygame.draw.line(fade, (10, 10, 16, a), (x, 0), (x, HEIGHT))
            screen.blit(fade, (img_w - fade_w, 0))

        # ── Zone texte : démarre après l'image + marge ──────────────
        tx = img_w + 30
        avail_w = WIDTH - tx - 20   # largeur disponible pour le texte

        # Titre PAMPLONA
        self._shadow(screen, self.font_title, "PAMPLONA",
                     (255, 255, 255), tx, 70, (60, 40, 0))
        # Titre DUEL RUSH (orange)
        self._shadow(screen, self.font_title, "DUEL RUSH",
                     (255, 165, 0), tx, 165, (80, 40, 0))

        # Sous-titre
        sub = self.font_med.render("Course a 2 joueurs  —  Best of 3 manches", True, (180,180,180))
        # Réduire si trop large
        if sub.get_width() > avail_w:
            sub = pygame.transform.scale(sub, (avail_w, sub.get_height()))
        screen.blit(sub, (tx, 275))

        # Séparateur
        pygame.draw.line(screen, (200, 100, 0), (tx, 315), (WIDTH - 20, 315), 2)

        # Commandes J1
        self._shadow(screen, self.font_med, "J1 :  Z Q S D  +  E",
                     (95, 200, 255), tx, 335, (0, 50, 90))
        # Commandes J2
        self._shadow(screen, self.font_med, "J2 :  Fleches  +  Shift droit",
                     (255, 170, 100), tx, 378, (90, 50, 0))

        pygame.draw.line(screen, (200, 100, 0), (tx, 422), (WIDTH - 20, 422), 2)

        # Règle
        rule = self.font_small.render(
            "Atteins l'arrivee ou elimine ton adversaire !", True, (210,210,210))
        screen.blit(rule, (tx, 434))

        # Bouton ENTREE — clignote, toujours en blanc
        tick = pygame.time.get_ticks() // 550
        cta_alpha = 255 if tick % 2 == 0 else 160
        cta_surf = self.font_cta.render(">>  ENTREE  pour demarrer  <<", True, (255, 255, 255))
        cta_surf.set_alpha(cta_alpha)
        # Tronquer si déborde
        if cta_surf.get_width() > avail_w:
            cta_surf = pygame.transform.scale(cta_surf, (avail_w, cta_surf.get_height()))
        screen.blit(cta_surf, (tx, 480))

        # Hint pause
        hint = self.font_small.render("P : pause", True, (90, 90, 90))
        screen.blit(hint, (tx, 560))

    # ------------------------------------------------------------------
    # HUD en jeu
    # ------------------------------------------------------------------

    def draw_hud(self, screen, p1, p2,
                 level: int, high_score, round_no: int):
        hud = pygame.Surface((WIDTH, 95), pygame.SRCALPHA)
        hud.fill((0, 0, 0, 180))
        screen.blit(hud, (0, 0))
        pygame.draw.line(screen, (160, 80, 0), (0, 95), (WIDTH, 95), 2)

        self._draw_player_panel(screen, p1, x=10, align="left")
        self._draw_player_panel(screen, p2, x=WIDTH-10, align="right")

        center = f"Niveau {level}   |   Round {round_no}/3   |   High Score : {high_score}"
        lbl = self.font_small.render(center, True, (255, 215, 60))
        screen.blit(lbl, (WIDTH//2 - lbl.get_width()//2, 72))

    def _draw_player_panel(self, screen, player, x, align):
        name_s  = self.font_med.render(player.name, True, player.color)
        hearts  = "  ".join(["♥" if i < player.lives else "♡" for i in range(3)])
        vies_s  = self.font_hud.render(hearts, True, (220, 60, 60))
        score_s = self.font_small.render(
            f"Score : {player.score}   Manches : {player.round_wins}", True, (220,220,220))
        surfs = [name_s, vies_s, score_s]
        ys = [6, 32, 56]
        if player.item:
            it_s = self.font_small.render(f"[{player.item.upper()}]", True, (255,215,0))
            surfs.append(it_s); ys.append(74)
        for s, y in zip(surfs, ys):
            screen.blit(s, (x, y) if align == "left" else (x - s.get_width(), y))

    # ------------------------------------------------------------------
    # Pause
    # ------------------------------------------------------------------

    def draw_pause(self, screen):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))
        self._centered(screen, self.font_title, "PAUSE", (255,255,255), HEIGHT//2 - 70, (60,60,60))
        hint = self.font_med.render("Appuie sur P pour reprendre", True, (200,200,200))
        screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT//2 + 20))

    # ------------------------------------------------------------------
    # Game Over
    # ------------------------------------------------------------------

    def draw_game_over(self, screen, winner: str, best_score):
        """Ecran de fin : fond sombre, textes blancs sauf titre en rouge, image a droite."""

        # Fond sombre
        screen.fill((10, 8, 8))

        vic = self._get_victory_img()

        # ── Image du coureur côté DROIT (miroir) ────────────────────
        img_start_x = 0
        if vic:
            img_flip = pygame.transform.flip(vic, True, False)
            img_flip.set_alpha(220)
            # Placer contre le bord droit
            img_x = WIDTH - img_flip.get_width()
            screen.blit(img_flip, (img_x, 0))
            img_start_x = img_x

            # Fondu vers la gauche sur le bord de l'image
            fade_w = 140
            fade = pygame.Surface((fade_w, HEIGHT), pygame.SRCALPHA)
            for x in range(fade_w):
                a = int(((fade_w - x) / fade_w) ** 1.3 * 255)
                pygame.draw.line(fade, (10, 8, 8, a), (x, 0), (x, HEIGHT))
            screen.blit(fade, (img_start_x - 10, 0))

        # ── Zone texte côté GAUCHE ───────────────────────────────────
        tx = 55

        # Titre en ROUGE
        self._shadow(screen, self.font_title, "FIN DE MATCH",
                     (255, 70, 70), tx, 130, (80, 10, 10))

        # Séparateur rouge
        pygame.draw.line(screen, (200, 50, 50), (tx, 240), (tx + 620, 240), 2)

        # Vainqueur en BLANC
        self._shadow(screen, self.font_big,
                     f"Vainqueur : {winner}",
                     (255, 255, 255), tx, 265, (60, 60, 60))

        # Meilleur score en BLANC
        self._shadow(screen, self.font_big,
                     f"Meilleur score : {best_score}",
                     (255, 255, 255), tx, 355, (60, 60, 60))

        # Séparateur
        pygame.draw.line(screen, (200, 50, 50), (tx, 440), (tx + 620, 440), 2)

        # Options en BLANC
        self._shadow(screen, self.font_med,
                     "R : Rejouer          Echap : Quitter",
                     (255, 255, 255), tx, 465, (50, 50, 50))