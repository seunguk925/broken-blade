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
from game import patterns  # noqa: E402
from game.app import App  # noqa: E402
from game.attacks import (Slash, Slam, Wave, Boomerang, Orb,  # noqa: E402
                          direction_to, distance)
from game.battle import BattleScene  # noqa: E402
from game.characters import CHARACTERS  # noqa: E402
from game.input import Input  # noqa: E402
from game.scenes import ResultScene  # noqa: E402

DT = config.STEP
BUTTONS = ["UP", "DOWN", "LEFT", "RIGHT", "A", "B"]
RANDOM_MINUTES = 5
BOT_MAX_MINUTES = 15
LEAD_FRAMES = 2          # 자동 입력은 공격이 닿기 2프레임 전에 버튼을 누른다
PILLAR_KEYS = [{"UP", "LEFT"}, {"UP"}, {"UP", "RIGHT"}]  # 왼쪽·가운데·오른쪽 기둥 방향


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


def keys_toward(dx, dy):
    """방향 벡터를 가장 가까운 8방향 버튼으로 바꾼다."""
    keys = set()
    if dx > 0.38:
        keys.add("RIGHT")
    if dx < -0.38:
        keys.add("LEFT")
    if dy > 0.38:
        keys.add("DOWN")
    if dy < -0.38:
        keys.add("UP")
    return keys


def frames_to_contact(attack, player):
    """공격이 플레이어에 닿기까지 남은 프레임 수 (대략). 위협이 아니면 None."""
    dist = distance(attack.x, attack.y, player.x, player.y)
    if isinstance(attack, Slam):
        return (patterns.SLAM_DELAY - attack.timer) / DT
    if isinstance(attack, Wave):
        if attack.ring > dist:
            return None  # 링이 이미 지나감
        gap = dist - attack.ring - patterns.WAVE_THICKNESS - player.radius
        return gap / (patterns.WAVE_SPEED * DT)
    gap = dist - attack.radius - player.radius
    speeds = {Slash: patterns.SLASH_SPEED, Orb: patterns.ORB_SPEED, Boomerang: patterns.BOOMERANG_SPEED}
    if type(attack) not in speeds or getattr(attack, "reflected", False) or getattr(attack, "parried", False):
        return None
    return gap / (speeds[type(attack)] * DT)


def bot_keys(battle):
    """닿기 직전인 공격을 찾아, 패링 가능하면 맞는 방향 + B, 아니면 A(구르기)."""
    p = battle.player
    for attack in battle.attacks:
        if attack.done or attack.hit_done:
            continue
        left = frames_to_contact(attack, p)
        if left is None or not 0 <= left <= LEAD_FRAMES:
            continue
        if not attack.is_parryable():
            return {"A"}
        if isinstance(attack, Orb):
            return aim_orb(battle) | {"B"}
        return keys_toward(*direction_to(p.x, p.y, attack.x, attack.y)) | {"B"}
    return set()


def aim_orb(battle):
    """반사탄은 아직 서 있는 기둥 쪽으로, 기둥이 없으면 위(보스)로 튕긴다."""
    for i, pillar in enumerate(battle.pillars):
        if pillar["alive"]:
            return PILLAR_KEYS[i]
    return {"UP"}


def test_bot(char_index, results):
    """정답 입력으로 CLEAR까지. GAME OVER가 나면 B로 재도전하며 계속한다."""
    runner = Runner()
    runner.start_battle(char_index)
    last = set()
    retries = 0
    last_result = None
    for _ in range(int(BOT_MAX_MINUTES * 60 / DT)):
        scene = runner.app.scene
        keys = set()
        if isinstance(scene, BattleScene):
            keys = bot_keys(scene)
        elif isinstance(scene, ResultScene):
            if scene.cleared:
                break
            keys = {"B"}
            if scene is not last_result:
                retries += 1
                last_result = scene
        if keys & last & {"A", "B"}:
            keys = set()  # 같은 버튼을 계속 누르고 있으면 '눌린 순간'이 안 생기니 한 번 뗀다
        runner.step(keys)
        last = keys
    scene = runner.app.scene
    assert isinstance(scene, ResultScene) and scene.cleared, "자동 입력으로 CLEAR 못 함"
    name = CHARACTERS[char_index]["name"]
    print(f"[bot]    {name:<9} CLEAR  time {int(scene.time) // 60:02d}:{int(scene.time) % 60:02d}  "
          f"parries {scene.parry_count}  reached phase {runner.max_phase}  retries {retries}")
    results.append(runner)


def test_idle(char_index, start_phase, results):
    """아무것도 안 누르면 GAME OVER → B로 같은 캐릭터·같은 페이즈부터 재도전되는지."""
    runner = Runner()
    runner.start_battle(char_index)
    character = CHARACTERS[char_index]
    runner.app.scene = BattleScene(character, start_phase)  # 3페이즈 재도전도 확인하려고 바로 넣음
    while not isinstance(runner.app.scene, ResultScene):
        runner.step(set())
        assert runner.frames < 30 * 60 * 5, "5분 안에 GAME OVER가 안 남"
    result = runner.app.scene
    assert not result.cleared and result.phase == start_phase, "GAME OVER 페이즈가 다름"
    while isinstance(runner.app.scene, ResultScene):
        runner.step({"B"} if runner.frames % 2 == 0 else set())
    retry = runner.app.scene
    assert isinstance(retry, BattleScene) and retry.player.name == character["name"]
    assert retry.boss.phase == start_phase and retry.player.hp == retry.player.max_hp
    if start_phase == 3:
        assert len(retry.pillars) == 3 and retry.boss.shielded, "3페이즈 재도전에 기둥이 없음"
    print(f"[idle]   {character['name']:<9} GAME OVER at phase {result.phase} "
          f"({result.time:.1f}s) -> retry phase {retry.boss.phase}, hp {retry.player.hp}/{retry.player.max_hp}")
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
    for i in range(len(CHARACTERS)):
        ok = run_check(f"bot {i}", test_bot, i, runners) and ok
    for i in range(len(CHARACTERS)):
        ok = run_check(f"idle {i}", test_idle, i, 1, runners) and ok
    ok = run_check("idle phase 3", test_idle, 0, 3, runners) and ok

    frames = sum(r.frames for r in runners)
    busy = sum(r.busy_time for r in runners)
    if frames:
        print(f"avg update+draw: {busy / frames * 1000:.2f} ms/frame over {frames} frames (PC)")
    print("SMOKE TEST", "PASSED" if ok else "FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
