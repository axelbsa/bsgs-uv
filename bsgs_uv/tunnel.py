import math
import random
import time

# from bsgs import Window
from faster_test import FastPixelRenderer
# from vmath import vec2

width = 800
height = 600


class Tunnel():
    state = {}

    def __init__(self):
        tex_size = 128
        self.state["textures"] = []

        t = [0] * tex_size * tex_size * 4
        for y in range(tex_size):
            for x in range(tex_size):
                i = (y * tex_size + x) * 4
                c = 64 if ((x & 16) ^ (y & 16)) else 128
                t[i + 0] = c
                t[i + 1] = c / 2
                t[i + 2] = c * 2
                t[i + 3] = 255
        self.state["textures"].append(t)

        t = [0] * tex_size * tex_size * 4
        for i in range(0, len(t), 4):  # This might be wrong
            c = random.random() * 128
            t[i + 0] = 255
            t[i + 1] = 128 + c
            t[i + 2] = 0
            t[i + 3] = 255
        self.state["textures"].append(t)

        t = [0] * tex_size * tex_size * 4
        for i in range(0, len(t), 4):  # This might be wrong
            c = 255 if random.random() > .95 else 0
            t[i + 0] = 0
            t[i + 1] = c
            t[i + 2] = c / 3
            t[i + 3] = 255
        self.state["textures"].append(t)

        self.state["textureSize"] = tex_size
        self.state["distanceOffset"] = 0
        self.state["angleOffset"] = 0

    def update(self, dt, _time, _config):
        self.state["distanceOffset"] += dt * 120
        self.state["angleOffset"] += dt * 0.3

    def draw(self, ctx, config, image_data, _time, _dt):
        # screenData = image_data["colors"]
        screenData = renderer.raw_buffer

        width, height = config
        halfW = width / 2
        halfH = height / 2
        distOffset = self.state["distanceOffset"]
        angleOffset = self.state["angleOffset"]

        sectionLength = 512
        fadeLength = 256

        distInSection = distOffset % sectionLength
        currentSectionIndex = math.floor(distOffset / sectionLength) % len(self.state["textures"])
        nextSectionIndex = (currentSectionIndex + 1) % len(self.state["textures"])
        textureData1 = self.state["textures"][currentSectionIndex]
        textureData2 = self.state["textures"][nextSectionIndex]
        textureSize = self.state["textureSize"]

        fade = 0
        if distInSection > sectionLength - fadeLength:
            fade = (distInSection - (sectionLength - fadeLength)) / fadeLength

        i = 0
        for y in range(height):
            for x in range(width):
                dx = x - halfW
                dy = y - halfH

                dist = math.sqrt(dx * dx + dy * dy) or 1
                angle = math.atan2(dy, dx) + angleOffset

                texU = angle / (2 * math.pi) * textureSize
                texV = (width * 8) / dist + distOffset
                texIndex = (math.floor(texV) & (textureSize - 1)) * textureSize * 4 + (math.floor(texU) & (textureSize - 1)) * 4

                fog = min(1.0, dist / (width / 2))
                r1 = textureData1[texIndex]
                g1 = textureData1[texIndex + 1]
                b1 = textureData1[texIndex + 2]

                finalFade = fade * max(0, 1.0 - (dist / (width / 3)))

                r2 = textureData2[texIndex]
                g2 = textureData2[texIndex + 1]
                b2 = textureData2[texIndex + 2]

                # print(f"screenData[i + x]: {type(i)}: {type(screenData)}")

                screenData[i] = int((r1 * (1 - finalFade) + r2 * finalFade) * fog)
                screenData[i + 1] = int((g1 * (1 - finalFade) + g2 * finalFade) * fog)
                screenData[i + 2] = int((b1 * (1 - finalFade) + b2 * finalFade) * fog)
                screenData[i + 3] = 255
                i += 4

        # ctx.putImageData(imageData, 0, 0)
        # renderer.set_pixel_batch_direct(coords, screenData)


def game_loop(renderer):
    start_time = time.time()

    tunnel = Tunnel()
    image_data = {
        "coords": [(x, y) for x in range(width) for y in range(height)],
        "colors": [0] * width * height,
    }

    while True:
        now = time.time()
        dt = (now - start_time)
        tunnel.draw(renderer, (width, height), image_data, None, dt)
        tunnel.update(dt, None, None)
        renderer.upload_to_gpu()
        start_time = now
        renderer.bind_for_rendering()


if __name__ == "__main__":
    renderer = FastPixelRenderer(width, height)
    # w = Window(width, height, r"B(ull)S(hit) G(raphics) S(ystem)")
    game_loop(renderer)
