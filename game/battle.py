import random

from PIL import Image

from game import config
from game.attacks import (Slash, Slam, Wave, Boomerang, Orb, CounterSlash,
                          make_orb_fan, direction_to, distance, paste_center)
from game.background import draw_background
from game.boss import Boss, phase_for_hp
from game.player import Player
from game.sprites import (make_sprite, draw_text, draw_text_center, draw_text_right,
                          HEART, HEART_FULL, HEART_EMPTY, PILLAR, RUBBLE, PILLAR_PAL,
                          SPARK, SPARK_PAL)

FACING_MIN = 0.38  # cos 67.5도: 정확히 그 방향이거나 바로 옆 방향까지 인정


class BattleScene:
    def __init__(self, character, start_phase=1):
        self.character = character
        self.start_phase = start_phase
        self.player = Player(character)
        self.boss = Boss(start_phase)
        self.attacks = []
        self.pillars = []      # 3페이즈 방패 기둥: {"x", "y", "alive"}
        self.effects = []      # 잠깐 보였다 사라지는 연출: {"kind", "x", "y", "timer"}
        self.elapsed = 0.0     # 전투 시간 (결과 화면 기록)
        self.end_timer = 0.0   # 승패가 난 뒤 결과 화면까지 남은 시간
        self.intro_timer = config.READY_TIME + config.FIGHT_TIME
        self.hitstop_timer = 0.0
        self.shake_timer = 0.0
        self.banner_text = ""
        self.banner_color = config.TEXT
        self.banner_timer = 0.0

        # 그림은 전투를 시작할 때 한 번만 만든다
        self.bg = draw_background()
        self.heart_full = make_sprite(HEART, HEART_FULL, 1)
        self.heart_empty = make_sprite(HEART, HEART_EMPTY, 1)
        self.pillar_img = make_sprite(PILLAR, PILLAR_PAL)
        self.rubble_img = make_sprite(RUBBLE, PILLAR_PAL)
        self.spark_img = make_sprite(SPARK, SPARK_PAL)
        # 흔들림용 복사 이미지. 매 프레임 새로 만들지 않도록 여기서 한 번만 만든다
        self.shake_buffer = Image.new("RGB", (config.WIDTH, config.HEIGHT))
        if start_phase == 3:  # 3페이즈부터 재도전해도 기둥은 다시 선다
            self.raise_pillars()

    def update(self, dt, inp):
        if self.hitstop_timer > 0:  # 히트스톱: 패링 직후 아주 잠깐 전부 멈춘다
            self.hitstop_timer -= dt
            return None
        self.banner_timer = max(0.0, self.banner_timer - dt)
        self.shake_timer = max(0.0, self.shake_timer - dt)
        self.update_effects(dt)
        self.player.update(dt, inp)
        if self.intro_timer > 0:  # READY · FIGHT! 동안 보스는 가만히
            self.intro_timer -= dt
            return None
        if self.is_over():
            return self.update_ending(dt)
        self.elapsed += dt
        self.boss.update(dt, self)
        self.update_attacks(dt)
        self.update_pillars()
        self.check_end()
        return None

    def is_over(self):
        return self.boss.hp <= 0 or self.player.hp <= 0

    def check_end(self):
        if self.is_over():
            self.end_timer = config.END_DELAY
            self.clear_attacks()

    def clear_attacks(self):
        for attack in self.attacks:
            attack.done = True
        self.attacks = []

    def update_ending(self, dt):
        self.end_timer -= dt
        if self.end_timer > 0:
            return None
        # scenes.py가 이 파일을 import하므로, 서로 물리지 않게 쓸 때 import한다
        from game.scenes import ResultScene
        cleared = self.boss.hp <= 0
        return ResultScene(self.character, cleared, self.elapsed,
                           self.player.parry_count, self.boss.phase)

    def update_attacks(self, dt):
        # 도중에 공격이 추가·정리될 수 있어서 복사본을 돌린다
        for attack in list(self.attacks):
            if not attack.done:
                attack.update(dt, self)
        for attack in list(self.attacks):
            if attack.can_hit_now(self.player):
                self.resolve_contact(attack)
        self.attacks = [a for a in self.attacks if not a.done]

    def spawn_attack(self, pattern_key):
        """보스가 공격 상태에 들어갈 때 부른다. 새로 만든 공격 목록을 돌려준다."""
        p = self.player
        bx, by = config.BOSS_X, config.BOSS_Y
        if pattern_key == "unblockable":  # 플레이어 발밑에 내려찍기
            new = [Slam(p.x, p.y + 8)]
        elif pattern_key == "undodgeable":
            new = [Wave(bx, by)]
        elif pattern_key == "reflect":  # 3페이즈: 3발 부채꼴
            new = make_orb_fan(bx, by + 10, p.x, p.y)
        elif pattern_key == "boomerang":
            new = [Boomerang(bx, by + 10, p.x, p.y)]
        else:  # "normal"
            new = [Slash(bx, by + 10, p.x, p.y)]
        self.attacks.extend(new)
        return new

    def spawn_counter(self):
        x, y = self.player.blade_tip()
        self.attacks.append(CounterSlash(x, y))

    # ---------- 판정: 모든 공격은 여기 한 곳에서 판정한다 ----------

    def resolve_contact(self, attack):
        p = self.player
        # 1) 피격 무적 중이면 무시
        if p.is_invincible():
            return
        # 2) 패링 판정 중 + 지금 패링 가능한 공격 + 공격 쪽을 보고 막음 → 패링 성공
        if p.is_parry_active() and attack.is_parryable() and self.is_facing(attack):
            attack.hit_done = True
            attack.on_parried(self)
            p.on_parry_success()
            self.hitstop_timer = config.HITSTOP_TIME
            # 스파크는 플레이어 앞, 공격이 온 쪽 14px 지점에
            tx, ty = direction_to(p.x, p.y, attack.x, attack.y)
            self.add_effect("spark", p.x + tx * 14, p.y + ty * 14, config.SPARK_TIME)
            return
        # 3) 구르는 중 + 피할 수 있는 공격 → 그냥 통과 (한 번 피한 공격은 다시 판정 안 함)
        if p.is_dodging() and attack.is_dodgeable():
            attack.hit_done = True
            return
        # 4) 그 외 (방향이 틀린 패링 포함) → 맞음
        attack.hit_done = True
        p.take_hit()
        self.shake_timer = config.SHAKE_TIME

    def is_facing(self, attack):
        """패링 방향과 '플레이어 → 공격' 방향의 내적이 크면 그쪽을 보고 막은 것."""
        p = self.player
        tx, ty = direction_to(p.x, p.y, attack.x, attack.y)
        dx, dy = p.parry_direction
        return dx * tx + dy * ty >= FACING_MIN

    def damage_boss(self, amount):
        """보스 피해는 반격이 보스에 닿는 순간 여기서만 들어간다."""
        if self.boss.shielded:  # 기둥이 남아 있으면 막힌다
            self.add_effect("block", self.boss.x, self.boss.y - 34, config.BLOCK_TIME)
            return
        self.boss.take_damage(amount)
        self.add_effect("damage", 146, 40, config.DAMAGE_NUMBER_TIME, f"-{amount}")
        new_phase = phase_for_hp(self.boss.hp)
        if self.boss.hp > 0 and new_phase > self.boss.phase:
            self.enter_phase(new_phase)

    def enter_phase(self, phase):
        self.clear_attacks()
        self.boss.enter_phase(phase)
        self.show_banner(f"PHASE {phase}", config.GOLD, config.PHASE_BANNER_TIME)
        if phase == 3:
            self.raise_pillars()

    # ---------- 3페이즈 방패 기둥 ----------

    def raise_pillars(self):
        self.pillars = []
        for x, y in config.PILLARS:
            self.pillars.append({"x": x, "y": y, "alive": True})
        self.boss.shielded = True

    def update_pillars(self):
        """튕겨 낸 반사탄만 기둥을 부술 수 있다."""
        for attack in self.attacks:
            if not isinstance(attack, Orb) or not attack.reflected or attack.done:
                continue
            for pillar in self.pillars:
                d = distance(attack.x, attack.y, pillar["x"], pillar["y"])
                if pillar["alive"] and d <= attack.radius + config.PILLAR_RADIUS:
                    attack.done = True
                    self.break_pillar(pillar)
                    break

    def break_pillar(self, pillar):
        pillar["alive"] = False
        for other in self.pillars:
            if other["alive"]:
                return
        # 기둥을 전부 부수면 보호막이 풀린다
        self.boss.shielded = False
        self.show_banner("SHIELD BROKEN", config.REFLECT, config.SHIELD_BROKEN_TIME)

    # ---------- 연출 ----------

    def add_effect(self, kind, x, y, time, text=""):
        self.effects.append({"kind": kind, "x": x, "y": y, "timer": time, "time": time, "text": text})

    def update_effects(self, dt):
        for effect in self.effects:
            effect["timer"] -= dt
        self.effects = [e for e in self.effects if e["timer"] > 0]

    def draw_effects(self, draw, image):
        for effect in self.effects:
            if effect["kind"] == "block":
                draw_text_center(draw, int(effect["y"]), "BLOCK", 8, config.DIM)
            elif effect["kind"] == "spark":
                self.draw_spark(draw, image, effect)
            elif effect["kind"] == "damage":
                self.draw_damage_number(draw, effect)

    def draw_damage_number(self, draw, effect):
        """보스 오른쪽 위 '-공격력'. 떠오르다가 마지막 0.2초는 깜빡이며 사라진다."""
        timer = effect["timer"]
        if timer < 0.2 and int(timer * 15) % 2 == 1:
            return
        progress = 1 - timer / effect["time"]
        x = int(effect["x"])
        y = int(effect["y"] - config.DAMAGE_NUMBER_RISE * progress)
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2)):  # 검은 테두리를 먼저 그린다
            draw_text(draw, x + ox, y + oy, effect["text"], 16, "black")
        draw_text(draw, x, y, effect["text"], 16, config.GOLD)

    def draw_spark(self, draw, image, effect):
        """0.15초 동안 커지는 노란 원 + 대각선 짧은 선 4개 + 불꽃 그림."""
        x, y = int(effect["x"]), int(effect["y"])
        progress = 1 - effect["timer"] / effect["time"]
        r = int(4 + 10 * progress)
        draw.ellipse((x - r, y - r, x + r, y + r), outline=config.BOOMERANG, width=1)
        for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            draw.line((x + sx * r, y + sy * r, x + sx * (r + 4), y + sy * (r + 4)), fill=config.BOOMERANG)
        paste_center(image, self.spark_img, x, y)

    def show_banner(self, text, color, time):
        self.banner_text, self.banner_color, self.banner_timer = text, color, time

    # ---------- 그리기: 배경 → 기둥 → 보스 → 공격 → 플레이어 → 이펙트 → HUD → 배너 ----------

    def draw(self, draw, image):
        image.paste(self.bg, (0, 0))
        self.draw_pillars(image)
        self.boss.draw(draw, image)
        for attack in self.attacks:
            attack.draw(draw, image)
        self.player.draw(draw, image)
        self.draw_effects(draw, image)
        if self.shake_timer > 0:
            self.shake(image)
        self.draw_top_hud(draw)
        self.draw_bottom_hud(draw, image)
        self.draw_banner(draw)

    def shake(self, image):
        """지금까지 그린 전투 화면을 ±3px 밀어서 다시 붙인다. HUD는 이 뒤에 그려서 고정."""
        n = config.SHAKE_PIXELS
        self.shake_buffer.paste(image)
        image.paste(self.shake_buffer, (random.randint(-n, n), random.randint(-n, n)))

    def draw_pillars(self, image):
        for pillar in self.pillars:
            x, y = pillar["x"] - 8, pillar["y"] - 12
            if pillar["alive"]:
                image.paste(self.pillar_img, (x, y), self.pillar_img)
            else:  # 잔해는 기둥 자리 아래쪽에 맞춰 그린다
                image.paste(self.rubble_img, (x, y + 16), self.rubble_img)

    def draw_top_hud(self, draw):
        draw.rectangle((0, 0, 239, 13), fill=config.HUD)
        draw_text(draw, 4, 3, f"P{self.boss.phase}", 8, config.GOLD)
        draw.rectangle((24, 3, 235, 10), fill=config.BOSS_HP_BG, outline=config.BOSS_HP_BORDER)
        width = 210 * self.boss.hp // self.boss.max_hp
        if width > 0:
            draw.rectangle((25, 4, 24 + width, 9), fill=config.BOSS_HP)
            draw.rectangle((25, 4, 24 + width, 5), fill=config.BOSS_HP_HI)
        for x in (95, 165):  # 체력 10·20 = 페이즈 경계 눈금
            draw.line((x, 4, x, 9), fill="white")

    def draw_bottom_hud(self, draw, image):
        draw.rectangle((0, 226, 239, 239), fill=config.HUD)
        for i in range(self.player.max_hp):
            heart = self.heart_full if i < self.player.hp else self.heart_empty
            image.paste(heart, (4 + i * 9, 230), heart)
        draw_text_right(draw, 236, 229, self.player.name, 8, config.DIM)

    def draw_banner(self, draw):
        if self.intro_timer > config.FIGHT_TIME:
            text, color = "READY", config.TEXT
        elif self.intro_timer > 0:
            text, color = "FIGHT!", config.GOLD
        elif self.banner_timer > 0:
            text, color = self.banner_text, self.banner_color
        else:
            return
        draw.rectangle((0, 106, 239, 134), fill=config.HUD)
        draw.line((0, 106, 239, 106), fill=color)
        draw.line((0, 134, 239, 134), fill=color)
        draw_text_center(draw, 112, text, 16, color)
