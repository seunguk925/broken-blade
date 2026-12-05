"""보스 공격 오브젝트. 부모 Attack 하나 + 자식 클래스 (상속 1단계).

can_hit_now()는 "지금 플레이어와 겹치는가"만 알려 준다.
맞았는지·막았는지는 battle.py의 resolve_contact() 한 곳에서 정한다.
"""
import math

from game import config
from game.patterns import (PATTERNS, SLASH_SPEED, SLASH_RADIUS,
                           SLAM_DELAY, SLAM_BLAST_TIME, SLAM_RADIUS,
                           COUNTER_SPEED, COUNTER_RADIUS,
                           WAVE_SPEED, WAVE_THICKNESS, WAVE_MAX_RADIUS,
                           BOOMERANG_SPEED, BOOMERANG_RANGE, BOOMERANG_RETURN_SPEED, BOOMERANG_RADIUS,
                           ORB_SPEED, ORB_RADIUS, ORB_SPREAD, ORB_REFLECT_SPEED)
from game.sprites import (make_sprite, darken_palette,
                          BOOMERANG, BOOMERANG_PAL, BOOMERANG_GOLD, ORB, ORB_PAL, ORB_REFLECTED)

# 공격 그림은 모듈을 불러올 때 한 번만 만든다
BOOMERANG_IMG = make_sprite(BOOMERANG, BOOMERANG_PAL)
BOOMERANG_GOLD_IMG = make_sprite(BOOMERANG, BOOMERANG_GOLD)
BOOMERANG_TRAIL_IMG = make_sprite(BOOMERANG, darken_palette(BOOMERANG_GOLD, 0.5))
ORB_IMG = make_sprite(ORB, ORB_PAL)
ORB_REFLECTED_IMG = make_sprite(ORB, ORB_REFLECTED)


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


def paste_center(image, sprite, x, y):
    """스프라이트 가운데가 (x, y)에 오도록 붙인다."""
    left = int(x) - sprite.width // 2
    top = int(y) - sprite.height // 2
    image.paste(sprite, (left, top), sprite)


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


class Wave(Attack):
    """파란색 회피 불가 파동: 보스 중심에서 링이 퍼진다. 구르기 무적이 안 통해서 패링만 가능.

    중심(x, y)이 보스라서, is_facing에서 "플레이어 → 공격" 방향이 자연스럽게 위쪽이 된다.
    """

    def __init__(self, x, y):
        super().__init__(x, y, 0, "undodgeable")
        self.ring = 0.0  # 지금 링 반지름

    def update(self, dt, battle):
        self.ring += WAVE_SPEED * dt
        if self.ring >= WAVE_MAX_RADIUS:
            self.done = True

    def can_hit_now(self, player):
        if self.done or self.hit_done:
            return False
        # 링 두께 안에 플레이어 원이 걸치면 닿은 것
        gap = abs(distance(self.x, self.y, player.x, player.y) - self.ring)
        return gap < WAVE_THICKNESS + player.radius

    def on_parried(self, battle):
        battle.spawn_counter()  # 링은 지우지 않고 계속 퍼져 나간다 (hit_done이라 다시 안 맞음)

    def draw(self, draw, image):
        r = self.ring
        draw.ellipse((self.x - r, self.y - r, self.x + r, self.y + r), outline=config.UNDODGE, width=4)
        if r > 6:
            r -= 6
            draw.ellipse((self.x - r, self.y - r, self.x + r, self.y + r), outline=config.UNDODGE, width=1)


class Boomerang(Attack):
    """노란색 부메랑: 플레이어를 지나 아래까지 갔다가 보스 쪽으로 꺾어 돌아온다.

    나갈 때는 패링 불가(구르기로 피함). 돌아올 때 아래쪽으로 패링하면 되받아서 보스를 맞힌다.
    """

    def __init__(self, x, y, target_x, target_y):
        super().__init__(x, y, BOOMERANG_RADIUS, "boomerang")
        self.dx, self.dy = direction_to(x, y, target_x, target_y)
        self.traveled = 0.0
        self.returning = False
        self.parried = False  # 플레이어가 되받았는지
        self.trail = []       # 되받은 뒤 잔상용 최근 위치

    def update(self, dt, battle):
        boss = battle.boss
        if self.returning:
            # 매 프레임 보스 쪽으로 방향을 다시 잡는다
            self.dx, self.dy = direction_to(self.x, self.y, boss.x, boss.y)
        speed = BOOMERANG_RETURN_SPEED if self.parried else BOOMERANG_SPEED
        self.x += self.dx * speed * dt
        self.y += self.dy * speed * dt
        self.traveled += speed * dt

        if not self.returning and (self.traveled >= BOOMERANG_RANGE or off_screen(self.x, self.y, 0)):
            self.returning = True
            self.hit_done = False  # 돌아올 때 다시 판정한다
        if self.parried:
            self.trail = (self.trail + [(self.x, self.y)])[-7:]
        if self.returning and circles_touch(self, boss):
            if self.parried:
                battle.damage_boss(battle.player.attack)
            self.done = True  # 못 되받았으면 보스 손으로 돌아가 사라진다

    def is_parryable(self):
        return self.returning and not self.parried

    def can_hit_now(self, player):
        return not self.parried and super().can_hit_now(player)

    def on_parried(self, battle):
        self.parried = True  # 방향과 상관없이 보스를 향해 날아간다

    def draw(self, draw, image):
        if self.parried:
            for i in (0, 3):  # 잔상 2개
                if i < len(self.trail):
                    tx, ty = self.trail[i]
                    paste_center(image, BOOMERANG_TRAIL_IMG, tx, ty)
            paste_center(image, BOOMERANG_GOLD_IMG, self.x, self.y)
        else:
            paste_center(image, BOOMERANG_IMG, self.x, self.y)


class Orb(Attack):
    """초록색 반사탄: 패링하면 누른 방향 그대로 튕겨 나간다 (기둥을 부수거나 보스를 맞힘)."""

    def __init__(self, x, y, dx, dy):
        super().__init__(x, y, ORB_RADIUS, "reflect")
        self.dx, self.dy = dx, dy
        self.reflected = False

    def update(self, dt, battle):
        speed = ORB_REFLECT_SPEED if self.reflected else ORB_SPEED
        self.x += self.dx * speed * dt
        self.y += self.dy * speed * dt
        # 기둥에 닿는 건 battle.update_pillars()에서, 보스에 닿는 건 여기서 본다
        if self.reflected and circles_touch(self, battle.boss):
            battle.damage_boss(battle.player.attack)
            self.done = True
        elif off_screen(self.x, self.y):
            self.done = True  # 부서진 기둥 쪽으로 보내면 아무것도 안 맞고 사라진다

    def can_hit_now(self, player):
        return not self.reflected and super().can_hit_now(player)

    def on_parried(self, battle):
        self.reflected = True
        self.dx, self.dy = battle.player.parry_direction  # 누른 방향 그대로

    def draw(self, draw, image):
        paste_center(image, ORB_REFLECTED_IMG if self.reflected else ORB_IMG, self.x, self.y)


def make_orb_fan(x, y, target_x, target_y):
    """플레이어를 겨눈 가운데 1발 + 양옆 ±ORB_SPREAD도 2발."""
    base = math.atan2(target_y - y, target_x - x)
    orbs = []
    for spread in (-ORB_SPREAD, 0, ORB_SPREAD):
        angle = base + math.radians(spread)
        orbs.append(Orb(x, y, math.cos(angle), math.sin(angle)))
    return orbs
