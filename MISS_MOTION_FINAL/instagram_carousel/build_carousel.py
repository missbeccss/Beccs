#!/usr/bin/env python3
"""Build the Instagram carousel (4:5, 1080x1350) and the Stories reserves (9:16, 1080x1920).
Source files are read only. No filters, no colour grading: crop and resize only."""
import os, subprocess
from PIL import Image, ImageOps

SRC = "/root/.claude/uploads/da3259cf-630c-5004-9d62-e08aab0118a1/"
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = "/tmp/claude-0/s/337335215905/scratchpad/carousel_work"
os.makedirs(WORK, exist_ok=True)

def still_from_video(name, fraction, out_name):
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", SRC + name]).decode())
    out = os.path.join(WORK, out_name)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.2f" % (d * fraction), "-i", SRC + name,
                    "-frames:v", "1", out], check=True)
    return Image.open(out).convert("RGB")

def photo(name):
    # Final photographs are stored rotated; apply the EXIF orientation so they display upright.
    return ImageOps.exif_transpose(Image.open(SRC + name)).convert("RGB")

def crop_45(im, top):
    """4:5 crop, full width, starting at pixel row `top`."""
    h = int(im.width * 5 / 4)
    top = max(0, min(top, im.height - h))
    return im.crop((0, top, im.width, top + h))

def crop_916(im, top):
    h = int(im.width * 16 / 9)
    top = max(0, min(top, im.height - h))
    return im.crop((0, top, im.width, top + h))

# ---- Carousel, in posting order -------------------------------------------------------
carousel = [
    ("01_cover", "photo", "6fa1c3ac-image.jpg", 120),
    ("02_duo_close", "photo", "0bef5fa6-image.jpg", 0),
    ("03_connection_bts", "still", ("ae3e824d-IMG_5696.mp4", 0.50), 150),
    ("04_necklace_detail", "photo", "4bc605a4-image.jpg", 300),
    ("05_coffee_ceremony", "photo", "176804d6-image.jpg", 180),
    ("06_hands_together", "photo", "29b8aedd-image.jpg", 100),
    ("07_standing_row", "photo", "e73efbea-image.jpg", 60),
]
for n, (slug, kind, src, top) in enumerate(carousel, start=1):
    im = photo(src) if kind == "photo" else still_from_video(*src, out_name=f"{slug}.png")
    c = crop_45(im, top)
    out = c.resize((1080, 1350), Image.LANCZOS)
    out.save(os.path.join(HERE, f"{slug}.jpg"), quality=93, subsampling=0)
    print("carousel", slug, im.size, "->", out.size)

# ---- Stories reserves (BTS stills, 9:16) -------------------------------------------
reserves = [
    ("R1_veil_bts", ("21511241-IMG_5663.mp4", 0.45)),
    ("R2_camera_screen_bts", ("bdfa5837-IMG_5700.mp4", 0.60)),
    ("R3_mirror_cuff_bts", ("e550a126-IMG_5624.mp4", 0.60)),
    ("R4_coffee_group_bts", ("ae3e824d-IMG_5696.mp4", 0.80)),
    ("R5_set_wide_bts", ("1b766964-IMG_5670.mp4", 0.90)),
]
for slug, (src, frac) in reserves:
    im = still_from_video(src, frac, out_name=f"{slug}.png")
    c = crop_916(im, 0)
    out = c.resize((1080, 1920), Image.LANCZOS)
    out.save(os.path.join(HERE, "stories_reserve", f"{slug}.jpg"), quality=93, subsampling=0)
    print("reserve", slug, im.size, "->", out.size)
