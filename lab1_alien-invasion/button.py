import pygame.font


class Button:

    def __init__(self, ai_game, msg):
        """Init button"""
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()

        # size and prop
        self.width, self.height = 200, 50
        self.button_color = (25, 25, 90)
        self.text_color = (255, 255, 255)
        self.font = pygame.font.SysFont(None, 48)

        # building rect of button and aling center
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.rect.center = self.screen_rect.center

        # message creates 1 time
        self._prep_msg(msg)

    def _prep_msg(self, msg):
        """message => rect and centered text"""
        self.msg_image = self.font.render(msg, True, self.text_color, self.button_color)
        self.msg_image_rect = self.msg_image.get_rect()
        self.msg_image_rect.center = self.rect.center

    def draw_button(self):
        self.screen.fill(self.button_color, self.rect)
        self.screen.blit(self.msg_image, self.msg_image_rect)
