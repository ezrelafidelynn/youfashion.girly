"""Reusable post template for @youfashion.girly.

Usage:
  python tools/make_post.py <product_no> <raw_image_path> [--headline "..."] [--palette lavender|blush|sage|sky]

Builds a 1080x1350 (Instagram 4:5) and a 1080x1920 (TikTok 9:16) image in posts/.
The product photo should be a clean shot on a white/light background; the
background is removed by flood-filling light pixels from the edges.
"""
import argparse, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT = Path(__file__).resolve().parents[1]
F = "C:/Windows/Fonts/"
PALETTES = {  # soft, simple, never yellow
    "lavender": ((236, 228, 247), (247, 236, 243), (92, 70, 120)),
    "blush":    ((250, 232, 238), (244, 238, 248), (140, 72, 104)),
    "sage":     ((228, 239, 232), (243, 240, 246), (64, 96, 80)),
    "mauve":    ((244, 230, 238), (238, 234, 248), (124, 62, 98)),
    "coral":    ((251, 229, 228), (246, 238, 246), (146, 70, 78)),
    "aqua":     ((222, 242, 242), (243, 240, 248), (54, 100, 104)),
    "periwinkle": ((230, 230, 250), (246, 236, 246), (78, 76, 130)),
    "rose":     ((252, 226, 236), (246, 236, 246), (150, 58, 96)),
    "orchid":   ((240, 226, 250), (250, 238, 246), (112, 66, 140)),
    "mint":     ((222, 244, 236), (240, 251, 246), (34, 104, 84)),
    "dustrose": ((242, 224, 226), (251, 241, 242), (124, 70, 80)),
    "peony":    ((248, 222, 240), (250, 240, 250), (128, 56, 112)),
    "sky":      ((226, 236, 248), (246, 238, 246), (64, 84, 128)),
}
CAT_PALETTE = {"kpop-skincare": "blush", "wonyoungism": "lavender", "fashion": "sky", "lip-makeup": "mauve", "glow-up": "sage", "hair-care": "coral", "fragrance": "lavender", "body-care": "aqua", "sunscreen": "periwinkle", "eye-makeup": "rose", "face-makeup": "orchid", "cleanser": "mint", "hijab": "dustrose", "moisturizer": "peony"}


def font(name, size):
    return ImageFont.truetype(F + name, size)


def cutout(path, tol=28, crop=None):
    im = Image.open(path).convert("RGB")
    if crop:
        W0, H0 = im.size
        im = im.crop((int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)))
    w, h = im.size
    # flood-fill the background from many border points (works for white or flat pastel backgrounds)
    work = im.copy()
    S = (1, 254, 3)
    step = max(w, h) // 24
    seeds = [(x, 0) for x in range(0, w, step)] + [(x, h - 1) for x in range(0, w, step)] +             [(0, y) for y in range(0, h, step)] + [(w - 1, y) for y in range(0, h, step)]
    for sd in seeds:
        if work.getpixel(sd) != S:
            ImageDraw.floodfill(work, sd, S, thresh=tol)
    bg = Image.eval(ImageChops.difference(work, Image.new("RGB", (w, h), S)).convert("L"), lambda v: 255 if v == 0 else 0)
    alpha = ImageChops.invert(bg)
    alpha = keep_main_blobs(alpha)
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.6))
    im.putalpha(alpha)
    return im.crop(alpha.point(lambda v: 255 if v > 20 else 0).getbbox())


def keep_main_blobs(mask, min_share=0.12):
    """Drop small separate pieces (logos, text) and keep the product itself."""
    small = mask.resize((200, int(200 * mask.height / mask.width))).point(lambda v: 255 if v > 128 else 0)
    w, h = small.size
    work, comps, label = small.copy(), [], 1
    for y in range(h):
        for x in range(w):
            if label < 250 and work.getpixel((x, y)) == 255:
                ImageDraw.floodfill(work, (x, y), label)
                area = work.histogram()[label]
                comps.append((area, label)); label += 1
    if not comps:
        return mask
    big = max(a for a, _ in comps)
    keep = {l for a, l in comps if a >= big * min_share}
    keep_small = work.point(lambda v: 255 if v in keep else 0).resize(mask.size).filter(ImageFilter.MaxFilter(9))
    return ImageChops.multiply(mask, keep_small)


def gradient(size, c1, c2):
    w, h = size
    g = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / (h - 1)
        g.putpixel((0, y), tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    return g.resize((w, h))


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        test = (cur + " " + wd).strip()
        if draw.textlength(test, font=fnt) <= width:
            cur = test
        else:
            lines.append(cur); cur = wd
    lines.append(cur)
    return lines


def stars(draw, x, y, rating, size, color):
    import math
    for i in range(5):
        cx, cy = x + i * size * 1.15 + size / 2, y + size / 2
        pts = []
        for k in range(10):
            r = size / 2 if k % 2 == 0 else size / 4.6
            a = math.pi / 2 + k * math.pi / 5
            pts.append((cx + r * math.cos(a), cy - r * math.sin(a)))
        fill = color if rating >= i + 0.75 else None
        draw.polygon(pts, fill=fill, outline=color, width=2)


def build(p, img_path, headline, palette, W, H, out, crop=None):
    c1, c2, ink = PALETTES[palette]
    canvas = gradient((W, H), c1, c2).convert("RGBA")
    d = ImageDraw.Draw(canvas)
    pad = 80

    # soft circle "stage" behind the product
    stage = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    sd = ImageDraw.Draw(stage)
    top_area = int(H * (0.2 if H > 1500 else 0.22))
    prod_h = int(H * (0.46 if H > 1500 else 0.44))
    r = int(min(W * 0.40, prod_h * 0.62))
    cx, cy = W // 2, top_area + prod_h // 2
    sd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 150))
    pass  # no stage circle

    # product cut-out + contact shadow
    prod = cutout(img_path, crop=crop)
    prod.thumbnail((int(W * 0.74), prod_h))
    px, py = (W - prod.width) // 2, cy - prod.height // 2
    sh = Image.new("RGBA", (W, H), (60, 40, 70, 0))
    ImageDraw.Draw(sh).ellipse([px + prod.width * 0.12, py + prod.height - 18, px + prod.width * 0.88, py + prod.height + 22], fill=(60, 40, 70, 70))
    pass  # no shadow
    canvas.alpha_composite(prod, (px, py))
    d = ImageDraw.Draw(canvas)

    # headline: "#5 Dyson Airwrap is THAT GIRL"
    y = int(H * 0.06)
    tag = f"#{p['no']}"
    f_tag, f_head = font("georgiaz.ttf", 64), font("georgia.ttf", 60)
    lines = wrap(d, headline, f_head, W - 2 * pad - d.textlength(tag + " ", font=f_tag))
    d.text((pad, y), tag, font=f_tag, fill=ink)
    x0 = pad + d.textlength(tag + " ", font=f_tag)
    for i, ln in enumerate(lines[:2]):
        d.text((x0, y + 4 + i * 70), ln, font=f_head, fill=(60, 48, 64))

    # bottom card: stars + commentary + cta
    card_top = top_area + prod_h + int(H * 0.035)
    card = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    ImageDraw.Draw(card).rounded_rectangle([pad - 20, card_top, W - pad + 20, card_top + 330 if H > 1500 else H - int(H * 0.085)], 40, fill=(255, 255, 255, 190))
    canvas = Image.alpha_composite(canvas, card)
    d = ImageDraw.Draw(canvas)
    yy = card_top + 34
    stars(d, pad + 10, yy, p["rating"], 40, ink)
    f_small = font("segoeuib.ttf", 30)
    d.text((pad + 10 + 5 * 46 + 16, yy + 2), f"{p['rating']:.1f} · {p['sold']} terjual", font=f_small, fill=(90, 80, 96))
    yy += 70
    f_body = font("segoeui.ttf", 38)
    for ln in wrap(d, p["blurb"], f_body, W - 2 * pad - 20)[:3]:
        d.text((pad + 10, yy), ln, font=f_body, fill=(60, 48, 64)); yy += 50
    yy += 14
    f_cta = font("segoeuib.ttf", 32)
    d.text((pad + 10, yy), f"Cari #{p['no']} di link bio  →", font=f_cta, fill=ink)

    # watermark
    f_wm = font("georgiai.ttf", 36)
    wm = "@youfashion.girly"
    d.text(((W - d.textlength(wm, font=f_wm)) / 2, card_top + 380 if H > 1500 else H - int(H * 0.065)), wm, font=f_wm, fill=ink + (220,))
    canvas.convert("RGB").save(out, quality=95)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("no", type=int)
    ap.add_argument("image")
    ap.add_argument("--headline")
    ap.add_argument("--palette")
    ap.add_argument("--crop", help="fractions x0,y0,x1,y1 of the source image to keep")
    a = ap.parse_args()
    prods = {p["no"]: p for p in json.loads((ROOT / "site/products.json").read_text(encoding="utf-8"))}
    p = prods[a.no]
    pal = a.palette or CAT_PALETTE[p["category"]]
    head = a.headline or f"{p['name'].split(' (')[0]} is THAT GIRL"
    (ROOT / "posts").mkdir(exist_ok=True)
    for (W, H, tag) in [(1080, 1350, "ig"), (1080, 1920, "tiktok")]:
        print(build(p, a.image, head, pal, W, H, ROOT / f"posts/{a.no:02d}_{tag}.jpg", [float(v) for v in a.crop.split(",")] if a.crop else None))


def photo_card(path, crop=None, radius=36):
    """Fallback when the background can't be removed: the real photo with rounded corners."""
    im = Image.open(path).convert("RGB")
    if crop:
        W0, H0 = im.size
        im = im.crop((int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)))
    im = im.convert("RGBA")
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius * im.width // 600, fill=255)
    im.putalpha(m)
    return im


def build_classic(p, img_path, headline, palette, W, H, out, crop=None, nocut=False):
    """Big centered #N, product, name, stars + review count, commentary, handle bottom-right.

    TikTok (tall) slides keep everything inside the app's safe zone: below the
    "Find related content" bar (~top 17%), above the caption/username (~bottom 19%)
    and left of the like/comment button strip on the right (x > ~920 from y ~1040).
    """
    c1, c2, ink = PALETTES[palette]
    canvas = gradient((W, H), c1, c2).convert("RGBA")
    tall = H > 1500
    prod = photo_card(img_path, crop) if nocut else cutout(img_path, crop=crop)
    if tall:
        cy, num_y, max_w, text_w = int(H * 0.40), int(H * 0.175), 760, 760
        prod.thumbnail((int(W * 0.60), int(H * 0.29)) if not nocut else (int(W * 0.54), int(H * 0.28)))
    else:
        cy, num_y, max_w, text_w = int(H * 0.36), int(H * 0.05), W - 160, W - 220
        prod.thumbnail((int(W * 0.62), int(H * 0.33)) if not nocut else (int(W * 0.56), int(H * 0.31)))
    px, py = (W - prod.width) // 2, cy - prod.height // 2
    canvas.alpha_composite(prod, (px, py))
    d = ImageDraw.Draw(canvas)
    f_num = font("segoeuib.ttf", 120)
    num = f"#{p['no']}"
    d.text(((W - d.textlength(num, font=f_num)) / 2, num_y), num, font=f_num, fill=ink)
    f_head = font("segoeuib.ttf", 58)
    y = py + prod.height + int(H * (0.025 if tall else 0.03)) if tall else cy + int(H * 0.185)
    for ln in wrap(d, p.get("title", headline), f_head, max_w)[:2]:
        d.text(((W - d.textlength(ln, font=f_head)) / 2, y), ln, font=f_head, fill=ink); y += 68
    y += 10
    f_small = font("segoeuib.ttf", 30)
    rt = f"{p['rating']:.1f} ({p.get('reviews', '')} penilaian)"
    sx = (W - (5 * 46 + 16 + d.textlength(rt, font=f_small))) / 2
    stars(d, sx, y, p["rating"], 40, ink)
    d.text((sx + 5 * 46 + 16, y + 2), rt, font=f_small, fill=ink)
    y += 64
    f_body = font("segoeui.ttf", 33)
    for ln in wrap(d, p.get("comment", p["blurb"]), f_body, text_w)[:4]:
        d.text(((W - d.textlength(ln, font=f_body)) / 2, y), ln, font=f_body, fill=(70, 58, 76)); y += 46
    f_wm = font("segoeui.ttf", 32)
    wm = "@youfashion.girly"
    if tall:
        d.text((910 - d.textlength(wm, font=f_wm), max(y + 24, int(H * 0.78))), wm, font=f_wm, fill=ink)
    else:
        d.text((W - 60 - d.textlength(wm, font=f_wm), H - 80), wm, font=f_wm, fill=ink)
    canvas.convert("RGB").save(out, quality=95)
    return out
