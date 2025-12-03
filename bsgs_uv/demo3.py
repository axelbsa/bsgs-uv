import time

from math import fmod
from contextlib import contextmanager
from math import sin, cos

from bsgs import Window  # , vec2
from models import Mesh
from vmath import vec2

width = 400
height = 300

################
# R E L E A S E
################


class Mat3x3:
    def __init__(self, m00, m01, m02, m10, m11, m12, m20, m21, m22):
        self.m00, self.m01, self.m02 = m00, m01, m02
        self.m10, self.m11, self.m12 = m10, m11, m12
        self.m20, self.m21, self.m22 = m20, m21, m22


def mat_mul(A, B):
    return Mat3x3(
        A.m00*B.m00 + A.m01*B.m10 + A.m02*B.m20, A.m00*B.m01 + A.m01 *
        B.m11 + A.m02*B.m21, A.m00*B.m02 + A.m01*B.m12 + A.m02*B.m22,
        A.m10*B.m00 + A.m11*B.m10 + A.m12*B.m20, A.m10*B.m01 + A.m11 *
        B.m11 + A.m12*B.m21, A.m10*B.m02 + A.m11*B.m12 + A.m12*B.m22,
        A.m20*B.m00 + A.m21*B.m10 + A.m22*B.m20, A.m20*B.m01 + A.m21 *
        B.m11 + A.m22*B.m21, A.m20*B.m02 + A.m21*B.m12 + A.m22*B.m22
    )


def mat_vec_mul(A, v):
    return Vec3(
        A.m00*v.x + A.m01*v.y + A.m02*v.z,
        A.m10*v.x + A.m11*v.y + A.m12*v.z,
        A.m20*v.x + A.m21*v.y + A.m22*v.z
    )


class Vec3:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z

    def __repr__(self):
        return f"{self.x}, {self.y}"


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


s_fac = 100
scale_mat = Mat3x3(
    s_fac, 0, 0,
    0, s_fac, 0,
    0, 0, s_fac
)


def plotLine(a, b):
    x0 = int(a.x)
    y0 = int(a.y)
    x1 = int(b.x)
    y1 = int(b.y)

    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    error = dx + dy

    while True:
        w.setPixel(x0, y0, 255, 255, 255, 40)

        if x0 == x1 and y0 == y1:  # Reached endpoint
            break

        e2 = 2 * error
        if e2 >= dy:
            error = error + dy
            x0 = x0 + sx
        if e2 <= dx:
            error = error + dx
            y0 = y0 + sy


def connect(i, j, points):
    a = points[i]
    b = points[j]
    # print(f"Point A:{a} - B:{b}")
    plotLine(a, b)


def rotation_y(angle):
    c = cos(angle)
    s = sin(angle)
    return Mat3x3(
        c,  0, s,
        0,  1, 0,
        -s, 0, c
    )


def rotation_x(angle):
    c = cos(angle)
    s = sin(angle)
    return Mat3x3(
        1, 0,  0,
        0, c, -s,
        0, s,  c
    )


@contextmanager
def BeginDrawing():
    w.startDraw()
    yield
    w.blit()


def game_loop(w):
    start_time = time.time()
    delta = 1.0  # displays the frame rate every 1 second
    counter = 0
    rotation_angle = 0.0
    original_points = [
        Vec3(-0.5, -0.5, -0.5),
        Vec3(0.5, -0.5, -0.5),
        Vec3(0.5,  0.5, -0.5),
        Vec3(-0.5,  0.5, -0.5),
        Vec3(-0.5, -0.5, 0.5),
        Vec3(0.5, -0.5, 0.5),
        Vec3(0.5,  0.5, 0.5),
        Vec3(-0.5,  0.5, 0.5)
    ]

    while w.running():
        with BeginDrawing():
            for y in range(height * 2):
                for x in range(width * 2):
                    w.setPixel(x, y, 0, 0, 0, 255)

            rotation_angle += 0.02  # Adjust speed here

            rot_y = rotation_y(rotation_angle)
            rot_x = rotation_x(rotation_angle * 0.7)
            rot_combined = mat_mul(rot_y, rot_x)

            # Apply rotation and scale to points
            for i, point in enumerate(original_points):
                rotated = mat_vec_mul(rot_combined, point)
                points[i].x = ((rotated.x + 1.0) / 2) * width
                points[i].y = ((rotated.y + 1.0) / 2) * height
                print(points[i])

            for i in range(4):
                connect(i + 0, int(fmod((i+1), 4)) + 0, points)
                connect(i + 4, int(fmod((i+1), 4)) + 4, points)
                connect(i + 0, i + 4,              points)

            counter += 1
            if ((now := time.time()) - start_time) > delta:
                print("FPS: ", counter / (time.time() - start_time))
                counter = 0
                start_time = now


if __name__ == "__main__":
    w = Window(width * 2, height * 2, "Hmmm title?")
    game_loop(w)
