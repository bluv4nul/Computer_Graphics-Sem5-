import pygame
from pygame.sprite import Sprite


class Alien(Sprite):
    """Alien class + start pos"""

    def __init__(self, ai_game):
        """Alien init + rect"""

        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings

        # Alien image + rect
        self.image = pygame.image.load("images/alien.bmp")
        self.rect = self.image.get_rect()

        # new alien - top left
        self.rect.x = self.rect.width
        self.rect.y = self.rect.height

        # save exact pos
        self.x = float(self.rect.x)

    def update(self):
        self.x += self.settings.alien_speed_factor * self.settings.fleet_direction
        self.rect.x = self.x

    def check_edges(self):
        """returns True if alien is in edge"""

        screen_rect = self.screen.get_rect()
        if self.rect.right >= screen_rect.right or self.rect.left <= 0:
            return True
