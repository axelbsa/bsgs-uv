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

# Fast and correct scanline triangle rasterizer


def rasterize_triangle(v0, v1, v2, color, window):
    # Sort vertices by y-coordinate (top to bottom)
    points = [v0, v1, v2]
    points.sort(key=lambda p: p.y)
    vtop, vmid, vbot = points[0], points[1], points[2]

    # Bounding box
    ymin = max(0, int(vtop.y))
    ymax = min(height - 1, int(vbot.y))

    if ymin >= height or ymax < 0:
        return

    # Process each scanline
    for y in range(ymin, ymax + 1):
        # Find left and right edges of triangle at this y coordinate
        if y <= vmid.y:
            # Upper part: from top to middle
            if vmid.y != vtop.y:
                t = (y - vtop.y) / (vmid.y - vtop.y)
                x_left = vtop.x + (vmid.x - vtop.x) * t
            else:
                x_left = vtop.x
        else:
            # Lower part: from middle to bottom
            if vbot.y != vmid.y:
                t = (y - vmid.y) / (vbot.y - vmid.y)
                x_left = vmid.x + (vbot.x - vmid.x) * t
            else:
                x_left = vmid.x

        # For right edge, we need to handle both parts of the triangle
        if y <= vtop.y:
            x_right = vtop.x
        elif y <= vbot.y:
            if vbot.y != vtop.y:
                t = (y - vtop.y) / (vbot.y - vtop.y)
                x_right = vtop.x + (vbot.x - vtop.x) * t
            else:
                x_right = vtop.x
        else:
            x_right = vbot.x

        # Draw horizontal line from left to right
        x_start = int(x_left)
        x_end = int(x_right)

        for x in range(x_start, x_end + 1):
            if 0 <= x < width and 0 <= y < height:
                window.setPixel(x, y, *color, 255)


@contextmanager
def BeginDrawing(window):
    window.startDraw()
    yield
    window.blit()


def game_loop(w):
    start_time = time.time()
    delta = 1.0
    counter = 0
    while w.running():
        with BeginDrawing(w):
            # Clear screen to black
            # for x in range(width):
            #     for y in range(height):
            #         w.setPixel(x, y, 0, 0, 0, 255)

            rasterize_triangle(vertices[1], vertices[2], vertices[0], [
                               255, 255, 255], w)  # White
            rasterize_triangle(vertices[3], vertices[2], vertices[1], [
                               255, 0, 255], w)  # Magenta
            rasterize_triangle(vertices[4], vertices[0], vertices[1], [
                               0, 0, 255], w)    # Blue

            # Draw triangles - make sure we're using the right vertex order
            # rasterize_triangle(vertices[0], vertices[1], vertices[2], [
            #                    255, 255, 255], w)  # White triangle
            # rasterize_triangle(vertices[3], vertices[2], vertices[1], [
            #                    255, 0, 255], w)  # Magenta triangle
            # rasterize_triangle(vertices[4], vertices[1], vertices[0], [
            #                    0, 0, 255], w)    # Blue triangle

            counter += 1
            if (now := time.time()) - start_time > delta:
                print("FPS: ", counter / (now - start_time))
                counter = 0
                start_time = now


if __name__ == "__main__":
    w = Window(width, height, "Triangle Rasterizer")
    game_loop(w)
