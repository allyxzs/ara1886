#!/usr/bin/env python3
"""Generate assets/print.png and assets/demo.gif (PIL, offline, deterministic)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ACCENT = "#a3e635"
TITLE = "Offline Travel Kit Builder"
SUB = "Fill every backpack pocket before you lose signal: maps, phrases, documents, money, health, power."
LAYOUT = "backpack"
BARS = [('Maps', 100), ('Documents', 75), ('Health', 50), ('Power', 100)]

def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def font(size, bold=False):
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        for n in names:
            p = base + n
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def frame(step=1.0):
    W, H = 1200, 720
    img = Image.new("RGB", (W, H), (10, 14, 23))
    d = ImageDraw.Draw(img, "RGBA")
    acc = hexrgb(ACCENT)
    d.rounded_rectangle([36, 30, W-36, H-30], 28, fill=(17, 24, 40), outline=(38, 50, 77), width=2)
    d.rounded_rectangle([64, 58, 64+len(TITLE)*9+150, 92], 17, outline=acc, width=2)
    d.text((84, 66), "ARA 1886 · 127.0.0.1:18860", font=font(17, True), fill=acc)
    d.text((64, 112), TITLE, font=font(46, True), fill=(240, 244, 255))
    d.text((64, 172), SUB[:88], font=font(20), fill=(159, 176, 204))
    # hero motif per layout
    if LAYOUT == "filmstrip":
        d.rectangle([64, 226, W-64, 392], fill=(5, 7, 13))
        for x in range(84, W-84, 34):
            d.ellipse([x, 238, x+12, 250], fill=(60, 72, 100))
            d.ellipse([x, 368, x+12, 380], fill=(60, 72, 100))
        for i in range(5):
            x = 84 + i*208
            d.rounded_rectangle([x, 262, x+188, 356], 10, fill=(26, 36, 56), outline=acc, width=2)
            d.ellipse([x+66, 282, x+122, 338], fill=acc + (int(90+120*step),))
    elif LAYOUT == "backpack":
        for i in range(4):
            x = 64 + i*272
            d.rounded_rectangle([x, 232, x+248, 392], 22, fill=(24, 34, 54), outline=(44, 58, 88), width=2)
            d.rounded_rectangle([x+56, 232, x+192, 258], 10, fill=acc)
            d.rounded_rectangle([x+24, 340, x+224, 356], 8, fill=(38, 50, 77))
            d.rounded_rectangle([x+24, 340, x+24+int(200*step*(0.5+0.12*i)), 356], 8, fill=acc)
    elif LAYOUT == "deck":
        for i in range(4):
            x = 84 + i*268
            d.rounded_rectangle([x, 238+(i%2)*16, x+240, 396+(i%2)*16], 18, fill=(22, 34, 58), outline=acc, width=2)
            d.text((x+22, 268+(i%2)*16), "EN · PT · ES", font=font(22, True), fill=acc)
            for j in range(3):
                d.rounded_rectangle([x+22, 312+j*24+(i%2)*16, x+200-j*34, 324+j*24+(i%2)*16], 6, fill=(120, 140, 175, 170))
    elif LAYOUT == "cafe":
        cx, cy, r = W//2, 318, 104
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(36, 26, 42), outline=acc, width=4)
        d.ellipse([cx-42, cy-58, cx+42, cy+26], outline=acc, width=3)
        d.text((cx-30, cy+34), "15%", font=font(38, True), fill=acc)
    else:  # sky
        for i in range(6):
            x = 64 + i*180
            d.rounded_rectangle([x, 226, x+160, 396], 16, fill=(24, 48, 92), outline=(44, 68, 112), width=2)
            sr = int(20 + 14*step)
            d.ellipse([x+80-sr, 258-sr, x+80+sr, 258+sr], fill=(253, 230, 138))
            d.rounded_rectangle([x+24, 340, x+136, 356], 8, fill=acc)
    # metric bars
    y = 448
    for label, val in BARS:
        d.text((64, y), label, font=font(19), fill=(199, 211, 234))
        d.rounded_rectangle([360, y+2, W-140, y+20], 9, fill=(38, 50, 77))
        d.rounded_rectangle([360, y+2, 360+int((W-500)*val/100*step), y+20], 9, fill=acc)
        d.text((W-120, y), str(val), font=font(19, True), fill=(240, 244, 255))
        y += 46
    d.text((64, H-78), "EN · PT · ES — local only, zero dependencies", font=font(18), fill=(126, 143, 176))
    return img

def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    frame(1.0).save(os.path.join(ROOT, "assets", "print.png"))
    frames = [frame(0.15 + 0.85*i/11) for i in range(12)]
    frames[0].save(os.path.join(ROOT, "assets", "demo.gif"), save_all=True,
                   append_images=frames[1:], duration=140, loop=0)
    print("assets written")

if __name__ == "__main__":
    main()
