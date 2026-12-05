from game import config


class TitleScene:
    def update(self, dt, inp):
        if inp.any_just_pressed():
            return SelectScene()
        return None

    def draw(self, draw, image):
        draw.rectangle((0, 0, config.WIDTH - 1, config.HEIGHT - 1), fill=config.BG)
        draw.text((80, 110), "BROKEN BLADE", fill=config.TEXT)


class SelectScene:
    def update(self, dt, inp):
        if inp.just_pressed("A"):
            return TitleScene()
        return None

    def draw(self, draw, image):
        draw.rectangle((0, 0, config.WIDTH - 1, config.HEIGHT - 1), fill=config.BG)
        draw.text((60, 110), "CHOOSE YOUR WARDEN", fill=config.GOLD)
