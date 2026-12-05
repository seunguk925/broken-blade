from game import config
from game.attacks import Slash, Slam
from game.background import draw_background
from game.boss import Boss
from game.player import Player


class BattleScene:
    def __init__(self, character, start_phase=1):
        self.character = character
        self.start_phase = start_phase
        self.player = Player(character)
        self.boss = Boss(start_phase)
        self.attacks = []
        self.bg = draw_background()  # 배경은 한 번만 그려 두고 매 프레임 붙여 넣는다

    def update(self, dt, inp):
        self.player.update(dt, inp)
        self.boss.update(dt, self)
        for attack in self.attacks:
            attack.update(dt, self)
        self.attacks = [a for a in self.attacks if not a.done]
        return None

    def spawn_attack(self, pattern_key):
        """보스가 공격 상태에 들어갈 때 부른다. 새로 만든 공격 목록을 돌려준다."""
        p = self.player
        if pattern_key == "normal":
            new = [Slash(config.BOSS_X, config.BOSS_Y + 10, p.x, p.y)]
        else:  # "unblockable": 플레이어 발밑에 내려찍기
            new = [Slam(p.x, p.y + 8)]
        self.attacks.extend(new)
        return new

    def draw(self, draw, image):
        image.paste(self.bg, (0, 0))
        self.boss.draw(draw, image)
        for attack in self.attacks:
            attack.draw(draw, image)
        self.player.draw(draw, image)
