# 부러진 칼날 (Broken Blade) 구현 설계서

> Claude Code 작업용 설계서. 이 문서대로 `seunguk925/broken-blade` 레포의 게임을 완성한다.
> 작성일 2026-12-05 · 제출 마감 오늘 · 1인 프로젝트(김승욱)

---

## 0. 꼭 지켜야 할 조건 (먼저 읽기)

### 평가 기준
| 항목 | 배점 | 이 설계에서 챙기는 방법 |
| --- | --- | --- |
| 기획·디자인 | 3 | 캐릭터 3종 선택, 색으로 구분되는 5패턴, 도트 스프라이트, 연출(히트스톱·흔들림) |
| 완성도 | 4 | 타이틀 → 캐릭터 선택 → 3페이즈 보스전 → 결과 → 재도전까지 끊김 없이 돌아갈 것. **에러로 멈추는 게 제일 큰 감점** |
| 코드 기술적 난이도 | 3 | 고정 타임스텝 루프, 상태 머신(씬·플레이어·보스), 데이터 기반 패턴, 입력 선입력 버퍼, 원 충돌 판정, 벡터 반사 |

### 발표 조건 (가장 중요)
- 10분 동안 **학생이 직접 코드를 설명**하고 이후 코드 질문을 받는다.
- 그러므로 **학생이 함수 단위로 설명할 수 있는 수준으로만** 짤 것. 아래 규칙을 지킨다.

### 코드 작성 규칙
1. **pygame 사용 금지** (교수님 지시). 게임 로직은 Python 표준 라이브러리(`math`, `random`, `time`)와 **Pillow**만 쓴다. numpy도 `game/`에서는 쓰지 않는다.
2. `game/` 폴더는 **하드웨어 코드를 절대 import하지 않는다** (`board`, `digitalio`, `adafruit_*`, `tkinter` 금지). 하드웨어는 `hw/`, PC 미리보기는 `preview.py`에서만.
3. 쉬운 문법만: 클래스 상속은 1단계까지, 데코레이터·메타클래스·제너레이터 트릭·스레드·async 금지. `dataclass`도 쓰지 말고 일반 클래스/딕셔너리로.
4. 함수 하나는 되도록 40줄 이하. 한 함수는 한 가지 일만.
5. 튜닝 숫자(속도, 시간, 체력 등)는 코드 곳곳에 흩지 말고 `game/config.py`, `game/characters.py`, `game/patterns.py`에 모은다.
6. 주석은 한국어로 짧게, **"왜 이렇게 했는지"** 위주. 줄마다 달지 말 것.
7. 화면 글자는 **영어 대문자만** 쓴다. 폰트는 Press Start 2P(OFL)를 레포에 넣어 쓴다 (15장).
8. 파이 실측: 그리기 포함 약 30fps가 한계라 여유가 거의 없다.
9. PC는 Pillow 13, 파이는 더 낮은 버전일 수 있다. **Pillow 9에서도 되는 API만** 쓴다 (`ImageFont.load_default(size=...)`는 쓰지 않고, 확대는 `Image.NEAREST`). `draw.textbbox`는 써도 된다. 프레임마다 `Image.new()` 하지 말고, 스프라이트는 시작할 때 한 번만 만들어 캐싱한다.

### 개발 환경
- 개발은 **Windows PC의 VS Code**에서 레포를 클론해서 한다. 터미널은 PowerShell, 파이썬 가상환경은 레포 안 `.venv` (이미 .gitignore에 있음).
- 작업 중 실행·확인은 전부 `python preview.py`(tkinter 창)로 한다. Windows 파이썬(python.org/winget 설치본)에는 tkinter가 기본 포함.
- 라즈베리파이는 **마지막에 한 번** 연결해서 `python main.py`로 실기 확인만 한다. 그러니 `hw/`는 건드리지 말고, `game/`은 순수 Python + Pillow로 유지한다.
- Windows에서 `main.py`는 `board` import 때문에 실행되지 않는 게 정상이다.
- 경로는 항상 `os.path.join` / `__file__` 기준으로 만들어 Windows·파이 둘 다에서 동작하게 한다. 파일은 UTF-8로 저장.
- `.claude/` 폴더(Claude Code 로컬 설정)는 커밋하지 않는다. 이슈 1에서 `.gitignore`에 `.claude/`를 추가한다.

### 디자인
- 디자인 초안: https://claude.ai/artifact/HKcNW2wcqN5SZd8NUFTxdm (화면 7개 + 스프라이트·공격·HUD 시트)
- 디자인의 확정값(도트 격자, 팔레트, 색, 좌표)은 이 문서 **부록 A**에 그대로 옮겨 놨다. 구현은 부록 A를 기준으로 한다.

### Git·GitHub 규칙 (산학 프로젝트 FINTRIS와 같은 방식)
**GitHub 활동 기록도 평가·포트폴리오용이라 최대한 잘게 남긴다.** 자세한 절차와 문구 양식은 **20장**. 요약:
- 16장 작업 하나마다 **이슈 → 브랜치 → 여러 커밋 → PR → merge**를 한 바퀴씩 돈다. 이슈는 그 작업을 시작하기 **직전에** 하나씩 만든다 (미리 몰아서 만들지 않음).
- 브랜치 `feat/{이슈번호}-{한글-설명}`, 커밋 `type: ~하기 (#이슈번호)`, PR 제목 `[타입] #이슈번호 제목`.
- **커밋 메시지, 이슈, PR 어디에도 Co-Authored-By, 세션 링크, "Generated with" 같은 Claude 관련 문구를 넣지 않는다.**
- `dev` → `main` 병합(v1.0)은 학생이 파이 실기 확인 후 직접 한다.

---

## 1. 현재 레포 상태 (dev 기준)

```
main.py              # 파이 진입점: Display, Buttons, DemoScene 연결
game/loop.py         # run(update, render, step=1/30): 고정 타임스텝 루프  ← 유지
game/fps.py          # FpsCounter                                          ← 유지
game/demo_scene.py   # 루프 확인용 데모                                     ← 삭제
hw/display.py        # Display.show(image), close()  ST7789 240×240        ← 유지
hw/buttons.py        # Buttons.pressed() → {"UP","DOWN","LEFT","RIGHT","A","B"} 중 눌린 것 set ← 유지
hw_test/             # 하드웨어 실측 코드                                    ← 건드리지 않음
```
- 입력은 `pressed()`가 돌려주는 **이름 set** 하나로 통일되어 있다. PC 미리보기도 같은 형태로 돌려주면 게임 코드는 어디서 도는지 몰라도 된다.
- 조이스틱 가운데(CENTER)는 하드웨어 문제로 쓰지 않는다.

---

## 2. 목표 파일 구조

```
main.py                 # [수정] 파이 실행: hw.Display + hw.Buttons + game.App
preview.py              # [신규] PC(Windows) 실행: tkinter 창 + 키보드 → game.App
hw/display.py           # 그대로
hw/buttons.py           # 그대로
game/loop.py            # [최소 수정] 종료 조건 콜백 추가(아래 4장)
game/fps.py             # 그대로
game/config.py          # [신규] 화면 크기, 색, 공통 수치
game/input.py           # [신규] Input: 눌린 순간 감지, 방향, 방향 선입력
game/sprites.py         # [신규] 문자열 도트 → PIL 이미지, 폰트 로드
game/background.py      # [신규] draw_background(): 전투 배경을 이미지 한 장에 미리 그림
game/characters.py      # [신규] 캐릭터 3종 데이터
game/patterns.py        # [신규] 공격 패턴 5종 데이터 + 페이즈별 패턴 목록
game/player.py          # [신규] Player 상태 머신
game/boss.py            # [신규] Boss 상태 머신 + 페이즈
game/attacks.py         # [신규] 공격 오브젝트 5종 (Slash, Slam, Wave, Boomerang, Orb) + 반격 검기 CounterSlash
game/battle.py          # [신규] 전투 씬: 판정, 피해, 기둥, 연출, HUD
game/scenes.py          # [신규] TitleScene, SelectScene, ResultScene
game/app.py             # [신규] App: 현재 씬 관리 (update/draw 위임)
assets/fonts/            # [신규] PressStart2P-Regular.ttf + OFL.txt
tools/smoke_test.py     # [신규] 화면 없이 게임을 빠르게 돌려 에러 확인(개발용)
docs/CODE_GUIDE.md      # [신규] 발표용 코드 설명서
README.md               # [수정] 미리보기 pygame→tkinter, 캐릭터·조작키 반영
```

---

## 3. 전체 흐름

```
main.py / preview.py
  └─ loop.run(update, render)      # 1초에 30번 고정 간격
       update(dt):
         inp.update(pressed, dt)   # 버튼 상태 → 눌린 순간·방향 계산
         app.update(dt, inp)       # 현재 씬 update, 씬이 다음 씬을 돌려주면 교체
       render():
         app.draw(draw, image)     # 현재 씬이 240×240 이미지에 그림
         display.show(image)       # 파이: SPI로 전송 / PC: tkinter 창에 표시
```

씬 전환:
```
Title ──아무 버튼──▶ Select ──B──▶ Battle ──보스 HP 0──▶ Result(CLEAR) ──B──▶ Title
                      ▲  A                 └─플레이어 HP 0─▶ Result(GAME OVER)
                      └─ Title                                 ├─B: 같은 캐릭터로 현재 페이즈부터 재도전
                                                               └─A: Title
```

씬 공통 인터페이스 (상속 없이 같은 이름의 메서드만 맞춘다):
```python
class SomeScene:
    def update(self, dt, inp):   # 다음 씬 객체를 돌려주면 전환, None이면 유지
        ...
    def draw(self, draw, image): # draw = ImageDraw, image = 240×240 RGB 이미지
        ...
```

---

## 4. 플랫폼 계층

### game/loop.py (최소 수정)
`run(update, render, step=1/30, max_frame=0.25, running=None)` — `running`이 주어지면 매 프레임 `running()`이 False일 때 루프를 끝낸다. 기존 동작은 그대로 유지.

### game/app.py
```python
class App:
    def __init__(self): self.scene = TitleScene()
    def update(self, dt, inp):  next_scene = self.scene.update(dt, inp); 있으면 교체
    def draw(self, draw, image): self.scene.draw(draw, image)
```

### main.py (파이)
기존 구조(try/finally로 `display.close()`) 유지. `DemoScene` 대신 `Input` + `App` 연결. FPS는 `config.SHOW_FPS`가 True일 때만 왼쪽 위 작게 표시.

### preview.py (PC, tkinter)
- 창 크기 480×480 (240 이미지를 `Image.NEAREST`로 2배 확대해서 도트 느낌 유지).
- 키 매핑: 방향키 → UP/DOWN/LEFT/RIGHT, **Z → A(회피)**, **X → B(패링)**.
- `KeyPress`에서 set에 추가, `KeyRelease`에서 제거 → `pressed()`가 파이 `Buttons`와 똑같이 set을 돌려준다.
- `show(image)`: 확대 → `ImageTk.PhotoImage` → Label 갱신 → `root.update()`. tkinter `mainloop()`는 쓰지 않고 **매 프레임 `root.update()`로 창 이벤트를 처리**한다 (기존 루프를 그대로 쓰기 위해).
- Windows는 키를 누르고 있으면 KeyPress만 반복되고 KeyRelease는 뗄 때 한 번 온다. set에 넣고 빼는 방식이라 그대로 동작한다.
- 창 닫기(`WM_DELETE_WINDOW`) → `running` 플래그 False → 루프 종료.
- 클래스 이름은 `PreviewWindow`, `preview.py` 한 파일 안에 둔다.

---

## 5. 입력 (game/input.py)

```python
class Input:
    def update(self, pressed, dt)    # 이전 프레임 set 보관, 이번 set 저장, 마지막 방향 기록
    def held(self, name) -> bool     # 누르고 있는지
    def just_pressed(self, name) -> bool  # 이번 프레임에 새로 눌렸는지 (이전엔 안 눌림)
    def any_just_pressed(self) -> bool
    def direction(self) -> (dx, dy)  # UP/DOWN/LEFT/RIGHT 조합, 대각선이면 길이 1로 정규화
    def parry_direction(self) -> (dx, dy)
```
- `parry_direction()` = 지금 방향이 있으면 그 방향, 없으면 **최근 0.15초 안에 입력했던 방향**(선입력 버퍼), 그것도 없으면 위쪽 `(0, -1)` (보스 쪽).
  → 방향과 B를 완전히 동시에 누르지 않아도 방향 패링이 되게 하는 장치. 발표 포인트.
- 방향을 안 누르고 B만 눌러도 위쪽(보스 쪽) 패링이 되므로, 보스에서 날아오는 대부분의 공격은 B만으로 막을 수 있다. 방향을 일부러 골라야 하는 건 **부메랑 되받기(↓)와 반사탄 조준(↖ ↑ ↗)** 두 가지.
- 채터링: 30fps로 33ms마다 상태를 읽기 때문에 짧은 떨림은 대부분 걸러진다. 별도 디바운스 코드는 넣지 않고 이 이유를 CODE_GUIDE에 적는다.

---

## 6. 화면 배치 (240×240)

자세한 좌표와 색은 부록 A-4. 요약:

| 요소 | 위치 |
| --- | --- |
| 위 HUD 띠 | y=0~14, 페이즈 `P1` + 보스 체력바(x=24~236) |
| 배경 | 벽돌 성벽 + 보스 뒤 성문(쇠창살) + 횃불 2개 + 깃발 2개 + 타일 바닥. 시작할 때 한 번 그려서 캐싱 (부록 A-4) |
| 보스 | 중심 (120, 62), 스프라이트 48×48 (왼쪽 위 96,38) |
| 방패 기둥(3페이즈) | 중심 (38,112), (120,112), (202,112), 16×24. 플레이어 위치에서 ↖ ↑ ↗ 45도 직선이 각 기둥 중심을 지나도록 맞춘 자리 |
| 플레이어 시작 | 중심 (120, 195), 32×32 (16×16 도트 ×2) |
| 플레이어 | **이동 없음.** 중심 (120,195)에 고정 |
| 아래 HUD 띠 | y=226~240, 하트 + 캐릭터 이름 |

---

## 7. 캐릭터 (game/characters.py)

공격 버튼은 없다. **공격력 = 패링 성공으로 보스에게 들어가는 반격 데미지.**
같은 도트 스프라이트를 **팔레트만 바꿔서** 3명을 만든다 (발표 포인트: 그림 1개로 캐릭터 3명).

| id | 화면 이름 | 컨셉 | 체력 | 공격력 | 패링 판정 시간 | 색 |
| --- | --- | --- | --- | --- | --- | --- |
| `guard` | GUARD | 밸런스형 수문장 | 5 | 3 | 0.20초 (6프레임) | 청회색 갑옷 |
| `berserker` | BERSERKER | 공격형, 판정 빡빡 | 3 | 5 | 0.13초 (4프레임) | 붉은 갑옷 |
| `shield` | SHIELD | 방어형, 판정 넉넉 | 8 | 2 | 0.30초 (9프레임) | 녹색·금색 |

보스 체력 30 기준 필요한 반격 횟수: GUARD 10회, BERSERKER 6회, SHIELD 15회.
데이터는 딕셔너리 리스트로: `{"id", "name", "desc", "hp", "attack", "parry_window", "palette"}`.

---

## 8. 플레이어 (game/player.py)

**플레이어는 움직이지 않는다.** 화면 아래 가운데 (120,195)에 고정이고, 조이스틱은 패링 방향을 고르는 데만 쓴다.

상태: `"idle"` / `"dodge"` / `"parry"` / (피격 무적은 상태가 아니라 타이머)

| 동작 | 규칙 |
| --- | --- |
| 방향 입력 | 이동에는 안 씀. B를 누르는 순간 `inp.parry_direction()`으로 패링 방향을 정하는 데만 쓴다 |
| 회피 (A) | `just_pressed("A")` & 쿨타임 0 → 0.3초 동안 **제자리 구르기**(DODGE 그림). 위치는 안 바뀌고 **구르는 동안 무적**. 쿨타임 0.6초(시작 기준) |
| 패링 (B) | `just_pressed("B")` & 패링 쿨 0 & dodge 아님 → parry 상태. 처음 `parry_window`초 동안만 판정 유효, 이후 0.25초 후딜(움직이지 못함). 패링 방향은 누른 순간 `inp.parry_direction()`으로 저장 |
| 패링 성공 | 후딜 즉시 취소 → 연속 패링 가능 (성공 보상). 패링 성공 횟수 +1 |
| 방향 표시 | parry 상태 동안 플레이어 중심에서 패링 방향으로 18px 떨어진 곳에 금색(GOLD) 작은 화살표(3×3 + 꼭짓점 1px)를 그린다. 어느 쪽으로 막았는지 눈에 보이게 |
| 피격 | 체력 -1, 1.0초 무적(깜빡임), 화면 흔들림 |

메서드 예시:
```python
is_parry_active() -> bool   # 판정 시간 안의 parry 상태인지
is_dodging() -> bool
is_invincible() -> bool     # 피격 무적 중인지
on_parry_success()
take_hit()
```
히트박스: 원, 반지름 8. 그림: 16×16 도트 2배(32×32), 상태별로 IDLE / PARRY / DODGE 3장 (부록 A-1).

---

### 방향 패링 규칙 (판정의 핵심)
- 패링은 **공격이 날아오는 쪽을 향해야** 성공한다. 판정 시간 안이라도 방향이 틀리면 **패링 실패 → 그대로 맞는다.**
- 판정 방법(내적 한 줄): `to_attack` = 플레이어 중심 → 공격 위치 방향의 단위벡터, `d` = 패링 방향(8방향, 대각선은 길이 1로 정규화).
  `d.x * to_attack.x + d.y * to_attack.y >= 0.38` 이면 방향이 맞다 (0.38 ≈ cos 67.5°: 정확히 그 방향이거나 바로 옆 방향까지 인정).
  - 파동(Wave)은 위치 대신 **보스 중심 → 플레이어** 반대 방향(=위쪽)을 `to_attack`으로 쓴다.
- 패턴별로 맞는 방향:

| 공격 | 날아오는 쪽 | 성공하는 패링 방향 | 틀리면 |
| --- | --- | --- | --- |
| 일반 검기(흰) | 위(보스) | ↑ ↖ ↗ (아무 방향 안 누르면 ↑) | 맞음 |
| 회피 불가 파동(파랑) | 위(보스) | ↑ ↖ ↗ | 맞음 |
| 부메랑(노랑) 돌아올 때 | **아래**(플레이어 뒤에서 보스 쪽으로 올라옴) | **↓ ↙ ↘** | 맞음. 나갈 때는 패링 불가라 구르기로 피해야 함 |
| 반사탄(초록) | 위(보스, 3페이즈는 ±20° 부채꼴) | ↑ ↖ ↗ — **누른 방향 그대로 튕겨 나감** | 맞음 |

- 반사탄은 방향이 "맞는 범위(↖ ↑ ↗)" 안에서 **어느 쪽으로 보내느냐**가 따로 중요하다. 기둥은 플레이어에서 ↖ ↑ ↗ 직선 위에 있으므로:
  - ↖ = 왼쪽 기둥, ↑ = 가운데 기둥(다 부쉈으면 보스), ↗ = 오른쪽 기둥.
  - 이미 부서진 기둥 쪽으로 보내면 탄은 아무것도 안 맞고 화면 밖으로 날아가 사라진다 (**플레이어도 보스도 데미지 없음**). 보호막이 남았는데 보스에 맞으면 `BLOCK`.
- 부메랑을 ↓로 되받으면 방향과 상관없이 **보스를 향해** 날아간다 (되받기 = 보스에게 돌려주기).

## 9. 공격 패턴 (game/patterns.py)

보스는 공격 직전에 몸 주변이 **패턴 색으로 깜빡인다**. 패턴 정보는 데이터로 모아 두고 코드는 이 표를 읽어서 쓴다.

| key | 이름 | 예고 색 | 패링 가능 | 회피 가능 | 공격 오브젝트 |
| --- | --- | --- | --- | --- | --- |
| `normal` | 일반 공격 | 흰색 | O | O | `Slash` |
| `unblockable` | 패링 불가 | 빨간색 | X | O | `Slam` |
| `undodgeable` | 회피 불가 | 파란색 | O | X | `Wave` |
| `boomerang` | 부메랑 | 노란색 | 돌아올 때만 O | O | `Boomerang` |
| `reflect` | 반사탄 | 초록색 | O (방향 반사) | O | `Orb` |

```python
PATTERNS = {
    "normal": {"name": "Normal", "color": (255,255,255), "parryable": True, "dodgeable": True},
    ...
}
```

### 페이즈별 사용 패턴 (보스 체력 30)

| 페이즈 | 보스 체력 | 쓰는 패턴 | 예고 시간 | 공격 사이 대기 |
| --- | --- | --- | --- | --- |
| 1 | 30~21 | normal, unblockable | 0.8초 | 1.0초 |
| 2 | 20~11 | + undodgeable, boomerang | 0.65초 | 0.7초 |
| 3 (기둥 있음) | 10~1 | reflect(3발 부채꼴), unblockable | 0.6초 | 0.6초 |
| 3 (기둥 다 부숨) | 10~1 | 5종 전부 | 0.6초 | 0.6초 |

- 같은 패턴이 3번 연속 나오지 않게만 막는다 (그 외는 `random.choice`).

---

## 10. 공격 오브젝트 (game/attacks.py)

공통 부모 `Attack` 하나 + 자식 6개 (보스 공격 5종 + 플레이어 반격 `CounterSlash`, 상속 1단계). 공통 필드: `x, y, radius, pattern_key, done`.
공통 메서드: `update(dt, player, boss)`, `draw(draw)`, `can_hit_now(player) -> bool`, `on_parried(player, boss)`.
`can_hit_now`는 "지금 이 순간 플레이어와 겹치는가"만 판단하고, 맞았는지/막았는지 결정은 `battle.py`의 판정 함수 한 곳에서 한다.

| 클래스 | 동작 | 판정 | 패링 성공 시 |
| --- | --- | --- | --- |
| `Slash` (흰) | 보스 위치에서 플레이어 쪽으로 150 px/s 직선 검기, 반지름 8 | 원-원 충돌 | 사라지고, 칼끝에서 `CounterSlash` 발사 |
| `Slam` (빨강) | 플레이어 발밑에 반지름 28 경고 원 표시, 0.7초 뒤 폭발(폭발 그림 0.2초) | 폭발하는 프레임 한 번만 판정. 플레이어가 움직이지 않으니 항상 범위 안 | 패링 불가. **구르기 무적으로만 피함** |
| `Wave` (파랑) | 보스 중심에서 링이 140 px/s로 퍼짐, 두께 8, 반지름 340에서 끝 | `abs(거리 - 링반지름) < 8 + 플레이어반지름` | 링은 계속 퍼져 나가고, 칼끝에서 `CounterSlash` 발사. **회피 무적이 안 통함** |
| `Boomerang` (노랑) | 플레이어 쪽으로 170 px/s, 160px 날아가면(플레이어를 지나 바로 아래, y≈222) 또는 화면 끝에 닿으면 매 프레임 보스 방향으로 꺾어 되돌아옴 | 원-원 | 나갈 때: 패링 불가. 돌아올 때: 패링하면 **금색 팔레트로 바뀌고 잔상 2개**를 달고 250 px/s로 보스에게 날아가 맞으면 반격 데미지. 패링 못 하고 보스에 도착하면 그냥 사라짐 |
| `Orb` (초록) | 플레이어 쪽으로 90 px/s, 반지름 6. 3페이즈에선 ±20° 부채꼴 3발 | 원-원 | `player.parry_direction` × 200 px/s로 반사, `reflected=True`. 반사된 탄은 기둥에 닿으면 기둥 파괴, 보스에 닿으면 반격 데미지(기둥이 남아 있으면 "BLOCK" 표시만), 화면 밖이면 사라짐 |

- 한 공격은 플레이어에게 **한 번만** 맞는다 (`hit_done` 플래그).
- 반사된 탄(`reflected=True`)은 플레이어를 맞추지 않는다.
- `CounterSlash` (금색 반격 검기): 플레이어 칼끝에서 보스 중심 방향으로 400 px/s (약 0.2초). 반지름 8. 보스 원(반지름 22)에 닿으면 `battle.damage_boss(player.attack)` 후 사라짐. 플레이어를 맞추지 않는다.
- **보스 데미지는 전부 "무언가가 보스에게 날아가서 닿는 순간" 한 곳(`damage_boss`)에서만 들어간다.** 패링하는 순간 바로 체력을 깎지 않는다. 발표 때 "막는다 → 되돌려준다 → 맞힌다" 흐름으로 설명.
- 3페이즈 기둥이 남아 있는 동안(`boss.shielded`)은 `damage_boss`가 데미지 대신 `BLOCK` 글자만 띄운다.

---

## 11. 판정 (game/battle.py의 핵심 함수 1개)

```python
def resolve_contact(self, attack):
    # 1) 피격 무적 중이면 무시
    # 2) 패링 판정 중 + 이 공격이 지금 패링 가능 + 방향이 맞음(is_facing) → 패링 성공
    #       attack.on_parried(...) → 반격 오브젝트 생성(CounterSlash) 또는 반사/되받기
    #       player.on_parry_success(), 히트스톱, 스파크
    # 3) 회피 중 + 이 공격이 회피 가능 → 그냥 통과
    # 4) 그 외(방향 틀린 패링 포함) → player.take_hit(), 화면 흔들림

def is_facing(self, attack):   # 방향 패링 규칙의 내적 판정 한 줄
```
발표 때 "모든 공격은 이 함수 하나에서 판정된다"고 설명할 수 있게 **이 순서 그대로, 한 곳에만** 둔다.
`Boomerang`처럼 상황에 따라 패링 가능 여부가 바뀌는 건 `attack.is_parryable()` 메서드로 묻는다 (기본은 패턴 데이터 값을 돌려줌).

---

## 12. 보스 (game/boss.py)

상태 머신:
```
idle(대기) ──시간 끝──▶ warn(예고: 패턴 색 깜빡임) ──시간 끝──▶ attack(공격 오브젝트 생성)
   ▲                                                              │
   └────────── recover(내가 만든 공격이 전부 끝날 때까지 대기) ◀────┘
```
- 필드: `hp, max_hp=30, phase, state, timer, current_pattern, shielded, flash_timer`
- `update(dt, battle)`: 상태별 타이머 처리. attack 상태에 들어갈 때 `battle.spawn_attack(...)` 호출.
- `take_damage(amount)`: `shielded`면 무시. 체력 감소, 피격 시 0.1초 흰색 깜빡임.
- 페이즈 전환: 체력이 20 이하가 되면 2, 10 이하가 되면 3.
  - 전환할 때 화면의 공격 전부 제거, 1.2초 동안 `PHASE 2` 배너 + 보스 무적 + 공격 안 함.
  - 3페이즈 진입 시 방패 기둥 3개 생성, `shielded=True`. 기둥이 전부 부서지면 `shielded=False` + `SHIELD BROKEN` 배너 0.8초.
- 예고 연출: 보스 주위에 패턴 색 원(외곽선 2~3px)을 8Hz로 깜빡이기.

---

## 13. 전투 씬 (game/battle.py)

```python
class BattleScene:
    def __init__(self, character, start_phase=1)
    def update(self, dt, inp)     # 순서: 히트스톱 처리 → 플레이어 → 보스 → 공격들 → 판정 → 기둥 → 종료 체크
    def draw(self, draw, image)   # 순서: 배경 → 기둥 → 보스 → 공격 → 플레이어 → 이펙트 → HUD → 배너
    def spawn_attack(self, pattern_key)
    def resolve_contact(self, attack)
    def damage_boss(self, amount)
```
- 배경은 `BattleScene` 만들 때 `draw_background()`로 한 장 만들어 두고, `draw()` 첫 줄에서 `image.paste(self.bg, (0, 0))`.
- 시작하면 `READY` 0.6초 → `FIGHT!` 0.4초 후 보스 행동 시작.
- 재도전 시작 페이즈: 보스 체력을 해당 페이즈 시작값(30/20/10)으로, 3페이즈면 기둥 생성. 플레이어 체력은 가득.
- 기둥: 체력 1, 반지름 12 원으로 판정. 반사탄만 부술 수 있음.
- 기록: 전투 시간, 패링 성공 횟수 → 결과 화면에 표시.
- 종료: 보스 체력 0 → 0.8초 연출 후 Result(CLEAR) / 플레이어 체력 0 → Result(GAME OVER, 현재 페이즈 저장).

### 연출 (게임 느낌 담당, 코드는 짧게)
| 연출 | 방법 |
| --- | --- |
| 히트스톱 | 패링 성공 시 0.08초 동안 update를 건너뜀 |
| 화면 흔들림 | 피격 시 0.25초 동안 그릴 때 전체 오프셋을 ±3px 랜덤 |
| 패링 스파크 | 부딪힌 위치에 0.15초간 커지는 노란 원 + 짧은 선 몇 개 |
| 피격 깜빡임 | 무적 중 플레이어를 2프레임마다 안 그림 |
| 보스 피격 | 0.1초 흰색 팔레트 스프라이트 + 2px 위로 밀렸다 복귀 |
| 데미지 숫자 | 보스 오른쪽 위에 `-공격력` 16px GOLD, 검은 테두리(상하좌우 2px로 4번 먼저 그림). 0.5초 동안 12px 떠오르고 마지막 0.2초는 2프레임마다 깜빡이며 사라짐 |
| BLOCK | 보호막 중에 맞으면 보스 위에 `BLOCK` 8px DIM, 0.4초 |

FPS가 떨어져도 고정 타임스텝 덕분에 **게임 속도는 그대로**라는 점을 CODE_GUIDE에 적는다.

---

## 14. 기타 씬 (game/scenes.py)

| 씬 | 내용 | 입력 |
| --- | --- | --- |
| `TitleScene` | `BROKEN BLADE` 큰 글자, 부러진 칼 도트, `PRESS ANY BUTTON` 깜빡임 | 아무 버튼 → Select |
| `SelectScene` | 가운데 캐릭터 도트 3배 확대, 이름·한 줄 설명, HP·ATK·PARRY 막대 3개, 좌우 화살표 | LEFT/RIGHT 변경, **B 선택**, A 타이틀 |
| `ResultScene` | `CLEAR` 또는 `GAME OVER`, 캐릭터 이름, 시간, 패링 횟수 | CLEAR: B → Title / GAME OVER: B 재도전, A → Title |

화면 아래에 조작 안내를 작게 표시 (예: `B: SELECT  A: BACK`).

---

## 15. 그래픽 (game/sprites.py)

- 도트는 **문자열 리스트**로 그린다. 한 글자 = 한 픽셀, `.` = 투명.
```python
PLAYER = [
    "....HHHH....",
    "...HHHHHH...",
    ...
]
def make_sprite(rows, palette, scale=2):  # → RGBA PIL 이미지
```
- 붙일 때 `image.paste(sprite, (x, y), sprite)` (알파를 마스크로).
- 필요한 스프라이트: 플레이어(16×16, 기본/패링/회피 3장), 보스 기사(24×24 ×2), 기둥(8×12 ×2), 하트(7×6), 타이틀용 부러진 칼·조각, 배경용 횃불·깃발.
- 캐릭터 3명은 같은 `PLAYER` 그림에 팔레트만 다르게. 보스 피격용 흰색 버전도 팔레트로 만든다.
- 모든 스프라이트는 모듈 로드 시 또는 씬 생성 시 **한 번만** 만든다.
- 폰트: **Press Start 2P** (Google Fonts, SIL OFL). `assets/fonts/PressStart2P-Regular.ttf`와 `assets/fonts/OFL.txt`를 레포에 넣는다 (google/fonts GitHub 레포의 `ofl/pressstart2p/`에서 받기).
  - `get_font(size)` — 위 TTF를 `ImageFont.truetype`으로 열고, 실패하면 `ImageFont.load_default()`. 크기는 **8, 16, 24만** 쓴다 (8의 배수라 픽셀이 안 깨짐).
  - 경로는 `__file__` 기준으로 만들어서 어디서 실행해도 찾게 한다.
  - 글자 가운데 정렬은 `draw.textbbox()`로 폭을 재서 계산하는 헬퍼 `draw_text_center(draw, y, text, size, color)` 하나로 통일.

---

## 16. 구현 순서 = 이슈 목록 (위에서부터 하나씩, 20장 절차로)

| # | 이슈 제목 (`[타입] 제목`) | 내용 |
| --- | --- | --- |
| 1 | `[docs] 설계서와 디자인 확정값 추가` | `docs/SPEC.md`(이 문서) 커밋, Press Start 2P 폰트·OFL 라이선스 추가 |
| 2 | `[feat] 입력 처리·씬 구조·PC 미리보기 창` | `config`, `input`, `app`, `loop.run`의 `running`, `preview.py`, `main.py` 교체, `demo_scene.py` 삭제, Title/Select 빈 씬 |
| 3 | `[feat] 도트 스프라이트·폰트·전투 배경` | `sprites`(make_sprite, get_font, draw_text_center), `background` |
| 4 | `[feat] 타이틀·캐릭터 선택 화면` | `characters`, Title·Select 완성 |
| 5 | `[feat] 플레이어 패링·회피와 방향 패링` | `player`, 방향 표시, 빈 `BattleScene` |
| 6 | `[feat] 보스 상태 머신과 1페이즈 공격` | `patterns`, `boss`, `Slash`·`Slam` |
| 7 | `[feat] 판정·반격 검기·HUD·결과 화면` | `resolve_contact`, `is_facing`, `CounterSlash`, `damage_boss`, HUD, `ResultScene` → **1페이즈 끝까지 플레이 가능** |
| 8 | `[feat] 2페이즈 회피 불가 파동·부메랑` | `Wave`, `Boomerang`(되받기), 페이즈 전환 배너 |
| 9 | `[feat] 3페이즈 반사탄·방패 기둥` | `Orb`, 기둥·RUBBLE, 보호막·BLOCK·SHIELD BROKEN |
| 10 | `[design] 히트스톱·흔들림·스파크·데미지 숫자 연출` | 13장 연출 표 전부 |
| 11 | `[test] 화면 없이 돌리는 스모크 테스트` | `tools/smoke_test.py` (17장) |
| 12 | `[docs] README와 발표용 코드 설명서` | 19장 README 수정, 18장 `docs/CODE_GUIDE.md` |

중간에 버그를 발견하면 그 자리에서 `[fix]` 이슈를 따로 만들어 같은 절차로 처리한다 (지금 작업 브랜치에 몰래 섞지 않음).

---

## 17. 검증 (Claude Code가 직접 할 것)

- `python -m py_compile`로 전체 문법 확인.
- `grep`으로 `game/` 안에 `board`, `digitalio`, `adafruit`, `tkinter`, `pygame`, `numpy` import가 없는지 확인.
- `tools/smoke_test.py`: 화면 없이 `App`을 만들고, **캐릭터 3명 각각** 랜덤 버튼 입력으로 게임 시간 5분씩 `update`/`draw`를 돌려 예외가 없어야 한다. 추가로 "공격이 닿기 직전에 맞는 방향으로 B를 누르는" 간단한 자동 입력(테스트 코드 안에서 공격 위치를 보고 방향 계산)으로 CLEAR까지 가는지, "아무것도 안 누름"으로 GAME OVER → 재도전까지 가는지 확인. 결과(도달한 페이즈, CLEAR/GAME OVER 여부)를 출력.
- 프레임당 평균 `update+draw` 시간도 출력 (PC 기준 참고값).

파이 실기 확인과 미리보기 창 확인은 학생이 한다.

---

## 18. docs/CODE_GUIDE.md (발표용) 구성

1. **한 장 요약**: 3장 흐름도 + 씬 전환도
2. **파일별 역할** 표
3. **함수 단위 설명**: 파일마다 함수/메서드 이름 + 1~2줄 설명 (무엇을, 왜)
4. **핵심 로직 5개 자세히** (발표에서 시간 쓸 부분)
   - 고정 타임스텝 루프: FPS가 떨어져도 게임 속도가 일정한 이유
   - 상태 머신: 플레이어·보스·씬
   - 판정 함수 `resolve_contact`: 패링 > 회피 > 피격 순서
   - 방향 패링: 선입력 버퍼, 내적으로 방향 맞는지 판정, 반사 벡터
   - 데이터 기반 패턴·캐릭터: 숫자만 바꿔서 밸런스 조절
5. **하드웨어 연결**: SPI 디스플레이(62MHz, 30fps 한계), GPIO 풀업 버튼(눌리면 LOW), polling으로 채터링 대응, `game/`과 `hw/` 분리 이유
6. **예상 질문과 답** 10개 정도 (예: 왜 pygame 대신 Pillow? 충돌 판정은 어떻게? 패링 판정 시간은 왜 캐릭터마다 다른지? 공격이 한 번만 맞게 하는 방법? 30fps 넘게 안 나오는 이유?)

문장은 학생이 말로 읽을 수 있게 쉬운 한국어로.

---

## 19. README.md 수정

- 개발 환경 표의 미리보기: `pygame` → `tkinter`
- 캐릭터 3종 표 추가
- 실행 방법에 PC 미리보기 추가 (Windows·맥 공통): `python preview.py` (방향키 패링 방향, Z 회피, X 패링)
- 조작법 표: 조이스틱은 "패링 방향 지정 (이동 없음)"으로 고치고, 회피는 "제자리 구르기, 구르는 동안 무적"으로
- 개발 일지에 이번 작업 한 줄 요약

---

## 20. GitHub 작업 절차와 문구 양식 (산학 프로젝트 FINTRIS 방식 그대로)

### 준비 (한 번만)
- `gh auth status`로 로그인 확인. `gh label list`, `gh api repos/seunguk925/broken-blade/milestones`로 **이미 있는 라벨·마일스톤 이름을 확인해서 그대로 쓴다** (새로 만들지 않음). 마일스톤은 `3주차`에 해당하는 것.
- README의 브랜치 네이밍 예시를 FINTRIS 실제 방식인 `feat/{이슈번호}-{한글-설명}`으로 맞춘다 (이슈 12의 README 정리 때 같이).

### 이슈 하나당 한 바퀴
1. `git checkout dev && git pull origin dev`
2. **이슈 만들기** (`gh issue create`, Feature/Bug/Refactor 템플릿 구조 그대로, 라벨·마일스톤·assignee `@me`)
3. **브랜치**: `git checkout -b feat/{이슈번호}-{한글-설명}` (예: `feat/12-보스-상태-머신`, 버그면 `fix/…`, 리팩터면 `refactor/…`)
4. **커밋 여러 개**: 한 커밋 = 한 가지 일. 이슈 하나에 보통 3~6개.
5. `git push -u origin 브랜치`
6. **PR 만들기** (`gh pr create --base dev`, 레포의 PR 템플릿 구조 그대로)
7. 17장 검증(문법·import·스모크 테스트) 통과 확인 후 `gh pr merge --merge --delete-branch` (merge 커밋 방식, "Merge pull request #…"가 남도록)
8. 다음 이슈로.

### 이슈 문구
- 제목: `[feat] 초불이 애니메이션 엔진·방 컨트롤러` 같은 형식 → 이 게임이면 `[feat] 보스 상태 머신과 1페이즈 공격`
- `## ✨ 기능 설명`: 2~3문장, **"~합니다." 존댓말**. 무엇을 왜 만드는지.
- `## 📌 작업 내용`: 체크박스 5~8개, **명사형·"~하기" 짧은 구절**. 주제와 세부는 콜론, 곁가지는 괄호.
  - 예: `- [ ] 보스: 대기 · 예고 · 공격 · 회복 상태 전환`
  - 예: `- [ ] 예고: 패턴 색 원을 8Hz로 깜빡이기`
  - 예: `- [ ] 같은 패턴이 3번 연속 나오지 않게 하기 (그 외는 무작위)`
- 이모지·말투는 템플릿에 있는 것 외에 더 넣지 않는다.

### 커밋 문구
- `type: 무엇을 ~하기 (#이슈번호)` — 한국어, 동사는 "~하기/~추가/~고치기"처럼 짧게. 끝에 마침표 없음.
- 예 (FINTRIS 실제 커밋 말투):
  - `feat: 초불이 스프라이트 등록표와 애니메이션 엔진 추가 (#80)`
  - `fix: 말풍선은 자리에 도착한 뒤 띄우고, 사용자가 시킨 이동은 더 빨리 걷기 (#80)`
  - `refactor: InstitutionLogo를 shared로 옮기기 (#76)`
- 이 게임 예: `feat: 보스 예고·공격·회복 상태 전환하기 (#12)`, `fix: 방향이 틀린 패링은 피격으로 처리하기 (#13)`
- 타입은 README Commit Convention 표(`feat` `fix` `refactor` `design` `test` `docs` `chore`).

### PR 문구
- 제목: `[feat] #12 보스 상태 머신과 1페이즈 공격` (이슈 제목과 같게, 번호만 앞에)
- 본문은 레포 `.github/PULL_REQUEST_TEMPLATE.md` 섹션 그대로 채운다:
  - `## 📌 관련 이슈`: `- close #12`
  - `## ✨ 작업 내용`: 무엇을 했는지 3~6줄. 파일·함수 이름은 백틱.
  - `## 🎮 화면`: 캡처를 못 붙이면 섹션을 지운다.
  - `## 🧪 테스트`: `- 환경: Windows 미리보기`, `- FPS: 파이 실측 전`, 그리고 실제로 확인한 것을 체크박스로 (스모크 테스트 결과 수치 포함).
  - `## 🔍 리뷰 포인트` (템플릿에 없으면 `## 🧪 테스트` 아래에 추가): 판단이 필요했던 부분, **이번 범위에서 뺀 것**을 "~했습니다/~입니다" 존댓말로.
  - `## ✅ 체크리스트`: 사실인 것만 체크. "라즈베리파이에서 30fps"는 실기 확인 전이므로 **체크하지 않는다**.
- FINTRIS PR #82처럼 테스트에 "무엇을 몇 번 돌려서 무엇을 확인했는지"를 구체적으로 쓴다 (예: "캐릭터 3명 × 게임 시간 5분 랜덤 입력으로 예외 없음").

---

## 부록 A. 디자인 확정값 (디자인 초안에서 옮김)

### A-1. 도트 격자 (`game/sprites.py`에 그대로 복사)

한 글자 = 한 픽셀, `.` = 투명. 게임에서는 `scale=2`로 그린다 (하트·깃발은 `scale=1`, 타이틀 칼은 `scale=3`, 선택·클리어 화면 캐릭터는 `scale=4`). 플레이어는 16×16이라 게임에서 32×32.

```python
PLAYER_IDLE = [  # 16×16. 부러진 칼을 세워 든 자세. 칼날은 가드 위로 짧게, 끝은 사선으로 부러짐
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
PLAYER_PARRY = [  # 손잡이 왼쪽 위 → 칼날 오른쪽 아래 45도 사선으로 막는 자세 + 불꽃(Y)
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
BOSS = [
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
]   # 24×22 (아래 2줄은 비워서 24×24 칸 안에 그림)
PILLAR = [
    "OOOOOOOO", "OGGGGGGO", "OOOOOOOO", ".OSSSsO.", ".OSSSsO.", ".OSGSsO.",
    ".OSSSsO.", ".OSSSsO.", ".OSSSsO.", "OOOOOOOO", "OGGGGGGO", "OOOOOOOO",
]
RUBBLE = ["...OO...", ".OOSsO..", "OSSSsSOO", "OOOOOOOO"]   # 기둥 자리 아래쪽에 맞춰 그림
HEART = [".HH.HH.", "HhHHHHH", "HHHHHHH", ".HHHHH.", "..HHH..", "...H..."]
TITLE_BLADE = [  # 14×25, 끝이 톱니처럼 부러진 장검. 타이틀에서 scale 3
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
TITLE_SHARD = [  # 떨어져 나간 칼 조각. 칼 오른쪽 위에 띄움
    "....OO",
    "...OWO",
    "..OWwO",
    ".OWwO.",
    "OWwO..",
    "OwO...",
    ".O....",
]
TORCH = [  # 배경 횃불, scale 2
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
BANNER = [  # 배경 깃발, scale 1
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
```

### A-2. 팔레트

```python
PLAYER_BASE = {"O": (26, 22, 38), "V": (32, 36, 58), "W": (230, 238, 245), "w": (154, 166, 184),
               "S": (217, 180, 138), "B": (107, 74, 43), "b": (58, 42, 34), "G": (201, 161, 74), "Y": (255, 210, 63)}
# W·w = 칼날 밝은/어두운 면, G = 가드·버클, B = 칼 손잡이, b = 허리띠, S = 장갑, Y = 패링 불꽃
# 캐릭터별로 A(갑옷), a(갑옷 그림자), c(가슴 문장)만 바꿔서 PLAYER_BASE와 합친다
GUARD_PAL     = {"A": (127, 147, 176), "a": (77, 94, 122),  "c": (232, 193, 90)}
BERSERKER_PAL = {"A": (192, 80, 74),   "a": (126, 46, 51),  "c": (242, 209, 107)}
SHIELD_PAL    = {"A": (95, 158, 110),  "a": (53, 104, 73),  "c": (232, 193, 90)}

BOSS_PAL  = {"P": (163, 50, 74), "O": (18, 15, 28), "K": (59, 53, 82), "k": (38, 33, 58),
             "L": (107, 99, 144), "E": (255, 90, 78), "G": (201, 161, 74),
             "W": (223, 230, 238), "w": (138, 150, 168), "S": (107, 99, 144)}
BOSS_FLASH_PAL = {k: (255, 255, 255) for k in BOSS_PAL}   # 피격 깜빡임
BOSS_FLASH_PAL["O"] = (255, 176, 176)

PILLAR_PAL = {"O": (18, 15, 28), "G": (201, 161, 74), "S": (140, 134, 168), "s": (92, 86, 120)}
HEART_FULL  = {"H": (255, 90, 110), "h": (255, 194, 201)}
HEART_EMPTY = {"H": (58, 52, 80),   "h": (58, 52, 80)}
TITLE_PAL  = {"O": (42, 36, 64), "W": (230, 238, 245), "w": (154, 166, 184), "G": (232, 193, 90),
              "g": (160, 122, 44), "B": (107, 74, 43), "b": (74, 50, 29), "R": (255, 75, 75)}
TORCH_PAL  = {"y": (255, 138, 61), "Y": (255, 184, 75), "F": (255, 210, 63), "W": (255, 243, 176), "O": (58, 52, 80)}
BANNER_PAL = {"O": (18, 15, 28), "G": (201, 161, 74), "R": (110, 31, 51), "Y": (201, 161, 74)}
BOOMERANG_PAL = {"Y": (255, 210, 63), "y": (255, 243, 176), "O": (58, 42, 16)}
ORB_PAL       = {"O": (18, 48, 28),  "G": (94, 224, 122),  "h": (216, 255, 224)}
ORB_REFLECTED = {"O": (58, 74, 16),  "G": (216, 255, 107), "h": (255, 255, 255)}
BOOMERANG_GOLD = {"Y": (255, 229, 138), "y": (255, 255, 255), "O": (90, 68, 16)}   # 되받은 부메랑
SPARK_PAL     = {"Y": (255, 210, 63), "W": (255, 255, 255)}
```

### A-3. 색 (`game/config.py`)

| 이름 | 값 | 쓰는 곳 |
| --- | --- | --- |
| BG | #0f1124 | 타이틀·선택·결과 배경 |
| FLOOR | #161a33 | 전투 바닥 |
| WALL / WALL_LINE | #1d1a33 / #262242 | 성벽(y 14~100), 12px마다 1px 줄 |
| LINE | #2a2f55 | 구분선, 빈 스탯 칸, 박스 테두리 |
| HUD | #0d0f1f | 위아래 HUD 띠, 배너 바탕 |
| TEXT / DIM / MUTED | #f2efe6 / #8b88a8 / #5b5878 | 본문 / 보조 / 조작 안내 |
| GOLD | #e8c15a | 강조, 페이즈 표시, 선택 표시 |
| BOSS_HP / BOSS_HP_HI / BOSS_HP_BG / BOSS_HP_BORDER | #ff4b4b / #ff8a7a / #2a0f1a / #3a3450 | 보스 체력바 |
| SHADOW | #0c0e20 | 보스·플레이어 발밑 타원 |
| PEDESTAL | #232848 | 선택·클리어 화면 발판 타원 |
| NORMAL / UNBLOCK / UNDODGE / BOOMERANG / REFLECT | #ffffff / #ff4b4b / #4ba3ff / #ffd23f / #5ee07a | 패턴 예고 색 |
| REFLECTED | #d8ff6b | 반사된 탄 + 잔상 |
| STAT_HP / STAT_ATK / STAT_PARRY | #ff5a6e / #ffb84b / #4ba3ff | 선택 화면 스탯 칸 |

### A-4. 화면별 좌표 (240×240 기준)

**공통 전투 화면**
- 위 HUD: (0,0)~(240,14) HUD색. `P1` 8px GOLD at (4,3). 체력바 테두리 (24,3) 212×8 1px BORDER, 안쪽 (25,4)부터 폭 `210 × hp / 30`, 높이 6 BOSS_HP, 윗줄 2px BOSS_HP_HI. 흰 눈금 1×6 at x=95, x=165 (HP 10·20 = 페이즈 경계).
- **배경은 `draw_background()` 함수가 시작할 때 240×240 이미지 한 장에 한 번만 그리고, 매 프레임 그 이미지를 통째로 붙여넣는다** (성능 + 설명 포인트). 그리는 순서:
  1. 성벽 줄눈 (0,14) 240×82 #141228 → 벽돌: 줄 k=0..6, y=14+12k, 홀수 줄은 12px 밀어서 x=-12+(k%2)*12+24i 에 (x+1, y+1) 크기 22×11 (마지막 줄은 y=95까지만). 색은 `['#1f1b36','#221e3b','#1c1832'][(k*7+i*3)%3]`.
  2. 벽 아래 턱 (0,96) 240×4 #15132a, 그 아래 (0,100) 2px LINE.
  3. 바닥 줄눈 (0,102) 240×124 #12152b → 바닥 타일: 줄 k=0..7, y=102+16k, 홀수 줄 12px 밀기, (x+1,y+1) 크기 22×15 (y=225까지만), 색 `['#161a33','#181c37','#151931'][(k*5+i*2)%3]`.
  4. 금 간 자국 1px 선 #0e1126: (30,140,6×1) (35,141,1×4) (196,170,1×6) (197,175,5×1) (60,204,4×1) (150,122,1×3).
  5. 성문(보스 뒤): 바깥 틀 #2c2747 = 사각형 (78,42)~(162,100) + 위쪽 반원(지름 84, 위 y=24). 안쪽 #0a0914 = 사각형 (84,66)~(156,100) + 반원(지름 72, 위 y=30). 쇠창살 #3b3552: 세로 2×40 at x=90,99,108,117,126,135,144 (y=48~88, 아래 12px은 비워서 반쯤 올라간 문), 가로 72×2 at y=60, 78. 쐐기돌 (116,24) 8×6 #c9a14a.
  6. 횃불 빛 원 지름 28 #2b2140 중심 (22,46), (218,46) → TORCH scale 2 at (17,34), (213,34).
  7. 깃발 BANNER scale 1 at (52,20), (176,20).
- 보스 발밑 타원 (92,82) 56×8, 플레이어 발밑 타원 = 플레이어 왼쪽 위 기준 (-2, +28) 36×6, 색 #0c0e20.
- 예고 링: 보스 중심 (120,62), 지름 68, 두께 2, 패턴 색, 8Hz 깜빡임 (켜짐 1/16초, 꺼짐 1/16초).
- 3페이즈 기둥이 남아 있는 동안 보스 주위에 지름 80 점선 원 #8c86a8 (보호막 표시).
- 아래 HUD: (0,226)~(240,240). 하트 7×6을 (4 + i×9, 230)부터 최대 체력만큼, 잃은 칸은 HEART_EMPTY. 캐릭터 이름 8px DIM 오른쪽 끝(오른쪽 여백 4) y=229.
- 공격 그림: Slash = 지름 24 원의 아래쪽 호(`draw.arc`, 두께 3, 흰색) + 12px 뒤에 같은 모양 잔상(어두운 색으로). Slam = 반지름 28 빨간 원 외곽선 + 안쪽 반지름 18 원 + 중앙 십자 14px. Wave = 두께 4 파란 원 + 6px 안쪽에 두께 1 원. Boomerang/Orb/Spark = 위 격자. CounterSlash = 지름 24 원의 **위쪽** 호(두께 3, GOLD #e8c15a) + 뒤로 14px 간격 잔상 2개(색을 어둡게: #8a7236, #4a3f22).
- 배너: y=106~134, HUD색 띠 + 위아래 1px 선(글자색), 16px 글자 가운데. READY(TEXT) / FIGHT!(GOLD) / PHASE 2·PHASE 3(GOLD) / SHIELD BROKEN(REFLECT 초록).

**타이틀**: 배경 BG, 바닥 (0,176)~ FLOOR + 2px LINE. TITLE_BLADE scale 3 at (99,12), TITLE_SHARD scale 3 at (144,6), 반짝임 점 #fff3b0: 2×2 at (139,8), (160,30), 1×1 at (152,2). `BROKEN` 16px TEXT y=100, `BLADE` 16px GOLD y=122, `PARRY OR PERISH` 8px DIM y=146, `PRESS ANY BUTTON` 8px TEXT y=196 (깜빡임), `A:DODGE  B:PARRY` 8px MUTED y=222. 모두 가운데 정렬.

**캐릭터 선택**: `CHOOSE YOUR WARDEN` 8px GOLD y=10. 발판 타원 (80,82) 80×14 PEDESTAL. 캐릭터 IDLE scale 4 at (88,22). 좌우 화살표 `<` `>` 16px GOLD at (40,62), (186,62). 이름 16px TEXT y=108, 설명 8px DIM y=130 (`BALANCED GATEKEEPER` / `ALL-IN, TIGHT PARRY` / `TOUGH, WIDE PARRY`). 스탯 3줄 y=150, 166, 182: 라벨 8px TEXT at x=24 (`HP`,`ATK`,`PARRY`), 칸 10×6 간격 2를 x=76부터 (HP 최대 8칸, ATK 5칸, PARRY 3칸: 0.13→1, 0.20→2, 0.30→3), 값 8px DIM 오른쪽 정렬 x=220까지 (`5`, `3`, `0.20S`). 페이지 점 6×6 간격 6 가운데 y=202 (현재 GOLD, 나머지 LINE). `B:SELECT  A:BACK` 8px MUTED y=224.

**결과 CLEAR**: `CLEAR` 24px GOLD y=30. 발판 (80,116) 80×12, 캐릭터 scale 4 at (88,58). 박스 (40,140) 160 폭, 1px LINE 테두리, 안쪽 여백 8, 줄 간격 14: `WARDEN`/이름, `TIME`/`02:14`, `PARRY`/횟수 (왼쪽 DIM, 오른쪽 TEXT 정렬). `B:TITLE` 8px MUTED y=222.

**결과 GAME OVER**: `GAME OVER` 16px BOSS_HP y=30. 보스 scale 2 at (96,66)을 어둡게(팔레트 색에 0.55 곱하기). `FALLEN AT PHASE N` 8px DIM y=128. 박스 (40,146) 같은 형식. `B:RETRY  A:TITLE` 8px MUTED y=222.
