class GameStats:
    """stats"""

    def __init__(self, ai_game):
        self.settings = ai_game.settings
        self.game_active = False
        self.high_score = 0

        self.reset_stats()

    def reset_stats(self):
        """Init stats"""

        self.ships_left = self.settings.ship_limit
        self.score = 0
        self.level = 1
