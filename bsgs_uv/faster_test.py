import time

import ctypes
import bsgs  # Changed from opengl_shared to match your module name

from random import random
from vmath import vec2


######################

vertices = [
    vec2(40, 40),
    vec2(80, 40),
    vec2(40, 80),
    vec2(90, 90),
    vec2(75, 20),
]
# foo = Mesh(name="root")
# for vert in vertices:
# foo.add_vertex(vert)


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


def edge_cross(a, b, p):
    ab = vec2(b.x - a.x, b.y - a.y)
    ap = vec2(p.x - a.x, p.y - a.y)
    return ab.x * ap.y - ab.y * ap.x


def triangle_fill(w, v0, v1, v2, color):
    x_min = min(v0.x, v1.x, v2.x)
    y_min = min(v0.y, v1.y, v2.y)

    x_max = max(v0.x, v1.x, v2.x)
    y_max = max(v0.y, v1.y, v2.y)

    for y in range(int(y_min), int(y_max)):
        for x in range(int(x_min), int(x_max)):
            p = vec2(x, y)

            w0 = edge_cross(v1, v2, p)
            w1 = edge_cross(v2, v0, p)
            w2 = edge_cross(v0, v1, p)

            is_inside = w0 >= 0 and w1 >= 0 and w2 >= 0
            if is_inside:
                w.set_pixel_direct(x, y, *color, 255)


def game_loop(w):
    # plotLine(0, 0, width, height)
    start_time = time.time()
    delta = 1  # displays the frame rate every 1 second
    counter = 0
    while True:

        # w.draw_gradient_direct()
        # for y in range(w.height):
        #     for x in range(w.width):
        #         w.set_pixel_direct(x, y, 127, 127, 127, 255)

        # triangle_fill(w, vertices[0], vertices[1],
        #               vertices[2], [255, 255, 255])
        # triangle_fill(w, vertices[3], vertices[2], vertices[1], [255, 0, 255])
        # triangle_fill(w, vertices[4], vertices[1], vertices[0], [0, 0, 255])
        counter += 1
        if (time.time() - start_time) > delta:
            print("FPS: ", counter / (time.time() - start_time))
            counter = 0
            start_time = time.time()
        w.upload_to_gpu()
        w.bind_for_rendering()

###############


class FastPixelRenderer:
    def __init__(self, width, height):
        self.width = width
        self.height = height

        # Create shared buffer (RGBA format)
        self.shared_buffer = bsgs.create_shared_buffer(width, height, 4)

        # Option 1: Use C++ methods directly (fastest for individual operations)
        # No additional setup needed

        # Option 2: Get raw memory access for bulk operations
        buffer_info = self.shared_buffer.get_buffer_info()
        self.buffer_ptr = buffer_info['ptr']
        self.buffer_size = buffer_info['size']

        # Create ctypes array for direct memory access
        self.raw_buffer = (
            ctypes.c_uint8 * self.buffer_size).from_address(self.buffer_ptr)

        print(f"Created shared buffer: {width}x{height}x4")
        print(f"Buffer size: {self.buffer_size} bytes")

    def set_pixel_cpp(self, x, y, r, g, b, a=255):
        """Use C++ method - still much faster than original"""
        self.shared_buffer.set_pixel(x, y, r, g, b, a)

    def set_pixel_direct(self, x, y, r, g, b, a=255):
        """Direct memory access - fastest single pixel method"""
        if 0 <= x < self.width and 0 <= y < self.height:
            idx = (y * self.width + x) * 4
            self.raw_buffer[idx] = r
            self.raw_buffer[idx + 1] = g
            self.raw_buffer[idx + 2] = b
            self.raw_buffer[idx + 3] = a

    def set_pixel_batch_direct(self, coordinates, colors):
        """Batch pixel setting using direct memory access"""
        for (x, y), (r, g, b, a) in zip(coordinates, colors):
            if 0 <= x < self.width and 0 <= y < self.height:
                idx = (y * self.width + x) * 4
                self.raw_buffer[idx:idx+4] = [r, g, b, a]

    def fill_rect_cpp(self, x, y, w, h, r, g, b, a=255):
        """Use C++ rectangle filling"""
        self.shared_buffer.fill_rect(x, y, w, h, r, g, b, a)

    def fill_rect_direct(self, x, y, w, h, color):
        """Direct memory rectangle filling"""
        r, g, b, a = color
        x1, y1 = max(0, x), max(0, y)
        x2, y2 = min(self.width, x + w), min(self.height, y + h)

        for py in range(y1, y2):
            for px in range(x1, x2):
                idx = (py * self.width + px) * 4
                self.raw_buffer[idx:idx+4] = [r, g, b, a]

    def clear_cpp(self, r=0, g=0, b=0, a=0):
        """Clear using C++ method"""
        self.shared_buffer.fill(r, g, b, a)

    def clear_direct(self, color=(0, 0, 0, 0)):
        """Clear using direct memory access"""
        r, g, b, a = color
        pattern = [r, g, b, a]
        for i in range(0, self.buffer_size, 4):
            self.raw_buffer[i:i+4] = pattern

    def draw_gradient_direct(self):
        """Create a gradient using direct memory access"""
        for y in range(self.height):
            for x in range(self.width):
                idx = (y * self.width + x) * 4
                self.raw_buffer[idx] = int((x / self.width) * 255)      # Red
                self.raw_buffer[idx +
                                1] = int((y / self.height) * 255)  # Green
                self.raw_buffer[idx + 2] = 128                          # Blue
                self.raw_buffer[idx + 3] = 255                          # Alpha

    def upload_to_gpu(self):
        """Upload the pixel data to OpenGL texture"""
        self.shared_buffer.upload_to_texture()

    def bind_for_rendering(self):
        """Bind texture for OpenGL rendering"""
        self.shared_buffer.bind_texture()

    def get_texture_id(self):
        """Get OpenGL texture ID for external use"""
        return self.shared_buffer.get_texture_id()

# Usage example


def main():
    width = 800
    height = 600
    renderer = FastPixelRenderer(width, height)

    # game_loop(renderer)

    # Method 1: C++ methods (good balance of speed and simplicity)
    # renderer.set_pixel_cpp(100, 100, 255, 0, 0)  # Red pixel
    # renderer.fill_rect_cpp(50, 50, 100, 100, 255, 255, 0)  # Yellow square

    # Method 2: Direct memory access (fastest)
    renderer.set_pixel_direct(101, 100, 0, 255, 0)  # Green pixel

    start_time = time.time()
    delta = 1  # displays the frame rate every 1 second
    counter = 0
    # while True:
    # for x in range(width):
    # for y in range(height):
    # renderer.set_pixel_direct(x, y, 0, 255, 0)  # Green pixel
    # renderer.upload_to_gpu()
    # renderer.bind_for_rendering()

    # counter += 1
    # if (time.time() - start_time) > delta:
    # print("FPS: ", counter / (time.time() - start_time))
    # counter = 0
    # start_time = time.time()

    # Method 3: Batch operations
    coords = [(x, y) for x in range(200, 250) for y in range(200, 250)]
    print(coords)
    colors = [(0, 0, 255, 255)] * len(coords)  # Blue square
    print(colors)
    renderer.set_pixel_batch_direct(coords, colors)
    while True:
        renderer.upload_to_gpu()
        renderer.bind_for_rendering()

    # Method 4: Bulk operations
    renderer.draw_gradient_direct()

    # Upload to GPU when ready to render
    renderer.upload_to_gpu()

    # In your OpenGL render loop:
    renderer.bind_for_rendering()
    # ... render quad with texture ...

    while True:
        renderer.upload_to_gpu()
        renderer.bind_for_rendering()


if __name__ == "__main__":
    main()
