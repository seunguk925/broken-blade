"""전투 배경. 시작할 때 이미지 한 장에 한 번만 그리고, 매 프레임 통째로 붙여 넣는다.

벽돌·타일을 매 프레임 다시 그리면 파이에서 30fps가 안 나오기 때문.
"""
from PIL import Image, ImageDraw

from game import config
from game.sprites import make_sprite, TORCH, TORCH_PAL, BANNER, BANNER_PAL

BRICK_COLORS = ["#1f1b36", "#221e3b", "#1c1832"]
TILE_COLORS = ["#161a33", "#181c37", "#151931"]
CRACKS = [(30, 140, 6, 1), (35, 141, 1, 4), (196, 170, 1, 6),
          (197, 175, 5, 1), (60, 204, 4, 1), (150, 122, 1, 3)]  # (x, y, 폭, 높이)


def rect(draw, x, y, w, h, color):
    """왼쪽 위 (x, y)부터 폭 w, 높이 h 사각형 (PIL은 끝 좌표를 포함하므로 -1)."""
    draw.rectangle((x, y, x + w - 1, y + h - 1), fill=color)


def draw_bricks(draw, top, rows, w, h, last_y, colors, mul_k, mul_i):
    """벽돌·타일 공통: 홀수 줄은 12px 밀어서 엇갈리게 쌓는다."""
    for k in range(rows):
        y = top + (h + 1) * k
        for i in range(11):
            x = -12 + (k % 2) * 12 + 24 * i
            color = colors[(k * mul_k + i * mul_i) % 3]
            bottom = min(y + h, last_y)  # 마지막 줄은 영역 밖으로 안 나가게 자른다
            draw.rectangle((x + 1, y + 1, x + 22, bottom), fill=color)


def draw_wall_and_floor(draw):
    rect(draw, 0, 14, 240, 82, "#141228")  # 성벽 줄눈
    draw_bricks(draw, 14, 7, 22, 11, 95, BRICK_COLORS, 7, 3)
    rect(draw, 0, 96, 240, 4, "#15132a")  # 벽 아래 턱
    rect(draw, 0, 100, 240, 2, config.LINE)
    rect(draw, 0, 102, 240, 124, "#12152b")  # 바닥 줄눈
    draw_bricks(draw, 102, 8, 22, 15, 225, TILE_COLORS, 5, 2)
    for x, y, w, h in CRACKS:
        rect(draw, x, y, w, h, "#0e1126")


def draw_gate(draw):
    """보스 뒤 성문: 아치 틀, 어두운 안쪽, 반쯤 올라간 쇠창살."""
    draw.pieslice((78, 24, 161, 107), 180, 360, fill="#2c2747")
    rect(draw, 78, 42, 84, 58, "#2c2747")
    draw.pieslice((84, 30, 155, 101), 180, 360, fill="#0a0914")
    rect(draw, 84, 66, 72, 34, "#0a0914")
    for x in (90, 99, 108, 117, 126, 135, 144):
        rect(draw, x, 48, 2, 40, "#3b3552")
    for y in (60, 78):
        rect(draw, 84, y, 72, 2, "#3b3552")
    rect(draw, 116, 24, 8, 6, "#c9a14a")  # 쐐기돌


def draw_props(image, draw):
    """횃불 빛·횃불·깃발."""
    torch = make_sprite(TORCH, TORCH_PAL, 2)
    banner = make_sprite(BANNER, BANNER_PAL, 1)
    for cx, x in ((22, 17), (218, 213)):
        draw.ellipse((cx - 14, 32, cx + 13, 59), fill="#2b2140")
        image.paste(torch, (x, 34), torch)
    for x in (52, 176):
        image.paste(banner, (x, 20), banner)


def draw_background():
    """240×240 전투 배경 이미지를 만들어 돌려준다 (BattleScene 만들 때 한 번만 부름)."""
    image = Image.new("RGB", (config.WIDTH, config.HEIGHT), config.HUD)
    draw = ImageDraw.Draw(image)
    draw_wall_and_floor(draw)
    draw_gate(draw)
    draw_props(image, draw)
    return image
