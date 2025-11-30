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

# Simple triangle rasterizer - Even better approach


def rasterize_triangle(v0, v1, v2, color, window):
    # Sort vertices by y-coordinate (top to bottom)
    sorted_verts = sorted([v0, v1, v2], key=lambda v: v.y)
    vtop, vmid, vbot = sorted_verts[0], sorted_verts[1], sorted_verts[2]

    # Compute bounding box
    ymin = max(0, int(vtop.y))
    ymax = min(height - 1, int(vbot.y))

    if ymin >= height or ymax < 0:
        return

    for y in range(ymin, ymax + 1):
        # Determine left and right edges of the scanline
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

        # For the right edge, we need to determine which side of triangle we're on
        if y <= vtop.y:
            # This shouldn't happen since we already checked ymin
            x_right = vtop.x
        elif y <= vbot.y:
            if vbot.y != vtop.y:
                t = (y - vtop.y) / (vbot.y - vtop.y)
                x_right = vtop.x + (vbot.x - vtop.x) * t
            else:
                x_right = vtop.x
        else:
            x_right = vbot.x

        # Draw the scanline
        x_left_int = int(x_left)
        x_right_int = int(x_right)

        for x in range(x_left_int, x_right_int + 1):
            if 0 <= x < width and 0 <= y < height:
                window.setPixel(x, y, *color, 255)

# Simplified version - even easier to understand


def simple_triangle_rasterize(v0, v1, v2, color, window):
    # Simple scanline rasterization
    # Sort by y coordinate
    points = [v0, v1, v2]
    points.sort(key=lambda p: p.y)

    v1, v2, v3 = points

    # Draw filled triangle
    for y in range(int(v1.y), int(v3.y) + 1):
        # Determine left and right edges at this y coordinate
        if y <= v2.y:
            # Top part of triangle
            if v2.y != v1.y:
                t = (y - v1.y) / (v2.y - v1.y)
                x_left = v1.x + (v2.x - v1.x) * t
            else:
                x_left = v1.x
        else:
            # Bottom part of triangle
            if v3.y != v2.y:
                t = (y - v2.y) / (v3.y - v2.y)
                x_left = v2.x + (v3.x - v2.x) * t
            else:
                x_left = v2.x

        # For right edge, use the full triangle edge
        if y <= v1.y:
            x_right = v1.x
        elif y <= v3.y:
            if v3.y != v1.y:
                t = (y - v1.y) / (v3.y - v1.y)
                x_right = v1.x + (v3.x - v1.x) * t
            else:
                x_right = v1.x
        else:
            x_right = v3.x

        # Draw horizontal line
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
            # Clear screen - Changed to black for better visibility
            # for x in range(width):
            #     for y in range(height):
            #         w.setPixel(x, y, 0, 0, 0, 255)

            # Draw triangles (fixed order of vertices)
            rasterize_triangle(vertices[0], vertices[1], vertices[2], [
                               255, 255, 255], w)  # White triangle
            rasterize_triangle(vertices[3], vertices[2], vertices[1], [
                               255, 0, 255], w)  # Magenta triangle
            rasterize_triangle(vertices[4], vertices[1], vertices[0], [
                               0, 0, 255], w)    # Blue triangle

            counter += 1
            if (now := time.time()) - start_time > delta:
                print("FPS: ", counter / (now - start_time))
                counter = 0
                start_time = now


if __name__ == "__main__":
    w = Window(width, height, "Triangle Rasterizer")
    game_loop(w)
