"""화면 없이 게임을 빠르게 돌려서 에러로 멈추는 곳이 없는지 확인한다 (개발용).

실행: python tools/smoke_test.py
"""
import os
import random
import sys
import time
import traceback

# tools/ 안에서 실행해도 game 패키지를 찾도록 레포 루트를 경로에 넣는다
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PIL import Image, ImageDraw  # noqa: E402

from game import config  # noqa: E402
from game.app import App  # noqa: E402
from game.battle import BattleScene  # noqa: E402
from game.characters import CHARACTERS  # noqa: E402
from game.input import Input  # noqa: E402
from game.scenes import ResultScene  # noqa: E402

DT = config.STEP
BUTTONS = ["UP", "DOWN", "LEFT", "RIGHT", "A", "B"]
RANDOM_MINUTES = 5


class Runner:
    """App 하나를 화면 없이 돌린다. 프레임마다 update + draw를 하고 걸린 시간을 잰다."""

    def __init__(self):
        self.app = App()
        self.inp = Input()
        self.image = Image.new("RGB", (config.WIDTH, config.HEIGHT))
        self.draw = ImageDraw.Draw(self.image)
        self.frames = 0
        self.busy_time = 0.0
        self.max_phase = 0

    def step(self, keys):
        start = time.perf_counter()
        self.inp.update(keys, DT)
        self.app.update(DT, self.inp)
        self.app.draw(self.draw, self.image)
        self.busy_time += time.perf_counter() - start
        self.frames += 1
        if isinstance(self.app.scene, BattleScene):
            self.max_phase = max(self.max_phase, self.app.scene.boss.phase)

    def start_battle(self, char_index):
        """타이틀 → 선택 → 오른쪽 char_index번 → B 로 실제 버튼 순서대로 전투에 들어간다."""
        keys_list = [{"B"}, set()] + [{"RIGHT"}, set()] * char_index + [{"B"}, set()]
        for keys in keys_list:
            self.step(keys)
        assert isinstance(self.app.scene, BattleScene), "전투에 들어가지 못함"


def random_keys():
    return {name for name in BUTTONS if random.random() < 0.15}


def test_random(char_index, results):
    """랜덤 버튼으로 게임 시간 5분. 씬이 바뀌어도(결과·타이틀·선택) 계속 누른다."""
    random.seed(100 + char_index)
    runner = Runner()
    runner.start_battle(char_index)
    endings = 0
    was_result = False
    for _ in range(int(RANDOM_MINUTES * 60 / DT)):
        runner.step(random_keys())
        is_result = isinstance(runner.app.scene, ResultScene)
        if is_result and not was_result:
            endings += 1
        was_result = is_result
    name = CHARACTERS[char_index]["name"]
    print(f"[random] {name:<9} {RANDOM_MINUTES}:00 game time, {runner.frames} frames, "
          f"reached phase {runner.max_phase}, results shown {endings}, no exception")
    results.append(runner)


def run_check(label, func, *args):
    """테스트 하나를 돌리고, 예외가 나면 내용을 보여 주고 실패로 센다."""
    try:
        func(*args)
        return True
    except Exception:
        print(f"[FAIL] {label}")
        traceback.print_exc()
        return False


def main():
    runners = []
    ok = True
    for i in range(len(CHARACTERS)):
        ok = run_check(f"random {i}", test_random, i, runners) and ok

    frames = sum(r.frames for r in runners)
    busy = sum(r.busy_time for r in runners)
    if frames:
        print(f"avg update+draw: {busy / frames * 1000:.2f} ms/frame over {frames} frames (PC)")
    print("SMOKE TEST", "PASSED" if ok else "FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
