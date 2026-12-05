import math

from game import config

DIAGONAL = math.sqrt(0.5)  # 대각선도 길이 1이 되도록 곱하는 값


class Input:
    """버튼 이름 set을 받아 '눌린 순간', '방향', '패링 방향'을 알려준다.

    파이(Buttons)와 PC(PreviewWindow)가 같은 형태의 set을 주므로
    게임 코드는 어디서 도는지 몰라도 된다.
    """

    def __init__(self):
        self.now = set()
        self.before = set()
        self.last_direction = (0, -1)
        self.direction_timer = 0.0  # 최근 방향 입력이 아직 유효한 남은 시간

    def update(self, pressed, dt):
        self.before = self.now
        self.now = set(pressed)

        d = self.direction()
        if d != (0, 0):
            self.last_direction = d
            self.direction_timer = config.DIRECTION_BUFFER
        else:
            self.direction_timer -= dt

    def held(self, name):
        return name in self.now

    def just_pressed(self, name):
        # 이번 프레임에는 눌려 있고 지난 프레임에는 안 눌려 있던 경우만
        return name in self.now and name not in self.before

    def any_just_pressed(self):
        return len(self.now - self.before) > 0

    def direction(self):
        dx = int(self.held("RIGHT")) - int(self.held("LEFT"))
        dy = int(self.held("DOWN")) - int(self.held("UP"))
        if dx != 0 and dy != 0:
            return (dx * DIAGONAL, dy * DIAGONAL)
        return (dx, dy)

    def parry_direction(self):
        # 방향과 B를 딱 동시에 누르지 않아도 되도록 최근 방향을 잠깐 기억한다 (선입력 버퍼)
        d = self.direction()
        if d != (0, 0):
            return d
        if self.direction_timer > 0:
            return self.last_direction
        return (0, -1)  # 아무 방향도 없으면 위쪽 = 보스 쪽
