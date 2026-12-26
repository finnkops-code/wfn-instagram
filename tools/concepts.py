"""Render concept designs (article post in variant A and B) into preview/concepts/.
Uses a drawn stand-in photo and fictional headlines: for design approval only, never posted."""
import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bot  # noqa: E402

OUT = ROOT / "preview" / "concepts"
OUT.mkdir(parents=True, exist_ok=True)


def stand_in_photo(w, h, seed=3) -> Path:
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    horizon = int(h * 0.42)
    for y in range(horizon):  # sky
        t = y / horizon
        d.line([(0, y), (w, y)], fill=(int(120 + 100 * t), int(170 + 70 * t), int(220 + 25 * t)))
    for i in range(70):  # tree line
        x = rnd.randint(-60, w + 60)
        r = rnd.randint(40, 110)
        d.ellipse([x - r, horizon - r * 1.3, x + r, horizon + 30], fill=(rnd.randint(20, 40), rnd.randint(70, 95), rnd.randint(40, 55)))
    for y in range(horizon, h):  # grass with mowing stripes
        t = (y - horizon) / (h - horizon)
        g = int(150 - 60 * t)
        d.line([(0, y), (w, y)], fill=(int(70 - 30 * t), g, int(55 - 20 * t)))
    for k in range(8):
        x0 = int(w * (k / 8))
        d.polygon([(w / 2 + (x0 - w / 2) * 0.15, horizon), (w / 2 + (x0 + w / 16 - w / 2) * 0.15, horizon),
                   (x0 + w / 16, h), (x0, h)], fill=(80, 160, 70) if k % 2 else (66, 142, 60))
    # doel en bal
    gx, gy = int(w * 0.62), int(h * 0.56)
    for a in ([gx - 260, gy - 190, gx + 260, gy - 180], [gx - 260, gy - 190, gx - 250, gy], [gx + 250, gy - 190, gx + 260, gy]):
        d.rectangle(a, fill=(245, 245, 245))
    d.ellipse([gx - 330, gy + 60, gx - 280, gy + 110], fill=(255, 90, 31))
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    p = OUT / f"_stand-in-{w}x{h}.jpg"
    im.save(p, quality=92)
    return p


land = stand_in_photo(1600, 1000)
arts = [
    {"url": "https://worldfootballnews.org/news/eredivisie/concept-a/", "image_path": land,
     "headline": "CONCEPT: Rovers seal the title with a stoppage-time winner", "published": "2026-12-26T16:00:00Z"},
    {"url": "https://worldfootballnews.org/news/womens-super-league/concept-b/", "image_path": land,
     "headline": "CONCEPT: Athletic sign record-breaking striker until 2030", "published": "2026-12-26T18:00:00Z"},
]
for variant in ("A", "B"):
    bot.CFG["design_variant"] = variant
    bot._mark_cache.clear()
    for i, a in enumerate(arts):
        t = bot.render(a, OUT / f"concept-article-{variant}{i + 1}.jpg")
        print(variant, i + 1, t)
    print(bot.build_caption(arts[0]))
    print("---- facebook")
    print(bot.build_caption(arts[0], "facebook"))
bot.CFG["design_variant"] = "A"
