class Settings:
    """Класс для хранения настроек игры"""

    def __init__(self):
        # Screen settings
        self.screen_width = 1280
        self.screen_height = 720
        self.bg_color = (255, 255, 255)

        # Ship settings
        self.ship_speed = 0.5

        # Bullet settings
        self.bullet_speed = 0.75
        self.bullet_width = 5
        self.bullet_height = 15
        self.bullet_color = (255, 0, 0)
        self.bullets_allowed = 20
