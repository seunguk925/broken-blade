"""타이틀 · 캐릭터 선택 · 결과 화면. 모든 씬은 update(dt, inp)와 draw(draw, image)만 맞춘다."""
from game import config
from game.battle import BattleScene
from game.characters import CHARACTERS, MAX_HP_BARS, MAX_ATK_BARS, MAX_PARRY_BARS
from game.sprites import (make_sprite, darken_palette, draw_text, draw_text_center, draw_text_right,
                          TITLE_BLADE, TITLE_SHARD, TITLE_PAL, PLAYER_IDLE, BOSS, BOSS_PAL)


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


def draw_stat_row(draw, y, label, value_text, count, max_count, color):
    """스탯 한 줄: 라벨, 칸 max_count개 중 count개 색칠, 오른쪽 값."""
    draw_text(draw, 24, y, label, 8, config.TEXT)
    for i in range(max_count):
        x = 76 + i * 12
        fill = color if i < count else config.LINE
        draw.rectangle((x, y + 1, x + 9, y + 6), fill=fill)
    draw_text_right(draw, 220, y, value_text, 8, config.DIM)


class SelectScene:
    def __init__(self):
        self.index = 0
        # 같은 그림 + 다른 팔레트 = 캐릭터 3명
        self.sprites = [make_sprite(PLAYER_IDLE, c["palette"], 4) for c in CHARACTERS]

    def update(self, dt, inp):
        if inp.just_pressed("LEFT"):
            self.index = (self.index - 1) % len(CHARACTERS)
        if inp.just_pressed("RIGHT"):
            self.index = (self.index + 1) % len(CHARACTERS)
        if inp.just_pressed("B"):
            return BattleScene(CHARACTERS[self.index])
        if inp.just_pressed("A"):
            return TitleScene()
        return None

    def draw(self, draw, image):
        c = CHARACTERS[self.index]
        fill_screen(draw, config.BG)
        draw_text_center(draw, 10, "CHOOSE YOUR WARDEN", 8, config.GOLD)
        draw.ellipse((80, 82, 159, 95), fill=config.PEDESTAL)
        sprite = self.sprites[self.index]
        image.paste(sprite, (88, 22), sprite)
        draw_text(draw, 40, 62, "<", 16, config.GOLD)
        draw_text(draw, 186, 62, ">", 16, config.GOLD)
        draw_text_center(draw, 108, c["name"], 16, config.TEXT)
        draw_text_center(draw, 130, c["desc"], 8, config.DIM)

        draw_stat_row(draw, 150, "HP", str(c["hp"]), c["hp"], MAX_HP_BARS, config.STAT_HP)
        draw_stat_row(draw, 166, "ATK", str(c["attack"]), c["attack"], MAX_ATK_BARS, config.STAT_ATK)
        draw_stat_row(draw, 182, "PARRY", f"{c['parry_window']:.2f}S",
                      c["parry_level"], MAX_PARRY_BARS, config.STAT_PARRY)

        for i in range(len(CHARACTERS)):  # 페이지 점
            x = 105 + i * 12
            fill = config.GOLD if i == self.index else config.LINE
            draw.rectangle((x, 202, x + 5, 207), fill=fill)
        draw_text_center(draw, 224, "B:SELECT  A:BACK", 8, config.MUTED)


def format_time(seconds):
    seconds = int(seconds)
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


class ResultScene:
    """CLEAR 또는 GAME OVER. GAME OVER면 같은 캐릭터로 쓰러진 페이즈부터 재도전."""

    def __init__(self, character, cleared, time, parry_count, phase):
        self.character = character
        self.cleared = cleared
        self.time = time
        self.parry_count = parry_count
        self.phase = phase
        self.timer = 0.0
        if cleared:
            self.sprite = make_sprite(PLAYER_IDLE, character["palette"], 4)
        else:
            self.sprite = make_sprite(BOSS, darken_palette(BOSS_PAL, 0.55), 2)

    def update(self, dt, inp):
        self.timer += dt
        if self.timer < config.RESULT_INPUT_DELAY:
            return None
        if inp.just_pressed("B"):
            if self.cleared:
                return TitleScene()
            return BattleScene(self.character, self.phase)
        if inp.just_pressed("A") and not self.cleared:
            return TitleScene()
        return None

    def draw(self, draw, image):
        fill_screen(draw, config.BG)
        if self.cleared:
            draw_text_center(draw, 30, "CLEAR", 24, config.GOLD)
            draw.ellipse((80, 116, 159, 127), fill=config.PEDESTAL)
            image.paste(self.sprite, (88, 58), self.sprite)
            self.draw_record_box(draw, 140)
            draw_text_center(draw, 222, "B:TITLE", 8, config.MUTED)
        else:
            draw_text_center(draw, 30, "GAME OVER", 16, config.BOSS_HP)
            image.paste(self.sprite, (96, 66), self.sprite)
            draw_text_center(draw, 128, f"FALLEN AT PHASE {self.phase}", 8, config.DIM)
            self.draw_record_box(draw, 146)
            draw_text_center(draw, 222, "B:RETRY  A:TITLE", 8, config.MUTED)

    def draw_record_box(self, draw, top):
        rows = [("WARDEN", self.character["name"]),
                ("TIME", format_time(self.time)),
                ("PARRY", str(self.parry_count))]
        draw.rectangle((40, top, 199, top + 51), outline=config.LINE)
        for i, (label, value) in enumerate(rows):
            y = top + 8 + i * 14
            draw_text(draw, 48, y, label, 8, config.DIM)
            draw_text_right(draw, 192, y, value, 8, config.TEXT)
