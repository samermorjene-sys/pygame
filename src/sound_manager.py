from pathlib import Path

import pygame


class SoundManager:


    def __init__(self):
        self.enabled = False
        self.sounds = {}

       
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
            self.enabled = True
        except pygame.error:
            self.enabled = False

        if self.enabled:
            self._load("pickup",    "assets/sounds/pickup.wav")
            self._load("hit",       "assets/sounds/hit.wav")
            self._load("boost",     "assets/sounds/boost.wav")
            self._load("shield",    "assets/sounds/shield.wav")
            self._load("round_win", "assets/sounds/round_win.wav")
            self._load("game_over", "assets/sounds/game_over.wav")

    def _load(self, key, filepath):
        """Charge un fichier WAV et l'associe a une cle. Ignore les erreurs."""
        path = Path(filepath)
        if not path.exists():
            return
        try:
            self.sounds[key] = pygame.mixer.Sound(str(path))
        except pygame.error:
            return

    def play(self, key):
        """Joue le son associe a la cle. Ne fait rien si indisponible."""
        if not self.enabled:
            return
        sound = self.sounds.get(key)
        if sound is not None:
            sound.play()