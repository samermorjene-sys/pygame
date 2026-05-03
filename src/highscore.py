from pathlib import Path


class HighScoreManager:
    def __init__(self, filepath="highscore.txt"):
        self.path = Path(filepath)

    def load(self):
        if not self.path.exists():
            return 0
        try:
            value = int(self.path.read_text(encoding="utf-8").strip() or "0")
            return max(0, value)
        except (ValueError, OSError):
            return 0

    def save_if_better(self, score):
        current = self.load()
        if score > current:
            try:
                self.path.write_text(str(score), encoding="utf-8")
                return score
            except OSError:
                return current
        return current