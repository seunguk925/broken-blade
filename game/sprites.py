"""도트 그림, 팔레트, 글자. 그림 파일 대신 문자열로 그린다 (한 글자 = 한 픽셀, '.' = 투명)."""
from PIL import Image, ImageFont

from game import config

_fonts = {}  # 크기별 폰트. 파일을 매번 열지 않도록 한 번만 연다

# ---------- 도트 격자 (부록 A-1) ----------

PLAYER_IDLE = [  # 16×16. 부러진 칼을 세워 든 자세
    "....OOO.........",
    "..OOAAAOO.......",
    ".OAAAAAAAO......",
    ".OAAAAAAAO......",
    ".OAVVVVVAO..W...",
    ".OAAAAAAAO..W...",
    "..OOAAAOO...Ww..",
    "OaaAAAAAaaOGGGG.",
    "OaAAAcAAAaOSSS..",
    "OaAAcccAAaO.BB..",
    ".OaAAcAAaO..GG..",
    ".OAAAAAAAO......",
    ".ObbbGbbbO......",
    ".OAAO.OAAO......",
    ".OAAO.OAAO......",
    ".OOOO.OOOO......",
]
PLAYER_PARRY = [  # 칼을 45도로 눕혀 막는 자세 + 불꽃(Y)
    "....OOO..G......",
    "..OOAAAOO.B.....",
    ".OAAAAAAAO.S.G..",
    ".OAAAAAAAOa.G...",
    ".OAVVVVVAOaG.W.Y",
    ".OAAAAAAAOa..wW.",
    "..OOAAAOO.a...wW",
    "OaaAAAAAaaO.....",
    "OaAAAcAAAaO..Y.Y",
    "OaAAcccAAaO.....",
    ".OaAAcAAaO......",
    ".OAAAAAAAO......",
    ".ObbbGbbbO......",
    ".OAAO.OAAO......",
    ".OAAO.OAAO......",
    ".OOOO.OOOO......",
]
PLAYER_DODGE = [  # 몸을 말아 구르는 공, 부러진 칼 끝만 나옴
    "................",
    "................",
    "................",
    ".....OOOOOO..Ww.",
    "....OAAAAAAO.W..",
    "...OAAAAAAAAGGG.",
    "..OAAVVVAAAAAO..",
    "..OAAAAAAAAAAO..",
    ".OAAAAAcAAAAaaO.",
    ".OAAAAAccAAaaaO.",
    ".OAAAAAAcAaaaaO.",
    "..OAAAAAAaaaaO..",
    "..OAAAAAaaaaaO..",
    "...OAAAaaaaaO...",
    "....OAaaaaaO....",
    ".....OOOOOO.....",
]
BOSS = [  # 24×24 (아래 2줄은 빈 줄)
    "..........PPPP..........",
    ".........PPPPPP......W..",
    ".......OOOOPPOOOO....WW.",
    "......OKKKKKKKKKKO...Ww.",
    "......OKLLKKKKKKKO...Ww.",
    "......OKOOOOOOOOKO...Ww.",
    "......OKOEEOOEEOKO...Ww.",
    "......OKKKKKKKKKKO...Ww.",
    ".......OkkKKKKkkO....Ww.",
    "...OOOOOOOOOOOOOOOOO.Ww.",
    "..OLLKKKKKGGKKKKKLLO.Ww.",
    "..OLKKKKKGKKGKKKKKLO.Ww.",
    "..OOKKKKKKGGKKKKKKOOGGGG",
    "...OkKKKKKKKKKKKKkOSSGG.",
    "...OkKKKKKKKKKKKKkO.GG..",
    "....OkKKKGGKKKKkO...GG..",
    "....OkkKKKKKKKkkO...G...",
    "....OKKKKOOKKKKKO.......",
    "....OKKKO..OKKKKO.......",
    "....OKKKO..OKKKO........",
    "...OLKKKO..OKKKLO.......",
    "...OOOOOO..OOOOOO.......",
    "........................",
    "........................",
]
PILLAR = [
    "OOOOOOOO", "OGGGGGGO", "OOOOOOOO", ".OSSSsO.", ".OSSSsO.", ".OSGSsO.",
    ".OSSSsO.", ".OSSSsO.", ".OSSSsO.", "OOOOOOOO", "OGGGGGGO", "OOOOOOOO",
]
RUBBLE = ["...OO...", ".OOSsO..", "OSSSsSOO", "OOOOOOOO"]  # 기둥 자리 아래쪽에 맞춰 그림
HEART = [".HH.HH.", "HhHHHHH", "HHHHHHH", ".HHHHH.", "..HHH..", "...H..."]
TITLE_BLADE = [  # 14×25, 끝이 톱니처럼 부러진 장검
    "......O.O.....",
    ".....OWOwO....",
    "....OWWwwO....",
    "....OWWOwO....",
    "....OWOwwO....",
    "....OWWwwO....",
    "....OWWwwO....",
    "....OWWwwO....",
    "....OWWwwO....",
    "....OWWwwO....",
    "....OWWwwO....",
    "....OWWwwO....",
    ".OOOOOOOOOOOO.",
    "OGGGGGGGGGGGGO",
    ".OOOOGggGOOOO.",
    "....OBBbbO....",
    "....ObbBBO....",
    "....OBBbbO....",
    "....ObbBBO....",
    "....OBBbbO....",
    "....ObbBBO....",
    "....OGGGGO....",
    "....OGRRGO....",
    "....OGGGGO....",
    ".....OOOO.....",
]
TITLE_SHARD = [  # 떨어져 나간 칼 조각
    "....OO",
    "...OWO",
    "..OWwO",
    ".OWwO.",
    "OWwO..",
    "OwO...",
    ".O....",
]
TORCH = [
    "..y..",
    ".yY..",
    ".YFY.",
    "yFWFy",
    ".FWF.",
    ".OOO.",
    "..O..",
    "..O..",
    ".OOO.",
]
BANNER = [
    "OOOOOOOOOOOO",
    ".OGRRRRRRGO.",
    ".OGRRRRRRGO.",
    ".OGRRRRRRGO.",
    ".OGRRRRRRGO.",
    ".OGRRYYRRGO.",
    ".OGRYYYYRGO.",
    ".OGRRYYRRGO.",
    ".OGRRYYRRGO.",
    ".OGRRYYRRGO.",
    ".OGRRYYRRGO.",
    ".OGRRRYRRGO.",
    ".OGRRRRRRGO.",
    ".OGRRRRRRGO.",
    ".OGRRRRRRGO.",
    ".OGRRRRRRGO.",
    ".ORRRRRRRRO.",
    ".ORRRRRRRRO.",
    ".ORRR..RRRO.",
    ".ORR....RRO.",
    ".OR......RO.",
    ".O........O.",
]
BOOMERANG = ["....O....", "...OYO...", "..OYyYO..", ".OYYOYYO.",
             "OYYO.OYYO", "OYO...OYO", "OO.....OO"]
ORB = ["..OOO..", ".OGGGO.", "OGhGGGO", "OGGGGGO", "OGGGGGO", ".OGGGO.", "..OOO.."]
SPARK = ["...Y...", ".Y...Y.", "..YYY..", "YYYWYYY", "..YYY..", ".Y...Y.", "...Y..."]

# ---------- 팔레트 (부록 A-2) ----------

PLAYER_BASE = {"O": (26, 22, 38), "V": (32, 36, 58), "W": (230, 238, 245), "w": (154, 166, 184),
               "S": (217, 180, 138), "B": (107, 74, 43), "b": (58, 42, 34), "G": (201, 161, 74),
               "Y": (255, 210, 63)}
# 캐릭터별로 A(갑옷), a(갑옷 그림자), c(가슴 문장)만 바꿔서 PLAYER_BASE와 합친다
GUARD_PAL = {"A": (127, 147, 176), "a": (77, 94, 122), "c": (232, 193, 90)}
BERSERKER_PAL = {"A": (192, 80, 74), "a": (126, 46, 51), "c": (242, 209, 107)}
SHIELD_PAL = {"A": (95, 158, 110), "a": (53, 104, 73), "c": (232, 193, 90)}

BOSS_PAL = {"P": (163, 50, 74), "O": (18, 15, 28), "K": (59, 53, 82), "k": (38, 33, 58),
            "L": (107, 99, 144), "E": (255, 90, 78), "G": (201, 161, 74),
            "W": (223, 230, 238), "w": (138, 150, 168), "S": (107, 99, 144)}
BOSS_FLASH_PAL = {key: (255, 255, 255) for key in BOSS_PAL}  # 피격 깜빡임
BOSS_FLASH_PAL["O"] = (255, 176, 176)

PILLAR_PAL = {"O": (18, 15, 28), "G": (201, 161, 74), "S": (140, 134, 168), "s": (92, 86, 120)}
HEART_FULL = {"H": (255, 90, 110), "h": (255, 194, 201)}
HEART_EMPTY = {"H": (58, 52, 80), "h": (58, 52, 80)}
TITLE_PAL = {"O": (42, 36, 64), "W": (230, 238, 245), "w": (154, 166, 184), "G": (232, 193, 90),
             "g": (160, 122, 44), "B": (107, 74, 43), "b": (74, 50, 29), "R": (255, 75, 75)}
TORCH_PAL = {"y": (255, 138, 61), "Y": (255, 184, 75), "F": (255, 210, 63), "W": (255, 243, 176),
             "O": (58, 52, 80)}
BANNER_PAL = {"O": (18, 15, 28), "G": (201, 161, 74), "R": (110, 31, 51), "Y": (201, 161, 74)}
BOOMERANG_PAL = {"Y": (255, 210, 63), "y": (255, 243, 176), "O": (58, 42, 16)}
BOOMERANG_GOLD = {"Y": (255, 229, 138), "y": (255, 255, 255), "O": (90, 68, 16)}  # 되받은 부메랑
ORB_PAL = {"O": (18, 48, 28), "G": (94, 224, 122), "h": (216, 255, 224)}
ORB_REFLECTED = {"O": (58, 74, 16), "G": (216, 255, 107), "h": (255, 255, 255)}
SPARK_PAL = {"Y": (255, 210, 63), "W": (255, 255, 255)}


def make_sprite(rows, palette, scale=2):
    """문자열 도트 → RGBA 이미지. 시작할 때 한 번만 만들어 두고 계속 붙여 쓴다."""
    width, height = len(rows[0]), len(rows)
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x, y), palette[ch] + (255,))
    # NEAREST로 키워야 도트가 흐려지지 않는다
    return img.resize((width * scale, height * scale), Image.NEAREST)


def merge_palette(base, extra):
    """기본 팔레트에 일부 색만 덮어쓴 새 팔레트 (캐릭터 3명을 그림 1개로 만드는 방법)."""
    palette = dict(base)
    palette.update(extra)
    return palette


def darken_palette(palette, factor):
    """모든 색에 factor를 곱해서 어둡게 (게임 오버 화면 보스, 잔상)."""
    dark = {}
    for key, (r, g, b) in palette.items():
        dark[key] = (int(r * factor), int(g * factor), int(b * factor))
    return dark


# ---------- 글자 ----------

def get_font(size):
    """Press Start 2P 폰트. 크기는 8, 16, 24만 쓴다 (8의 배수라 픽셀이 안 깨짐)."""
    if size not in _fonts:
        try:
            _fonts[size] = ImageFont.truetype(config.FONT_PATH, size)
        except OSError:
            # 폰트 파일이 없어도 게임이 멈추지 않게 기본 폰트로
            _fonts[size] = ImageFont.load_default()
    return _fonts[size]


def text_width(draw, text, size):
    left, top, right, bottom = draw.textbbox((0, 0), text, font=get_font(size))
    return right - left


def draw_text(draw, x, y, text, size, color):
    draw.text((x, y), text, font=get_font(size), fill=color)


def draw_text_center(draw, y, text, size, color):
    x = (config.WIDTH - text_width(draw, text, size)) // 2
    draw_text(draw, x, y, text, size, color)


def draw_text_right(draw, right, y, text, size, color):
    draw_text(draw, right - text_width(draw, text, size), y, text, size, color)
