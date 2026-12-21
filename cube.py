#!/usr/bin/env python3
"""Hamza Javed Gujjar's rotating cube. Run with Python 3, press Ctrl+C to exit."""

import argparse
import os
import shutil
import signal
import sys
import time
from math import sin, cos


def turn(x, z, a):
    c, s = cos(a), sin(a)
    return x*c-z*s, x*s+z*c


def rotate(point, yaw, pitch):
    x, y, z = point
    x, z = turn(x, z, yaw)
    y, z = turn(y, z, pitch)
    return x, y, z


# Each pair is a face normal and its local horizontal axis.
FACES = (
    ((0, 0, 1), (1, 0, 0)),
    ((1, 0, 0), (0, 0, -1)),
    ((0, 0, -1), (-1, 0, 0)),
    ((-1, 0, 0), (0, 0, 1)),
    ((0, 1, 0), (1, 0, 0)),
)

COLORS = ('', '22', '35', '48', '87', '121', '195')
RESET = '\033[0m'


def glyph(side, u, v, cell, tick):
    """Sample the grid and the >_ or </> stencil in face coordinates."""
    edge = min(abs(k - round(k)) for k in (1.5*(1 + u), 1.5*(1 + v)))
    if edge < cell * 0.8:
        return (6 if side == 4 else 3), '#'
    if side == 4:
        return (5, '+') if edge > 0.32 else (2, '.')
    if side % 2 == 0:
        icon = (abs(v) < 0.52 and abs(u + abs(v) + 0.07) < 0.14
                or 0.02 < u < 0.67 and 0.25 < v < 0.49)
    else:
        icon = (abs(v) < 0.37 and abs(abs(u) + abs(v) - 0.7) < 0.11
                or abs(u + 0.34*v) < 0.1 and abs(v) < 0.53)
    if icon:
        return 6, '@'
    bit = (int(u*23) + int(v*15) + tick//4) % 2
    return (2 if side % 2 else 1), str(bit)


def render(width, height, seconds, color):
    """Project the visible faces, then fill the background with falling digits."""
    yaw = 0.61 - seconds * 0.393
    pitch = 0.42 + 0.1*sin(seconds*1.57)
    scale = min(width/3.65, height/1.9)
    rx = [(i - (width-1)/2) / scale for i in range(width)]
    ry = [2*(i - (height-1)/2) / scale for i in range(height)]
    tick = int(seconds * 12)
    grid = [[None]*width for _ in range(height)]
    for side, (normal, horizontal) in enumerate(FACES):
        nx, ny, nz = rotate(normal, yaw, pitch)
        if nz < 0.02:
            continue
        ux, uy, _ = rotate(horizontal, yaw, pitch)
        vx, vy, _ = rotate((0, 0, -1) if side == 4 else (0, 1, 0), yaw, pitch)
        # Invert the two projected axes to find each character's local coordinates.
        for j, y in enumerate(ry):
            dy = -y-ny
            if abs(dy) > abs(uy) + abs(vy):
                continue
            for i, x in enumerate(rx):
                dx = x-nx
                u = (dx*vy - dy*vx) / nz
                v = (dx*uy - dy*ux) / nz
                if abs(u) <= 1 and abs(v) <= 1:
                    grid[j][i] = glyph(side, u, v, 1/scale, tick)
    rows = []
    for j, row in enumerate(grid):
        line, last = [], -1
        for i, pixel in enumerate(row):
            if pixel is None:
                age = (i*i*7 + 17*i + tick*(i%2 + 1) - j) % (height + 14)
                if i % 3 == 0 and age < 8:
                    pixel = (3 if age == 0 else 1, str((i+j*7+tick//3) % 2))
                else:
                    pixel = (0, ' ')
            shade, char = pixel
            if color and shade and shade != last:
                line.append('\033[38;5;' + COLORS[shade] + 'm')
                last = shade
            line.append(char)
        rows.append(''.join(line) + (RESET if color else ''))
    return '\n'.join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--still', action='store_true', help='print one frame and exit')
    parser.add_argument('--no-color', action='store_true', help='use plain ASCII')
    options = parser.parse_args()
    tty = sys.stdout.isatty() and os.getenv('TERM') != 'dumb'
    moving = tty and not options.still
    color = tty and not options.no_color and 'NO_COLOR' not in os.environ
    start = time.monotonic()
    try:
        if moving:
            signal.signal(signal.SIGTERM, signal.default_int_handler)
            print('\033[?1049h\033[?25l', end='')
        last_size = None
        while True:
            now = time.monotonic()
            cols, lines = shutil.get_terminal_size((80, 24))
            w, h = max(1, min(130, cols-1)), max(1, min(42, lines-1))
            if moving and last_size != (w, h):
                print('\033[2J', end='')
                last_size = (w, h)
            scene = render(w, h, now-start if moving else 0.0, color)
            print(('\033[H' if moving else '') + scene, end='' if moving else '\n', flush=True)
            if not moving:
                break
            time.sleep(max(0.0, 1/15 - (time.monotonic()-now)))
    except KeyboardInterrupt:
        pass
    finally:
        if moving:
            print(RESET + '\033[?25h\033[?1049l', end='', flush=True)


if __name__ == '__main__':
    main()
