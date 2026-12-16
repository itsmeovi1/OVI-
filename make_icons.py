#!/usr/bin/env python3
"""Generate OVI app icons. Usage: pip install pillow && python make_icons.py
Writes into ./icons/:  icon-192.png, icon-512.png (purpose "any"),
icon-maskable-192.png, icon-maskable-512.png (purpose "maskable"), apple-touch-icon.png (180)."""
import os
from PIL import Image, ImageDraw, ImageFilter

BG, VIOLET, MAGENTA, GLOW = (7, 3, 15), (124, 58, 237), (232, 121, 249), (168, 85, 247)
S = 1024  # supersampled canvas

def background(rounded):
    img = Image.new("RGBA", (S, S), BG + (255,))
    halo = Image.radial_gradient("L").resize((S, S)).point(lambda v: max(0, 255 - v) * 1)
    purple = Image.new("RGBA", (S, S), (70, 20, 140, 255))
    img = Image.composite(purple, img, halo.point(lambda v: int(v * .55)))
    if rounded:  # "any" icons get rounded corners; maskable/apple stay full-bleed
        m = Image.new("L", (S, S), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, S - 1, S - 1), radius=int(S * .22), fill=255)
        img.putalpha(m)
    return img

def mark(scale):
    """Neon ring (the O) with a V chevron inside it, scaled around the canvas center."""
    cx = cy = S // 2
    r = int(S * .5 * scale)
    w = int(r * .22)
    shape = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(shape)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    d.ellipse((cx - r + w, cy - r + w, cx + r - w, cy + r - w), fill=0)
    a, top, bot, lw = int(r * .42), cy - int(r * .30), cy + int(r * .36), int(w * .95)
    pts = [(cx - a, top), (cx, bot), (cx + a, top)]
    d.line(pts, fill=255, width=lw, joint="curve")
    for p in pts:  # round caps
        d.ellipse((p[0] - lw // 2, p[1] - lw // 2, p[0] + lw // 2, p[1] + lw // 2), fill=255)
    grad = Image.composite(Image.new("RGB", (S, S), MAGENTA), Image.new("RGB", (S, S), VIOLET),
                           Image.linear_gradient("L").resize((S, S)))
    glow = shape.filter(ImageFilter.GaussianBlur(S * .035)).point(lambda v: min(255, int(v * 1.6)))
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    layer.paste(Image.new("RGBA", (S, S), GLOW + (255,)), mask=glow)
    layer.paste(grad.convert("RGBA"), mask=shape)
    return layer

def build(size, scale, rounded):
    img = Image.alpha_composite(background(rounded), mark(scale))
    return img.resize((size, size), Image.LANCZOS)

if __name__ == "__main__":
    os.makedirs("icons", exist_ok=True)
    for n in (192, 512):
        build(n, .70, True).save(f"icons/icon-{n}.png")           # any: mark fills ~70%
        build(n, .56, False).save(f"icons/icon-maskable-{n}.png")  # maskable: mark inside the 80% safe zone
    build(180, .64, False).convert("RGB").save("icons/apple-touch-icon.png")
    print("Icons written to ./icons/")
