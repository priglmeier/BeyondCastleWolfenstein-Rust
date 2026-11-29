#!/usr/bin/env python3
"""Convert a PNG to QOI (https://qoiformat.org), RGB, for the port's built-in pictures.
Usage: png_to_qoi.py in.png out.qoi"""
import sys, struct
from PIL import Image

def encode(im):
    im = im.convert("RGB")
    w, h = im.size
    px = im.tobytes()
    out = bytearray(b"qoif" + struct.pack(">II", w, h) + bytes([3, 0]))
    index = [(0, 0, 0, 0)] * 64
    pr, pg, pb, pa = 0, 0, 0, 255
    run = 0
    n = w * h
    for i in range(n):
        r, g, b = px[3*i], px[3*i+1], px[3*i+2]
        if (r, g, b) == (pr, pg, pb):
            run += 1
            if run == 62 or i == n - 1:
                out.append(0xC0 | (run - 1)); run = 0
            continue
        if run:
            out.append(0xC0 | (run - 1)); run = 0
        h_ = (r * 3 + g * 5 + b * 7 + 255 * 11) % 64
        if index[h_] == (r, g, b, 255):
            out.append(h_)
        else:
            index[h_] = (r, g, b, 255)
            dr = ((r - pr + 128) & 255) - 128
            dg = ((g - pg + 128) & 255) - 128
            db = ((b - pb + 128) & 255) - 128
            drg, dbg = dr - dg, db - dg
            if -2 <= dr <= 1 and -2 <= dg <= 1 and -2 <= db <= 1:
                out.append(0x40 | (dr + 2) << 4 | (dg + 2) << 2 | (db + 2))
            elif -32 <= dg <= 31 and -8 <= drg <= 7 and -8 <= dbg <= 7:
                out += bytes([0x80 | (dg + 32), (drg + 8) << 4 | (dbg + 8)])
            else:
                out += bytes([0xFE, r, g, b])
        pr, pg, pb = r, g, b
    out += bytes(7) + b"\x01"
    return bytes(out)

if __name__ == "__main__":
    open(sys.argv[2], "wb").write(encode(Image.open(sys.argv[1])))
