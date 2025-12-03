import time

from contextlib import contextmanager

from bsgs import Window  # , vec2
from models import Mesh
from vmath import vec2

width = 400
height = 300

################
# R E L E A S E
################


class Vec3:
    def __init__(self, x, y, z):
        self.x = x
        self.y = x
        self.z = z


points = [0]*8  # X     Y     Z
# -----------------------------------
points[0] = Vec3(-0.5, -0.5, -0.5)
points[1] = Vec3(0.5, -0.5, -0.5)
points[2] = Vec3(0.5,  0.5, -0.5)
points[3] = Vec3(-0.5,  0.5, -0.5)

points[4] = Vec3(-0.5, -0.5, 0.5)
points[5] = Vec3(0.5, -0.5, 0.5)
points[6] = Vec3(0.5,  0.5, 0.5)
points[7] = Vec3(-0.5,  0.5, 0.5)


def plotLine(x0, y0, x1, y1):
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    error = dx + dy

    while True:
        w.setPixel(x0, y0, 255, 255, 255, 40)
        e2 = 2 * error
        if e2 >= dy:
            if x0 == x1:
                break
            error = error + dy
            x0 = x0 + sx
        if e2 <= dx:
            if y0 == y1:
                break
            error = error + dx
            y0 = y0 + sy


@contextmanager
def BeginDrawing():
    w.startDraw()
    yield
    w.blit()


def game_loop(w):
    start_time = time.time()
    delta = 1.0  # displays the frame rate every 1 second
    counter = 0
    print(dir(w))
    while w.running():
        with BeginDrawing():
            plotLine(0, 0, width, height)

            counter += 1
            if ((now := time.time()) - start_time) > delta:
                print("FPS: ", counter / (time.time() - start_time))
                counter = 0
                start_time = now


if __name__ == "__main__":
    w = Window(width * 2, height * 2, "Hmmm title?")
    game_loop(w)
