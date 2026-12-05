from game.background import draw_background
from game.player import Player


class BattleScene:
    def __init__(self, character, start_phase=1):
        self.character = character
        self.start_phase = start_phase
        self.player = Player(character)
        self.bg = draw_background()  # 배경은 한 번만 그려 두고 매 프레임 붙여 넣는다

    def update(self, dt, inp):
        self.player.update(dt, inp)
        return None

    def draw(self, draw, image):
        image.paste(self.bg, (0, 0))
        self.player.draw(draw, image)
