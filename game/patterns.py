"""보스 공격 패턴 데이터. 코드는 이 표를 읽어서 쓰고, 밸런스는 숫자만 바꿔서 조절한다."""
from game import config

PATTERNS = {
    "normal": {"name": "NORMAL", "color": config.NORMAL, "parryable": True, "dodgeable": True},
    "unblockable": {"name": "UNBLOCKABLE", "color": config.UNBLOCK, "parryable": False, "dodgeable": True},
    "undodgeable": {"name": "UNDODGEABLE", "color": config.UNDODGE, "parryable": True, "dodgeable": False},
    # 부메랑은 돌아올 때만 패링 가능 (Boomerang.is_parryable에서 따로 판단)
    "boomerang": {"name": "BOOMERANG", "color": config.BOOMERANG, "parryable": True, "dodgeable": True},
    "reflect": {"name": "REFLECT", "color": config.REFLECT, "parryable": True, "dodgeable": True},
}

# 페이즈별: 쓰는 패턴, 예고 시간(초), 공격 사이 대기 시간(초)
PHASES = {
    1: {"patterns": ["normal", "unblockable"], "warn": 0.8, "idle": 1.0},
    2: {"patterns": ["normal", "unblockable", "undodgeable", "boomerang"], "warn": 0.65, "idle": 0.7},
    3: {"patterns": ["reflect", "unblockable"], "warn": 0.6, "idle": 0.6},
}
# 3페이즈에서 방패 기둥을 다 부수면 5종 전부
PHASE3_OPEN_PATTERNS = ["normal", "unblockable", "undodgeable", "boomerang", "reflect"]

BOSS_MAX_HP = 30
PHASE_START_HP = {1: 30, 2: 20, 3: 10}  # 재도전할 때 이 체력부터 시작

# 공격별 수치 (px/s, 초, px)
SLASH_SPEED = 150
SLASH_RADIUS = 8
SLAM_DELAY = 0.7        # 경고 원이 보인 뒤 폭발까지
SLAM_BLAST_TIME = 0.2   # 폭발 그림이 남아 있는 시간
SLAM_RADIUS = 28
COUNTER_SPEED = 400     # 패링 성공 후 칼끝에서 보스로 날아가는 반격 검기
COUNTER_RADIUS = 8
WAVE_SPEED = 140        # 링이 퍼지는 속도
WAVE_THICKNESS = 8
WAVE_MAX_RADIUS = 340   # 화면을 다 덮고 나면 끝
BOOMERANG_SPEED = 170
BOOMERANG_RANGE = 160   # 이만큼 날아가면(플레이어 바로 아래) 되돌아온다
BOOMERANG_RETURN_SPEED = 250  # 되받아서 보스에게 날아가는 속도
BOOMERANG_RADIUS = 8
ORB_SPEED = 90
ORB_RADIUS = 6
ORB_SPREAD = 20         # 3발 부채꼴의 양옆 각도(도)
ORB_REFLECT_SPEED = 200  # 패링으로 튕겨 낸 속도
