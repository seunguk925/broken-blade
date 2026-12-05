"""타이틀 · 캐릭터 선택 · 결과 화면. 모든 씬은 update(dt, inp)와 draw(draw, image)만 맞춘다."""
from game import config
from game.sprites import (make_sprite, draw_text_center, TITLE_BLADE, TITLE_SHARD, TITLE_PAL)


def fill_screen(draw, color):
    draw.rectangle((0, 0, config.WIDTH - 1, config.HEIGHT - 1), fill=color)


class TitleScene:
    def __init__(self):
        self.timer = 0.0
        self.blade = make_sprite(TITLE_BLADE, TITLE_PAL, 3)
        self.shard = make_sprite(TITLE_SHARD, TITLE_PAL, 3)

    def update(self, dt, inp):
        self.timer += dt
        if inp.any_just_pressed():
            return SelectScene()
        return None

    def draw(self, draw, image):
        fill_screen(draw, config.BG)
        draw.rectangle((0, 176, 239, 239), fill=config.FLOOR)
        draw.rectangle((0, 176, 239, 177), fill=config.LINE)

        image.paste(self.blade, (99, 12), self.blade)
        image.paste(self.shard, (144, 6), self.shard)
        for x, y, size in ((139, 8, 2), (160, 30, 2), (152, 2, 1)):  # 반짝임
            draw.rectangle((x, y, x + size - 1, y + size - 1), fill="#fff3b0")

        draw_text_center(draw, 100, "BROKEN", 16, config.TEXT)
        draw_text_center(draw, 122, "BLADE", 16, config.GOLD)
        draw_text_center(draw, 146, "PARRY OR PERISH", 8, config.DIM)
        if int(self.timer * 2) % 2 == 0:  # 0.5초마다 깜빡임
            draw_text_center(draw, 196, "PRESS ANY BUTTON", 8, config.TEXT)
        draw_text_center(draw, 222, "A:DODGE  B:PARRY", 8, config.MUTED)


class SelectScene:
    def update(self, dt, inp):
        if inp.just_pressed("A"):
            return TitleScene()
        return None

    def draw(self, draw, image):
        fill_screen(draw, config.BG)
        draw_text_center(draw, 10, "CHOOSE YOUR WARDEN", 8, config.GOLD)
