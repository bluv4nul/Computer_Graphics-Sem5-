class Settings:
    """Класс для хранения настроек игры"""

    def __init__(self):
        # Screen settings
        self.screen_width = 1280
        self.screen_height = 720
        self.bg_color = (255, 255, 255)

        # Ship settings
        self.ship_limit = 3

        # Bullet settings
        self.bullet_width = 10
        self.bullet_height = 18
        self.bullet_color = (255, 87, 34)
        self.bullets_allowed = 6

        # alien settings
        self.fleet_drop_speed = 12

        # temp of game
        self.speedup_scale = 1.1
        self.score_scale = 1.5

        self.initialize_dynamic_settings()

    def initialize_dynamic_settings(self):
        """settings that changes"""
        self.ship_speed_factor = 1.5
        self.bullet_speed_factor = 4.0
        self.alien_speed_factor = 0.5
        self.alien_points = 50

        # 1=right -1=left
        self.fleet_direction = 1

    def increase_speed(self):
        """increases speed settings"""
        self.ship_speed_factor *= self.speedup_scale
        self.bullet_speed_factor *= self.speedup_scale
        self.alien_speed_factor *= self.speedup_scale

        self.alien_points = int(self.alien_points * self.score_scale)