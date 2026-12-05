"""캐릭터 3종 데이터. 숫자만 바꿔서 밸런스를 조절한다.

공격 버튼은 없다. attack = 패링에 성공해서 보스에게 돌려주는 반격 데미지.
"""
from game.sprites import PLAYER_BASE, GUARD_PAL, BERSERKER_PAL, SHIELD_PAL, merge_palette

CHARACTERS = [
    {
        "id": "guard", "name": "GUARD", "desc": "BALANCED GATEKEEPER",
        "hp": 5, "attack": 3, "parry_window": 0.20, "parry_level": 2,
        "palette": merge_palette(PLAYER_BASE, GUARD_PAL),
    },
    {
        "id": "berserker", "name": "BERSERKER", "desc": "ALL-IN, TIGHT PARRY",
        "hp": 3, "attack": 5, "parry_window": 0.13, "parry_level": 1,
        "palette": merge_palette(PLAYER_BASE, BERSERKER_PAL),
    },
    {
        "id": "shield", "name": "SHIELD", "desc": "TOUGH, WIDE PARRY",
        "hp": 8, "attack": 2, "parry_window": 0.30, "parry_level": 3,
        "palette": merge_palette(PLAYER_BASE, SHIELD_PAL),
    },
]

# 선택 화면 스탯 칸 최대 개수
MAX_HP_BARS = 8
MAX_ATK_BARS = 5
MAX_PARRY_BARS = 3
