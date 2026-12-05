from PIL import Image, ImageDraw

from hw.display import Display, WIDTH, HEIGHT
from hw.buttons import Buttons
from game import config
from game.app import App
from game.fps import FpsCounter
from game.input import Input
from game.loop import run


def main():
    display = Display()

    try:
        buttons = Buttons()
        inp = Input()
        app = App()
        fps = FpsCounter()

        # 프레임 이미지는 한 번만 만들어서 계속 덮어 그린다
        image = Image.new("RGB", (WIDTH, HEIGHT))
        draw = ImageDraw.Draw(image)

        def update(dt):
            inp.update(buttons.pressed(), dt)
            app.update(dt, inp)

        def render():
            app.draw(draw, image)
            if config.SHOW_FPS:
                draw.text((2, 2), f"FPS {fps.fps:.1f}", fill="white")
            display.show(image)
            fps.tick()

        run(update, render, step=config.STEP)
    except KeyboardInterrupt:
        pass
    finally:
        display.close()


if __name__ == "__main__":
    main()
