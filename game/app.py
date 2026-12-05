from game.scenes import TitleScene


class App:
    """지금 보여 줄 씬 하나를 들고, update/draw를 그 씬에 넘긴다."""

    def __init__(self):
        self.scene = TitleScene()

    def update(self, dt, inp):
        # 씬이 다음 씬 객체를 돌려주면 교체, None이면 그대로
        next_scene = self.scene.update(dt, inp)
        if next_scene is not None:
            self.scene = next_scene

    def draw(self, draw, image):
        self.scene.draw(draw, image)
