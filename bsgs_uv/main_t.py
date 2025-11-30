import time
import threading
import logging

from concurrent.futures import ThreadPoolExecutor

from contextlib import contextmanager


# from bsgs import Window  # , vec2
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
        # w.setPixel(x0, y0, 255, 255, 255, 40)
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


def edge_cross(a, b, p):
    ab = vec2(b.x - a.x, b.y - a.y)
    ap = vec2(p.x - a.x, p.y - a.y)
    return ab.x * ap.y - ab.y * ap.x


lock = threading.Lock()


def paint(x, y, v0, v1, v2, color):
    p = vec2(x, y)
    w0 = edge_cross(v1, v2, p)
    w1 = edge_cross(v2, v0, p)
    w2 = edge_cross(v0, v1, p)

    is_inside = w0 >= 0 and w1 >= 0 and w2 >= 0


def triangle_fill(v0, v1, v2, color):
    x_min = min(v0.x, v1.x, v2.x)
    y_min = min(v0.y, v1.y, v2.y)

    x_max = max(v0.x, v1.x, v2.x)
    y_max = max(v0.y, v1.y, v2.y)

    threads = list()

    for y in range(int(y_min), int(y_max)):
        for x in range(int(x_min), int(x_max)):
            x = threading.Thread(target=paint, args=(x, y, v0, v1, v2, color,))
            threads.append(x)
            x.start()
            # if is_inside:
            #     with lock:
            #         w.setPixel(x, y, *color, 255)

    for index, thread in enumerate(threads):
        logging.info("Main    : before joining thread %d.", index)
        thread.join()
        logging.info("Main    : thread %d done", index)


@contextmanager
def BeginDrawing():
    yield
    pass
    # w.startDraw()
    # yield
    # w.blit()


def game_loop():
    # plotLine(0, 0, width, height)
    start_time = time.time()
    delta = 1.0  # displays the frame rate every 1 second
    counter = 0
    # while w.running():
    while True:
        with BeginDrawing():
            # for x in range(width):
            #     for y in range(height):
            #         w.setPixel(x, y, 127, 127, 127, 255)
            # input_state = w.get_input_state()
            # print(input_state)
            triangle_fill(vertices[0], vertices[1],
                          vertices[2], [255, 255, 255])
            triangle_fill(vertices[3], vertices[2], vertices[1], [255, 0, 255])
            triangle_fill(vertices[4], vertices[1], vertices[0], [0, 0, 255])

            counter += 1
            if ((now := time.time()) - start_time) > delta:
                print("FPS: ", counter / (time.time() - start_time))
                counter = 0
                start_time = now


if __name__ == "__main__":
    # w = Window(width, height, "Hmmm title?")
    game_loop()
