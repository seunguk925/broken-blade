from game import config
from game.attacks import Slash, Slam, CounterSlash, direction_to
from game.background import draw_background
from game.boss import Boss
from game.player import Player

FACING_MIN = 0.38  # cos 67.5도: 정확히 그 방향이거나 바로 옆 방향까지 인정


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
        self.update_attacks(dt)
        return None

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
        if pattern_key == "normal":
            new = [Slash(config.BOSS_X, config.BOSS_Y + 10, p.x, p.y)]
        else:  # "unblockable": 플레이어 발밑에 내려찍기
            new = [Slam(p.x, p.y + 8)]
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
            return
        # 3) 구르는 중 + 피할 수 있는 공격 → 그냥 통과 (한 번 피한 공격은 다시 판정 안 함)
        if p.is_dodging() and attack.is_dodgeable():
            attack.hit_done = True
            return
        # 4) 그 외 (방향이 틀린 패링 포함) → 맞음
        attack.hit_done = True
        p.take_hit()

    def is_facing(self, attack):
        """패링 방향과 '플레이어 → 공격' 방향의 내적이 크면 그쪽을 보고 막은 것."""
        p = self.player
        tx, ty = direction_to(p.x, p.y, attack.x, attack.y)
        dx, dy = p.parry_direction
        return dx * tx + dy * ty >= FACING_MIN

    def damage_boss(self, amount):
        """보스 피해는 반격이 보스에 닿는 순간 여기서만 들어간다."""
        self.boss.take_damage(amount)

    def draw(self, draw, image):
        image.paste(self.bg, (0, 0))
        self.boss.draw(draw, image)
        for attack in self.attacks:
            attack.draw(draw, image)
        self.player.draw(draw, image)
