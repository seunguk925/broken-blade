from game import config
from game.sprites import make_sprite, PLAYER_IDLE, PLAYER_PARRY, PLAYER_DODGE


def sign(value):
    if value > 0:
        return 1
    if value < 0:
        return -1
    return 0


class Player:
    """플레이어 상태 머신: "idle" / "dodge" / "parry". 피격 무적은 상태가 아니라 타이머.

    플레이어는 움직이지 않는다. 방향 입력은 패링 방향을 고르는 데만 쓴다.
    """

    def __init__(self, character):
        self.name = character["name"]
        self.max_hp = character["hp"]
        self.hp = self.max_hp
        self.attack = character["attack"]
        self.parry_window = character["parry_window"]
        self.x, self.y = config.PLAYER_X, config.PLAYER_Y
        self.radius = config.PLAYER_RADIUS

        self.state = "idle"
        self.state_timer = 0.0  # 지금 상태가 된 뒤 지난 시간
        self.dodge_cooldown = 0.0
        self.invincible_timer = 0.0
        self.parry_direction = (0, -1)
        self.parry_succeeded = False
        self.parry_count = 0

        palette = character["palette"]
        self.sprites = {
            "idle": make_sprite(PLAYER_IDLE, palette),
            "parry": make_sprite(PLAYER_PARRY, palette),
            "dodge": make_sprite(PLAYER_DODGE, palette),
        }

    def update(self, dt, inp):
        self.state_timer += dt
        self.dodge_cooldown = max(0.0, self.dodge_cooldown - dt)
        self.invincible_timer = max(0.0, self.invincible_timer - dt)
        self.end_state_if_over()
        if self.can_act():
            self.read_buttons(inp)

    def end_state_if_over(self):
        if self.state == "dodge" and self.state_timer >= config.DODGE_TIME:
            self.set_state("idle")
        parry_time = self.parry_window + config.PARRY_RECOVERY
        if self.state == "parry" and self.state_timer >= parry_time:
            self.set_state("idle")

    def can_act(self):
        # 패링에 성공하면 후딜을 취소해서 바로 다음 행동을 할 수 있다 (성공 보상)
        return self.state == "idle" or (self.state == "parry" and self.parry_succeeded)

    def read_buttons(self, inp):
        if inp.just_pressed("A") and self.dodge_cooldown <= 0:
            self.set_state("dodge")
            self.dodge_cooldown = config.DODGE_COOLDOWN
        elif inp.just_pressed("B"):
            self.set_state("parry")
            self.parry_direction = inp.parry_direction()  # 누른 순간의 방향으로 고정
            self.parry_succeeded = False

    def set_state(self, state):
        self.state = state
        self.state_timer = 0.0

    def is_parry_active(self):
        """패링 자세 중에서도 처음 parry_window초 동안만 판정이 살아 있다."""
        # 1/30을 여러 번 더하면 0.19999…처럼 오차가 생겨 한 프레임 더 늘어나므로 조금 빼고 비교
        return self.state == "parry" and self.state_timer < self.parry_window - 0.001

    def is_dodging(self):
        return self.state == "dodge"

    def is_invincible(self):
        return self.invincible_timer > 0

    def on_parry_success(self):
        self.parry_succeeded = True
        self.parry_count += 1

    def take_hit(self):
        self.hp = max(0, self.hp - 1)
        self.invincible_timer = config.HIT_INVINCIBLE

    def blade_tip(self):
        """반격 검기가 나가는 칼끝 위치."""
        return (self.x + 8, self.y - 12)

    def draw(self, draw, image):
        left, top = self.x - 16, self.y - 16
        draw.ellipse((left - 2, top + 28, left + 33, top + 33), fill=config.SHADOW)
        # 맞은 뒤 무적 중에는 2프레임(1/15초)마다 안 그려서 깜빡이게
        if self.is_invincible() and int(self.invincible_timer * 15) % 2 == 1:
            return
        sprite = self.sprites[self.state]
        image.paste(sprite, (left, top), sprite)
        if self.state == "parry":
            self.draw_arrow(draw)

    def draw_arrow(self, draw):
        """어느 쪽으로 막았는지 보이게 패링 방향에 작은 금색 화살표."""
        dx, dy = self.parry_direction
        ax = int(self.x + dx * config.ARROW_DISTANCE)
        ay = int(self.y + dy * config.ARROW_DISTANCE)
        draw.rectangle((ax - 1, ay - 1, ax + 1, ay + 1), fill=config.GOLD)
        draw.point((ax + sign(dx) * 2, ay + sign(dy) * 2), fill=config.GOLD)
