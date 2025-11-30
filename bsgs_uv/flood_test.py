import time

from contextlib import contextmanager

from bsgs import Window
from models import Mesh
from vmath import vec2

width = 800
height = 600

################
# R E L E A S E
################

vertices = [
    vec2(40, 40),
    vec2(80, 40),
    vec2(40, 80),
    vec2(90, 90),
    vec2(75, 20),
]
foo = Mesh(name="root")
for vert in vertices:
    foo.add_vertex(vert)


def Interpolate(i0, d0, i1, d1):
    if i0 == i1:
        return d0
    values = []
    a = (d1 - d0) / (i1 - i0)
    d = d0
    for i in range(i0, i1):
        values.append(d)
        d = d + a
    return values


def swap(P0, P1):
    temp = P0
    P0 = P1
    P1 = temp
    return (P0, P1)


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
    # plotLine(0, 0, width, height)
    start_time = time.time()
    x = 1  # displays the frame rate every 1 second
    counter = 0
    while w.running():
        with BeginDrawing():
            for wi in range(width):
                for he in range(height):
                    w.setPixel(wi, he, 255, 128, 50, 255)

            counter += 1
            if (time.time() - start_time) > x:
                print("FPS: ", counter / (time.time() - start_time))
                counter = 0
                start_time = time.time()


if __name__ == "__main__":
    w = Window(width, height, "Hmmm title?")
    game_loop(w)
