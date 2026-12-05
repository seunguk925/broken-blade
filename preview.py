"""PC(Windows·맥) 미리보기. 라즈베리파이 없이 tkinter 창에서 게임을 돌린다.

조작: 방향키 = 패링 방향, Z = A(회피), X = B(패링)
"""
import tkinter as tk

from PIL import Image, ImageDraw, ImageTk

from game import config
from game.app import App
from game.fps import FpsCounter
from game.input import Input
from game.loop import run

SCALE = 2  # 240 화면을 480 창으로 키워서 보여 준다
KEYS = {
    "Up": "UP", "Down": "DOWN", "Left": "LEFT", "Right": "RIGHT",
    "z": "A", "Z": "A", "x": "B", "X": "B",
}


class PreviewWindow:
    """파이의 Display.show()와 Buttons.pressed()를 tkinter로 흉내 낸다."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Broken Blade")
        self.root.resizable(False, False)
        self.label = tk.Label(self.root, borderwidth=0)
        self.label.pack()
        self.photo = None
        self.keys = set()
        self.is_open = True

        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.root.bind("<FocusOut>", self.on_focus_out)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def on_key_press(self, event):
        # 꾹 누르면 KeyPress가 반복해서 오지만 set이라 한 번만 들어간다
        if event.keysym in KEYS:
            self.keys.add(KEYS[event.keysym])

    def on_key_release(self, event):
        if event.keysym in KEYS:
            self.keys.discard(KEYS[event.keysym])

    def on_focus_out(self, event):
        # 다른 창을 누르는 동안 뗀 키가 계속 눌린 걸로 남지 않게
        self.keys.clear()

    def on_close(self):
        self.is_open = False

    def running(self):
        return self.is_open

    def pressed(self):
        return set(self.keys)

    def show(self, image):
        big = image.resize((config.WIDTH * SCALE, config.HEIGHT * SCALE), Image.NEAREST)
        # PhotoImage를 변수에 잡아 두지 않으면 바로 지워져서 창이 비어 보인다
        self.photo = ImageTk.PhotoImage(big)
        self.label.configure(image=self.photo)
        # mainloop() 대신 매 프레임 창 이벤트를 처리해서 기존 게임 루프를 그대로 쓴다
        self.root.update()

    def close(self):
        self.root.destroy()


def main():
    window = PreviewWindow()
    inp = Input()
    app = App()
    fps = FpsCounter()

    # 프레임 이미지는 한 번만 만들어서 계속 덮어 그린다
    image = Image.new("RGB", (config.WIDTH, config.HEIGHT))
    draw = ImageDraw.Draw(image)

    def update(dt):
        inp.update(window.pressed(), dt)
        app.update(dt, inp)

    def render():
        app.draw(draw, image)
        if config.SHOW_FPS:
            draw.text((2, 2), f"FPS {fps.fps:.1f}", fill="white")
        window.show(image)
        fps.tick()

    try:
        run(update, render, step=config.STEP, running=window.running)
    except KeyboardInterrupt:
        pass
    finally:
        window.close()


if __name__ == "__main__":
    main()
