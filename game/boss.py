import random

from game import config
from game.patterns import PATTERNS, PHASES, PHASE3_OPEN_PATTERNS, BOSS_MAX_HP, PHASE_START_HP
from game.sprites import make_sprite, BOSS, BOSS_PAL, BOSS_FLASH_PAL


def phase_for_hp(hp):
    """체력 20 이하면 2페이즈, 10 이하면 3페이즈."""
    if hp <= PHASE_START_HP[3]:
        return 3
    if hp <= PHASE_START_HP[2]:
        return 2
    return 1


class Boss:
    """보스 상태 머신: idle(대기) → warn(예고) → attack(공격 생성) → recover(내 공격이 끝날 때까지) → idle"""

    def __init__(self, phase=1):
        self.max_hp = BOSS_MAX_HP
        self.hp = PHASE_START_HP[phase]
        self.phase = phase
        self.x, self.y = config.BOSS_X, config.BOSS_Y
        self.radius = config.BOSS_RADIUS

        self.state = "idle"
        self.timer = 0.0
        self.current_pattern = None
        self.history = []      # 최근에 쓴 패턴 (3연속 방지용)
        self.my_attacks = []   # 이번에 낸 공격들. 전부 끝나야 recover가 끝난다
        self.shielded = False
        self.flash_timer = 0.0

        self.sprite = make_sprite(BOSS, BOSS_PAL)
        self.flash_sprite = make_sprite(BOSS, BOSS_FLASH_PAL)

    def update(self, dt, battle):
        self.timer += dt
        self.flash_timer = max(0.0, self.flash_timer - dt)
        data = PHASES[self.phase]

        if self.state == "idle" and self.timer >= data["idle"]:
            self.current_pattern = self.choose_pattern()
            self.set_state("warn")
        elif self.state == "warn" and self.timer >= data["warn"]:
            self.set_state("attack")
        elif self.state == "attack":
            self.my_attacks = battle.spawn_attack(self.current_pattern)
            self.set_state("recover")
        elif self.state == "recover" and self.attacks_finished():
            self.set_state("idle")
        elif self.state == "transition" and self.timer >= config.PHASE_BANNER_TIME:
            self.set_state("idle")

    def enter_phase(self, phase):
        """페이즈 전환: 배너가 떠 있는 동안(transition) 공격도 안 하고 맞지도 않는다."""
        self.phase = phase
        self.my_attacks = []
        self.set_state("transition")

    def set_state(self, state):
        self.state = state
        self.timer = 0.0

    def attacks_finished(self):
        for attack in self.my_attacks:
            if not attack.done:
                return False
        return True

    def pattern_list(self):
        if self.phase == 3 and not self.shielded:
            return PHASE3_OPEN_PATTERNS
        return PHASES[self.phase]["patterns"]

    def choose_pattern(self):
        """무작위로 고르되, 같은 패턴이 3번 연속 나오지는 않게 한다."""
        choices = self.pattern_list()
        if len(self.history) >= 2 and self.history[-1] == self.history[-2]:
            choices = [key for key in choices if key != self.history[-1]]
        key = random.choice(choices)
        self.history = self.history[-1:] + [key]
        return key

    def take_damage(self, amount):
        if self.shielded or self.state == "transition":
            return
        self.hp = max(0, self.hp - amount)
        self.flash_timer = config.BOSS_FLASH_TIME

    def draw(self, draw, image):
        draw.ellipse((92, 82, 147, 89), fill=config.SHADOW)
        if self.flash_timer > 0:
            # 맞으면 흰색 그림 + 2px 위로 밀렸다가 돌아온다
            image.paste(self.flash_sprite, (96, 36), self.flash_sprite)
        else:
            image.paste(self.sprite, (96, 38), self.sprite)
        if self.shielded:
            self.draw_shield_ring(draw)
        if self.state == "warn" and int(self.timer * 16) % 2 == 0:  # 8Hz 깜빡임
            self.draw_warn_ring(draw)

    def draw_shield_ring(self, draw):
        """기둥이 남아 있는 동안 보스 주위 점선 원 (보호막 표시)."""
        r = config.SHIELD_RING_DIAMETER // 2
        box = (self.x - r, self.y - r, self.x + r, self.y + r)
        for start in range(0, 360, 20):
            draw.arc(box, start, start + 10, fill="#8c86a8", width=1)

    def draw_warn_ring(self, draw):
        r = config.WARN_RING_DIAMETER // 2
        color = PATTERNS[self.current_pattern]["color"]
        draw.ellipse((self.x - r, self.y - r, self.x + r, self.y + r), outline=color, width=2)
