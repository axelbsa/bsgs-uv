import moderngl
import numpy as np
import glfw

from vmath import vec2

# Configuration
WIDTH = 800
HEIGHT = 600


class ModernGLRenderer:
    def __init__(self, width, height):
        self.width = width
        self.height = height

        # Initialize GLFW
        if not glfw.init():
            raise Exception("GLFW initialization failed")

        # Create window
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, True)

        self.window = glfw.create_window(
            width, height, "ModernGL PBO Test", None, None)
        if not self.window:
            glfw.terminate()
            raise Exception("GLFW window creation failed")

        glfw.make_context_current(self.window)

        # Create ModernGL context
        self.ctx = moderngl.create_context()
        glfw.swap_interval(0)

        # Create vertex buffer for fullscreen quad
        # Two triangles forming a quad covering the screen (-1 to 1 in NDC)
        vertices = np.array([
            -1.0, -1.0,  # Bottom-left
            1.0, -1.0,  # Bottom-right
            -1.0, 1.0,  # Top-left
            1.0, 1.0,  # Top-right
        ], dtype='f4')

        self.vbo = self.ctx.buffer(vertices.tobytes())

        # Shader program
        vertex_shader = '''
        #version 330
        in vec2 in_vert;
        out vec2 v_texcoord;

        void main() {
            gl_Position = vec4(in_vert, 0.0, 1.0);
            v_texcoord = (in_vert + 1.0) / 2.0;
        }
        '''

        fragment_shader = '''
        #version 330
        uniform sampler2D texture0;
        in vec2 v_texcoord;
        out vec4 fragColor;

        void main() {
            fragColor = texture(texture0, v_texcoord);
        }
        '''

        self.program = self.ctx.program(
            vertex_shader=vertex_shader,
            fragment_shader=fragment_shader
        )

        # Create texture (this will be our render target)
        self.texture = self.ctx.texture((width, height), 4)  # RGBA
        self.texture.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.program['texture0'] = 0

        # Create PBO (Pixel Buffer Object)
        # This allows asynchronous pixel transfers
        self.pbo = self.ctx.buffer(reserve=width * height * 4)

        # Create pixel data buffer in CPU memory
        self.pixel_data = np.zeros((height, width, 4), dtype=np.uint8)
        self.pixel_data[:, :, 3] = 255  # Set alpha to 255

        # Create VAO (Vertex Array Object)
        self.vao = self.ctx.simple_vertex_array(
            self.program,
            self.vbo,
            'in_vert'
        )

        self.dirty = True  # Flag to track if texture needs update

    def set_pixel(self, x, y, r=255, g=255, b=255):
        """Set a single pixel at (x, y) with RGB color (0-255)"""
        if 0 <= x < self.width and 0 <= y < self.height:
            # Note: In pixel data, y=0 is at the top
            # But in OpenGL texture, y=0 is at the bottom
            # So we flip y coordinate
            flipped_y = self.height - 1 - y
            self.pixel_data[flipped_y, x] = [r, g, b, 255]
            self.dirty = True

    def update_texture(self):
        """Update the texture from pixel data via PBO"""
        if self.dirty:
            # Write pixel data to PBO
            self.pbo.write(self.pixel_data.tobytes())

            # Copy from PBO to texture (asynchronous on GPU)
            self.texture.write(self.pbo)

            self.dirty = False

    def render(self):
        """Render the fullscreen quad with the texture"""
        self.update_texture()

        self.ctx.clear(0.0, 0.0, 0.0)
        self.texture.use(0)
        self.vao.render(moderngl.TRIANGLE_STRIP)

        glfw.swap_buffers(self.window)

    def cleanup(self):
        """Release resources"""
        self.vao.release()
        self.vbo.release()
        self.texture.release()
        self.pbo.release()
        self.program.release()
        self.ctx.release()
        glfw.terminate()


def main():
    renderer = ModernGLRenderer(WIDTH, HEIGHT)

    # Test: Draw some pixels
    # Draw a diagonal line
    for i in range(min(WIDTH, HEIGHT)):
        renderer.set_pixel(i, i, 255, 0, 0)  # Red diagonal

    # Draw a cross pattern
    center_x, center_y = WIDTH // 2, HEIGHT // 2
    for i in range(-50, 51):
        renderer.set_pixel(center_x + i, center_y, 0,
                           255, 0)  # Green horizontal
        renderer.set_pixel(center_x, center_y + i, 0, 0, 255)  # Blue vertical

    frame_count = 0
    last_time = glfw.get_time()

    while not glfw.window_should_close(renderer.window):
        glfw.poll_events()

        # Performance test: set a random pixel each frame
        x = np.random.randint(0, WIDTH)
        y = np.random.randint(0, HEIGHT)
        r = np.random.randint(0, 256)
        g = np.random.randint(0, 256)
        b = np.random.randint(0, 256)
        renderer.set_pixel(x, y, r, g, b)

        renderer.render()

        frame_count += 1
        current_time = glfw.get_time()
        if current_time - last_time >= 1.0:
            print(f"FPS: {frame_count / (current_time - last_time):.2f}")
            frame_count = 0
            last_time = current_time

    renderer.cleanup()


vertices = [
    vec2(40, 40),
    vec2(80, 40),
    vec2(40, 80),
    vec2(90, 90),
    vec2(75, 20),
]


def edge_cross(a, b, p):
    ab = vec2(b.x - a.x, b.y - a.y)
    ap = vec2(p.x - a.x, p.y - a.y)
    return ab.x * ap.y - ab.y * ap.x


def triangle_fill(r, v0, v1, v2, color):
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
                r.set_pixel(x, y, *color)
                # w.setPixel(x, y, *color, 255)


def main2():
    renderer = ModernGLRenderer(WIDTH, HEIGHT)

    frame_count = 0
    last_time = glfw.get_time()

    while not glfw.window_should_close(renderer.window):
        glfw.poll_events()
        renderer.render()

        for i in range(4):
            triangle_fill(renderer, vertices[0], vertices[1],
                          vertices[2], [255, 255, 255])
            triangle_fill(renderer, vertices[3],
                          vertices[2], vertices[1], [255, 0, 255])
            triangle_fill(renderer, vertices[4],
                          vertices[1], vertices[0], [0, 0, 255])

        frame_count += 1
        current_time = glfw.get_time()
        if current_time - last_time >= 1.0:
            print(f"FPS: {frame_count / (current_time - last_time):.2f}")
            frame_count = 0
            last_time = current_time

    renderer.cleanup()


if __name__ == '__main__':
    main2()
