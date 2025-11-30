import time
from contextlib import contextmanager
from bsgs import Window
from models import Mesh
from vmath import vec2

width = 800
height = 600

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

# Edge cross product function


def edge_cross(a, b, p):
    return (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)

# Barycentric coordinate check


def point_in_triangle(v0, v1, v2, p):
    w0 = edge_cross(v1, v2, p)
    w1 = edge_cross(v2, v0, p)
    w2 = edge_cross(v0, v1, p)
    return w0 >= 0 and w1 >= 0 and w2 >= 0

# Fast scanline triangle rasterizer


def rasterize_triangle(v0, v1, v2, color):
    # Sort vertices by y-coordinate
    verts = sorted([v0, v1, v2], key=lambda v: v.y)
    vtop, vmid, vbot = verts[0], verts[1], verts[2]

    # Compute bounding box
    ymin = int(vtop.y)
    ymax = int(vbot.y)

    if ymin >= height or ymax < 0:
        return

    for y in range(ymin, ymax + 1):
        # Determine which edges define the active part of this scanline
        if y <= vmid.y:
            # Top half: between top and middle
            t = (y - vtop.y) / (vmid.y - vtop.y) if vmid.y != vtop.y else 0
            x_left = int(vtop.x + (vmid.x - vtop.x) * t)
        else:
            # Bottom half: between middle and bottom
            t = (y - vmid.y) / (vbot.y - vmid.y) if vbot.y != vmid.y else 0
            x_left = int(vmid.x + (vbot.x - vmid.x) * t)

        if y <= vtop.y:
            # We're in the top part of triangle
            t = (y - vtop.y) / (vbot.y - vtop.y) if vbot.y != vtop.y else 0
            x_right = int(vtop.x + (vbot.x - vtop.x) * t)
        else:
            # We're in the bottom part of triangle
            t = (y - vmid.y) / (vbot.y - vmid.y) if vbot.y != vmid.y else 0
            x_right = int(vmid.x + (vbot.x - vmid.x) * t)

        for x in range(x_left, x_right + 1):
            p = vec2(x, y)
            if point_in_triangle(v0, v1, v2, p):
                w.setPixel(x, y, *color, 255)


@contextmanager
def BeginDrawing():
    w.startDraw()
    yield
    w.blit()


def game_loop(w):
    start_time = time.time()
    delta = 1.0
    counter = 0

    while w.running():
        with BeginDrawing():
            # Clear screen
            # for x in range(width):
            #     for y in range(height):
            #         w.setPixel(x, y, 127, 127, 127, 255)

            # Draw triangles
            rasterize_triangle(
                vertices[0], vertices[1], vertices[2], [255, 255, 255])
            rasterize_triangle(
                vertices[3], vertices[2], vertices[1], [255, 0, 255])
            rasterize_triangle(
                vertices[4], vertices[1], vertices[0], [0, 0, 255])

            counter += 1
            if (now := time.time()) - start_time > delta:
                print("FPS: ", counter / (now - start_time))
                counter = 0
                start_time = now


if __name__ == "__main__":
    w = Window(width, height, "Triangle Rasterizer")
    game_loop(w)
