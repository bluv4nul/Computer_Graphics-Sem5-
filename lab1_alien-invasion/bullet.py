import pygame
from pygame.sprite import Sprite


class Bullet(Sprite):
    """Bullet control class"""

    def __init__(self, ai_game):
        """Creates bullet object in ship position"""
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.color = self.settings.bullet_color

        # creates bullet at (0, 0) -> right pos
        self.rect = pygame.Rect(
            0, 0, self.settings.bullet_width, self.settings.bullet_height
        )
        self.rect.midtop = ai_game.ship.rect.midtop

        # Pos of bullet is float
        self.y = float(self.rect.y)

    def update(self):
        """moving bullet to the top"""

        self.y -= self.settings.bullet_speed_factor
        self.rect.y = self.y

    def draw_bullet(self):
        """Display bullet"""
        pygame.draw.rect(self.screen, self.color, self.rect)
