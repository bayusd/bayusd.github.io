#!/usr/bin/env python3
"""Generate og.png (1200x630) matching bayusd.github.io branding."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

W, H = 1200, 630
BG = (11, 18, 32)
TEXT = (232, 238, 252)
MUTED = (157, 176, 212)
ACCENT = (14, 165, 233)
ACCENT2 = (34, 211, 238)
OK = (52, 211, 153)

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/liberation"]
def font(name, size):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

bold = lambda s: font("DejaVuSans-Bold.ttf", s)
reg = lambda s: font("DejaVuSans.ttf", s)

img = Image.new("RGB", (W, H), BG)

# soft radial glows
glow = Image.new("RGB", (W, H), (0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([-260, -300, 560, 320], fill=(10, 70, 110))
gd.ellipse([760, -240, 1400, 260], fill=(8, 60, 80))
glow = glow.filter(ImageFilter.GaussianBlur(90))
img = Image.blend(img, Image.new("RGB", (W, H), BG), 0.0)
from PIL import ImageChops
img = ImageChops.screen(img, glow)

d = ImageDraw.Draw(img)

# badge pill
badge = "●  Siap menerima proyek"
bf = bold(24)
tw = d.textlength(badge, font=bf)
x0, y0 = 72, 64
d.rounded_rectangle([x0, y0, x0 + tw + 36, y0 + 46], radius=23, fill=(14, 40, 34), outline=(30, 110, 84), width=2)
d.text((x0 + 18, y0 + 9), badge, font=bf, fill=OK)

# title with gradient on last line
title_lines = [("Website cepat, rapi,", TEXT), ("dan siap menghasilkan.", None)]
tf = bold(74)
y = 150
for line, color in title_lines:
    if color:
        d.text((72, y), line, font=tf, fill=color)
    else:
        # gradient text via mask
        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)
        md.text((72, y), line, font=tf, fill=255)
        grad = Image.new("RGB", (W, H))
        gp = grad.load()
        for gx in range(W):
            t = gx / W
            c = tuple(int(ACCENT[i] + (ACCENT2[i] - ACCENT[i]) * t) for i in range(3))
            for gy in range(y, y + 100):
                if 0 <= gy < H:
                    gp[gx, gy] = c
        img.paste(grad, (0, 0), mask)
        d = ImageDraw.Draw(img)
    y += 92

# subtitle
sub = "Website, landing page & aplikasi Web3 — ringan dibuka,\nenak dilihat di HP, dan siap online."
d.multiline_text((72, y + 14), sub, font=reg(30), fill=MUTED, spacing=10)

# chips
chips = ["WEBSITE", "WEB3", "OTOMASI"]
cf = bold(20)
cx = 72
cy = H - 150
for ch in chips:
    w = d.textlength(ch, font=cf)
    d.rounded_rectangle([cx, cy, cx + w + 30, cy + 40], radius=20, fill=(16, 36, 58), outline=(35, 80, 115), width=2)
    d.text((cx + 15, cy + 8), ch, font=cf, fill=ACCENT2)
    cx += w + 48

# footer brand + url
d.text((72, H - 78), "Bayu", font=bold(34), fill=TEXT)
bw = d.textlength("Bayu", font=bold(34))
d.text((72 + bw, H - 78), ".dev", font=bold(34), fill=ACCENT2)
url = "bayusd.github.io"
uw = d.textlength(url, font=bold(30))
d.text((W - 72 - uw, H - 74), url, font=bold(30), fill=MUTED)

# accent bar bottom
for gx in range(W):
    t = gx / W
    c = tuple(int(ACCENT[i] + (ACCENT2[i] - ACCENT[i]) * t) for i in range(3))
    d.line([(gx, H - 8), (gx, H)], fill=c)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "og.png")
img.save(out, optimize=True)
print("saved", out, os.path.getsize(out), "bytes")
