# -*- coding: utf-8 -*-
"""Prepare web-optimized assets for the VCC site from the club's own media."""
import os
from PIL import Image, ImageOps
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(os.path.dirname(HERE), "src")
OUT = os.path.join(os.path.dirname(HERE), "assets")
os.makedirs(OUT, exist_ok=True)

SRC = {
    "photo1": os.path.join(SRC_DIR, "社团活动照片.jpg"),
    "photo2": os.path.join(SRC_DIR, "社团活动照片2.jpg"),
    "qq":     os.path.join(SRC_DIR, "招新qq群.jpg"),
    "build1": os.path.join(SRC_DIR, "建筑作品-1.png"),
    "build2": os.path.join(SRC_DIR, "建筑作品-2.png"),
    "build3": os.path.join(SRC_DIR, "建筑作品-3.png"),
    "logo":   os.path.join(SRC_DIR, "社团徽标.png"),
    "official": os.path.join(SRC_DIR, "官网画面.png"),
}


def crop_ratio(im, ratio, focus_x=0.5, focus_y=0.5):
    """Center crop to an exact width/height ratio, honouring a focus point."""
    w, h = im.size
    target = ratio
    if w / h > target:            # too wide -> trim sides
        nw = int(round(h * target))
        x0 = int(round((w - nw) * focus_x))
        x0 = max(0, min(w - nw, x0))
        return im.crop((x0, 0, x0 + nw, h))
    nh = int(round(w / target))   # too tall -> trim top/bottom
    y0 = int(round((h - nh) * focus_y))
    y0 = max(0, min(h - nh, y0))
    return im.crop((0, y0, w, y0 + nh))


def save_jpg(src, name, ratio, width, focus=(0.5, 0.5), quality=82):
    im = src.convert("RGB") if isinstance(src, Image.Image) else Image.open(src).convert("RGB")
    im = ImageOps.exif_transpose(im)
    im = crop_ratio(im, ratio, *focus)
    im = im.resize((width, int(round(width / ratio))), Image.LANCZOS)
    path = os.path.join(OUT, name)
    im.save(path, "JPEG", quality=quality, optimize=True, progressive=True)
    return name, im.size, os.path.getsize(path)


results = []

# --- Hero: dramatic dusk build by the club -------------------------------
results.append(save_jpg(SRC["build1"], "hero-build.jpg", 16 / 10, 1600))

# --- First screen background: official Minecraft key art, 16:9 full bleed --
# the screenshot ships with minecraft.net's tagline + CTA button on top; drop them
official = ImageOps.exif_transpose(Image.open(SRC["official"]).convert("RGB"))
official = official.crop((0, 86, official.width, official.height))
results.append(save_jpg(official, "hero-bg.jpg", 16 / 9, 1600, quality=80))

# --- About: over-the-shoulder Minecraft session --------------------------
results.append(save_jpg(SRC["photo2"], "about-session.jpg", 4 / 3, 1100, focus=(0.5, 0.45)))

# --- Activity cards ------------------------------------------------------
results.append(save_jpg(SRC["build2"], "card-animation.jpg", 4 / 3, 800, focus=(0.5, 0.4)))
results.append(save_jpg(SRC["build3"], "card-building.jpg", 4 / 3, 800))
results.append(save_jpg(SRC["photo1"], "card-vr.jpg", 4 / 3, 800, focus=(0.72, 0.55)))

# --- Vision panel background --------------------------------------------
results.append(save_jpg(SRC["build1"], "vision-bg.jpg", 16 / 9, 1400, focus=(0.5, 0.5), quality=74))

# --- Gallery strip -------------------------------------------------------
results.append(save_jpg(SRC["build2"], "gallery-1.jpg", 4 / 3, 700, focus=(0.42, 0.5)))
results.append(save_jpg(SRC["photo1"], "gallery-2.jpg", 4 / 3, 700, focus=(0.45, 0.55)))
results.append(save_jpg(SRC["build3"], "gallery-3.jpg", 4 / 3, 700))

# --- Club logo: transparent PNG, black ink (light) + white ink (dark) ----
lg = ImageOps.exif_transpose(Image.open(SRC["logo"]).convert("RGB"))
lg = lg.resize((512, 512), Image.LANCZOS)
arr = np.asarray(lg).astype(np.int16)
mx = arr.max(axis=2)
mn = arr.min(axis=2)
sat = mx - mn
lum = arr.mean(axis=2)

edge_alpha = np.clip((250 - lum) * 255.0 / 30.0, 0, 255)   # fades near-white bg out
ink = lum < 150                                            # neutral dark strokes
colored = (sat > 28) & (lum < 248)                         # the blue MR letters

for name, ink_value in (("logo-light.png", 0), ("logo-dark.png", 255)):
    rgb = arr.copy()
    rgb[ink] = ink_value
    alpha = np.where(colored, 255, edge_alpha)
    alpha = np.where((~ink) & (~colored) & (lum > 245), 0, alpha)
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8),
                     np.clip(alpha, 0, 255).astype(np.uint8)])
    img = Image.fromarray(out, "RGBA")
    p = os.path.join(OUT, name)
    img.save(p, "PNG", optimize=True)
    results.append((name, img.size, os.path.getsize(p)))

# favicon (32-bit RGBA)
fav = Image.open(os.path.join(OUT, "logo-dark.png")).resize((128, 128), Image.LANCZOS)
p = os.path.join(OUT, "favicon.png")
fav.save(p, "PNG", optimize=True)
results.append(("favicon.png", fav.size, os.path.getsize(p)))

# --- QQ join QR code: crop the white card, drop the grey margin ----------
qr = ImageOps.exif_transpose(Image.open(SRC["qq"]).convert("RGB"))
w, h = qr.size                     # 856 x 1522
qr = qr.crop((int(w * 0.085), int(h * 0.145), int(w * 0.915), int(h * 0.845)))
qr = qr.resize((720, int(round(720 * qr.size[1] / qr.size[0]))), Image.LANCZOS)
# keep only the QR modules + a quiet zone, so the code stays big and square
qr = qr.crop((40, 322, 706, 972))
side = max(qr.size) + 56
canvas = Image.new("RGB", (side, side), "white")
canvas.paste(qr, ((side - qr.size[0]) // 2, (side - qr.size[1]) // 2))
qr = canvas.resize((440, 440), Image.LANCZOS)
p = os.path.join(OUT, "join-qq.png")
qr.save(p, "PNG", optimize=True)
results.append(("join-qq.png", qr.size, os.path.getsize(p)))

total = 0
for name, size, nbytes in results:
    total += nbytes
    print(f"{name:22s} {size[0]:>5}x{size[1]:<5} {nbytes/1024:8.1f} KB")
print(f"{'TOTAL':22s} {'':>11} {total/1024:8.1f} KB")
