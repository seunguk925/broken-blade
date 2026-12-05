"""보스 공격 오브젝트. 부모 Attack 하나 + 자식 클래스 (상속 1단계).

can_hit_now()는 "지금 플레이어와 겹치는가"만 알려 준다.
맞았는지·막았는지는 battle.py의 resolve_contact() 한 곳에서 정한다.
"""
import math

from game import config
from game.patterns import (PATTERNS, SLASH_SPEED, SLASH_RADIUS,
                           SLAM_DELAY, SLAM_BLAST_TIME, SLAM_RADIUS,
                           COUNTER_SPEED, COUNTER_RADIUS)


def distance(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)


def direction_to(x1, y1, x2, y2):
    """(x1, y1)에서 (x2, y2)를 향하는 길이 1짜리 벡터."""
    d = distance(x1, y1, x2, y2)
    if d == 0:
        return (0.0, -1.0)
    return ((x2 - x1) / d, (y2 - y1) / d)


def circles_touch(a, b):
    """원과 원 충돌: 중심 거리가 반지름 합보다 가까우면 겹친다."""
    return distance(a.x, a.y, b.x, b.y) <= a.radius + b.radius


def off_screen(x, y, margin=24):
    return x < -margin or x > config.WIDTH + margin or y < -margin or y > config.HEIGHT + margin


class Attack:
    def __init__(self, x, y, radius, pattern_key):
        self.x, self.y = x, y
        self.radius = radius
        self.pattern_key = pattern_key
        self.done = False       # True가 되면 화면에서 지운다
        self.hit_done = False   # 한 공격은 플레이어에게 한 번만 판정한다

    def update(self, dt, battle):
        pass

    def draw(self, draw, image):
        pass

    def can_hit_now(self, player):
        return not self.done and not self.hit_done and circles_touch(self, player)

    def is_parryable(self):
        return PATTERNS[self.pattern_key]["parryable"]

    def is_dodgeable(self):
        return PATTERNS[self.pattern_key]["dodgeable"]

    def on_parried(self, battle):
        self.done = True


class Slash(Attack):
    """흰색 일반 검기: 보스에서 플레이어 쪽으로 곧게 날아온다."""

    def __init__(self, x, y, target_x, target_y):
        super().__init__(x, y, SLASH_RADIUS, "normal")
        self.dx, self.dy = direction_to(x, y, target_x, target_y)

    def update(self, dt, battle):
        self.x += self.dx * SLASH_SPEED * dt
        self.y += self.dy * SLASH_SPEED * dt
        if off_screen(self.x, self.y):
            self.done = True

    def draw(self, draw, image):
        # 12px 뒤에 어두운 잔상, 그 앞에 흰 호 (지름 24 원의 아래쪽 반)
        tx, ty = self.x - self.dx * 12, self.y - self.dy * 12
        draw.arc((tx - 12, ty - 12, tx + 12, ty + 12), 0, 180, fill="#6b6880", width=3)
        draw.arc((self.x - 12, self.y - 12, self.x + 12, self.y + 12), 0, 180, fill=config.NORMAL, width=3)

    def on_parried(self, battle):
        self.done = True
        battle.spawn_counter()


class Slam(Attack):
    """빨간색 패링 불가 내려찍기: 발밑에 경고 원 → 0.7초 뒤 폭발. 구르기 무적으로만 피한다."""

    def __init__(self, x, y):
        super().__init__(x, y, SLAM_RADIUS, "unblockable")
        self.timer = 0.0
        self.exploding = False  # 폭발하는 바로 그 프레임에만 True

    def update(self, dt, battle):
        before = self.timer
        self.timer += dt
        self.exploding = before < SLAM_DELAY <= self.timer
        if self.timer >= SLAM_DELAY + SLAM_BLAST_TIME:
            self.done = True

    def can_hit_now(self, player):
        return self.exploding and super().can_hit_now(player)

    def draw(self, draw, image):
        x, y, r = self.x, self.y, SLAM_RADIUS
        if self.timer < SLAM_DELAY:
            draw.ellipse((x - r, y - r, x + r, y + r), outline=config.UNBLOCK, width=2)
            draw.ellipse((x - 18, y - 18, x + 18, y + 18), outline=config.UNBLOCK, width=1)
            draw.line((x - 7, y, x + 7, y), fill=config.UNBLOCK)
            draw.line((x, y - 7, x, y + 7), fill=config.UNBLOCK)
        else:
            draw.ellipse((x - r, y - r, x + r, y + r), fill=config.UNBLOCK)
            draw.ellipse((x - 18, y - 18, x + 18, y + 18), fill=config.BOSS_HP_HI)


class CounterSlash(Attack):
    """금색 반격 검기: 패링에 성공하면 칼끝에서 보스 쪽으로 날아가 맞힌다.

    보스 피해는 패링하는 순간이 아니라, 이게 보스에 닿는 순간 damage_boss()에서 들어간다.
    """

    def __init__(self, x, y):
        super().__init__(x, y, COUNTER_RADIUS, "normal")
        self.dx, self.dy = direction_to(x, y, config.BOSS_X, config.BOSS_Y)

    def update(self, dt, battle):
        self.x += self.dx * COUNTER_SPEED * dt
        self.y += self.dy * COUNTER_SPEED * dt
        if circles_touch(self, battle.boss):
            battle.damage_boss(battle.player.attack)
            self.done = True
        elif off_screen(self.x, self.y):
            self.done = True

    def can_hit_now(self, player):
        return False  # 플레이어 편 공격이라 플레이어를 맞추지 않는다

    def draw(self, draw, image):
        # 뒤로 14px 간격 잔상 2개(점점 어둡게) + 앞에 금색 호 (지름 24 원의 위쪽 반)
        for step, color in ((2, "#4a3f22"), (1, "#8a7236"), (0, config.GOLD)):
            x = self.x - self.dx * 14 * step
            y = self.y - self.dy * 14 * step
            draw.arc((x - 12, y - 12, x + 12, y + 12), 180, 360, fill=color, width=3)
