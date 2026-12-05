"""화면 크기, 색, 공통 수치. 튜닝 숫자는 여기(와 characters.py, patterns.py)에만 둔다."""
import os

# 화면
WIDTH = HEIGHT = 240
STEP = 1 / 30          # 게임 로직 갱신 간격 (30fps)
SHOW_FPS = False       # True면 왼쪽 위에 FPS 표시

# 경로: 실행 위치와 상관없이 찾도록 이 파일 기준으로 만든다
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_PATH = os.path.join(ROOT, "assets", "fonts", "PressStart2P-Regular.ttf")

# 입력
DIRECTION_BUFFER = 0.15  # 방향을 놓아도 이 시간 동안은 패링 방향으로 기억

# 플레이어 (이동 없음, 화면 아래 가운데 고정)
PLAYER_X, PLAYER_Y = 120, 195
PLAYER_RADIUS = 8
DODGE_TIME = 0.3        # 구르기 시간 (이 동안 무적)
DODGE_COOLDOWN = 0.6    # 구르기 시작 기준 쿨타임
PARRY_RECOVERY = 0.25   # 패링 판정 시간이 끝난 뒤 후딜
HIT_INVINCIBLE = 1.0    # 맞은 뒤 무적 시간
ARROW_DISTANCE = 18     # 패링 방향 화살표가 그려지는 거리

# 보스 (체력·페이즈 수치는 patterns.py)
BOSS_X, BOSS_Y = 120, 62
BOSS_RADIUS = 22
BOSS_FLASH_TIME = 0.1   # 맞았을 때 흰색으로 깜빡이는 시간
WARN_RING_DIAMETER = 68
PHASE_BANNER_TIME = 1.2  # 페이즈 전환 배너 (이 동안 보스 무적·공격 안 함)
SHIELD_RING_DIAMETER = 80

# 3페이즈 방패 기둥: 플레이어(120,195)에서 ↖ ↑ ↗ 45도 직선이 각 기둥 중심을 지나는 자리
PILLARS = [(38, 112), (120, 112), (202, 112)]
PILLAR_RADIUS = 12
BLOCK_TIME = 0.4         # 보호막에 막혔을 때 BLOCK 글자
SHIELD_BROKEN_TIME = 0.8

# 연출 (게임 판정에는 영향 없음)
HITSTOP_TIME = 0.08      # 패링 성공 시 게임을 잠깐 멈춤
SPARK_TIME = 0.15        # 패링 스파크
SHAKE_TIME = 0.25        # 맞았을 때 화면 흔들림
SHAKE_PIXELS = 3
DAMAGE_NUMBER_TIME = 0.5  # 데미지 숫자가 떠 있는 시간
DAMAGE_NUMBER_RISE = 12   # 그동안 떠오르는 높이(px)

# 전투 연출 시간
READY_TIME = 0.6        # 시작 배너 READY
FIGHT_TIME = 0.4        # 이어서 FIGHT!, 끝나면 보스가 움직인다
END_DELAY = 0.8         # 승패가 난 뒤 결과 화면까지
RESULT_INPUT_DELAY = 0.5  # 결과 화면에서 연타로 바로 넘어가지 않게 입력을 잠깐 막음

# 색 (부록 A-3)
BG = "#0f1124"
FLOOR = "#161a33"
WALL = "#1d1a33"
WALL_LINE = "#262242"
LINE = "#2a2f55"
HUD = "#0d0f1f"
TEXT = "#f2efe6"
DIM = "#8b88a8"
MUTED = "#5b5878"
GOLD = "#e8c15a"
BOSS_HP = "#ff4b4b"
BOSS_HP_HI = "#ff8a7a"
BOSS_HP_BG = "#2a0f1a"
BOSS_HP_BORDER = "#3a3450"
SHADOW = "#0c0e20"
PEDESTAL = "#232848"
NORMAL = "#ffffff"
UNBLOCK = "#ff4b4b"
UNDODGE = "#4ba3ff"
BOOMERANG = "#ffd23f"
REFLECT = "#5ee07a"
REFLECTED = "#d8ff6b"
STAT_HP = "#ff5a6e"
STAT_ATK = "#ffb84b"
STAT_PARRY = "#4ba3ff"
