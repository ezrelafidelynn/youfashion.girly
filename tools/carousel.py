"""Build carousels: cover slide (category title) -> product slides -> CTA slide.

Run: python tools/carousel.py   (renders every carousel in CAROUSELS, IG 4:5 + TikTok 9:16)
Product slides are rendered first by tools/render_all.py.
"""
import json, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import make_post as m
from render_all import JOBS

ROOT = Path(__file__).resolve().parents[1]
CAROUSELS = [
    {"slug": "kpop-idol-skincare", "palette": "blush", "kicker": "K-POP IDOL EDITION",
     "title": "Skincare yang dipakai idol favoritmu", "sub": "Wonyoung · Jennie · Tzuyu · Hearts2Hearts",
     "products": [1, 2, 3, 4]},
    {"slug": "wonyoung-routine", "palette": "blush", "kicker": "IDOL ROUTINE · IVE",
     "title": "Wonyoung skincare & hair routine", "sub": "Dr.Althea (her brand) + Dyson, semua dari official store",
     "products": [15, 16, 1, 17, 18, 5, 19]},
    {"slug": "wonyoungism", "palette": "lavender", "kicker": "WONYOUNGISM",
     "title": "Wonyoung-core starter pack", "sub": "Rambut, kulit & wellness ala princess",
     "products": [5, 6, 7, 8, 9]},
    {"slug": "soft-girl-outfit", "palette": "sky", "kicker": "OUTFIT CATALOG",
     "title": "Soft girl outfit essentials", "sub": "Tas, cardigan, flats, dress & crop tee",
     "products": [10, 11, 12, 13, 14]},
    {"slug": "viral-lip-cream", "palette": "mauve", "kicker": "VIRAL DI SHOPEE",
     "title": "Lip cream paling viral minggu ini", "sub": "Wardah · Hanasui · Timephoria · Maybelline",
     "products": [20, 21, 22, 23]},
    {"slug": "glow-up-korea", "palette": "sage", "kicker": "MAKEUP & CARE",
     "title": "Glow-up essentials ala Korea", "sub": "TIRTIR · rom&nd · LANEIGE · Hanasui · Elfisha",
     "products": [24, 26, 25, 27, 28]},
    {"slug": "viral-hair-care", "palette": "coral", "kicker": "VIRAL DI SHOPEE",
     "title": "Hair care viral buat rambut lembut", "sub": "Billiondollarlab · Daeng Gi Meo Ri · Xiaomi",
     "products": [29, 30, 31, 32]},
    {"slug": "viral-parfum", "palette": "lavender", "kicker": "VIRAL DI SHOPEE",
     "title": "Parfum & body mist paling dicari", "sub": "HMNS · Botanical Essentials · FLOWERGLASS · Pinkberry",
     "products": [35, 33, 34, 36]},
    {"slug": "viral-body-care", "palette": "aqua", "kicker": "VIRAL DI SHOPEE",
     "title": "Body care viral buat kulit halus", "sub": "Amura · NR Beauty · Wardah · Hanasui",
     "products": [37, 38, 39, 40]},
    {"slug": "viral-sunscreen", "palette": "periwinkle", "kicker": "VIRAL DI SHOPEE",
     "title": "Sunscreen viral yang ringan & nggak lengket", "sub": "Facetology · The Originote · OMG · EMINA",
     "products": [42, 41, 43, 44]},
    {"slug": "viral-eye-makeup", "palette": "rose", "kicker": "VIRAL DI SHOPEE",
     "title": "Eye makeup viral buat tatapan mata cantik", "sub": "barenbliss · PINKFLASH · FOCALLURE · DAZZLE ME",
     "products": [45, 46, 48, 47]},
    {"slug": "viral-face-makeup", "palette": "orchid", "kicker": "VIRAL DI SHOPEE",
     "title": "Base makeup viral buat kulit glowing", "sub": "MAKE OVER · ESQA",
     "products": [49, 50, 51, 52]},
    {"slug": "viral-face-wash", "palette": "mint", "kicker": "VIRAL DI SHOPEE",
     "title": "Facial wash viral buat muka bersih seharian", "sub": "Scora · Glad2Glow · EMINA · Wardah",
     "products": [53, 54, 55, 56]},
    {"slug": "viral-hijab", "palette": "dustrose", "kicker": "VIRAL DI SHOPEE",
     "title": "Hijab instan viral, tinggal pakai langsung rapi", "sub": "KENAN · Kalisha",
     "products": [57, 58, 59, 60]},
    {"slug": "viral-moisturizer", "palette": "peony", "kicker": "VIRAL DI SHOPEE",
     "title": "Moisturizer viral buat jaga skin barrier", "sub": "Cetaphil · SKIN1004 · Skin Game · Hanasui",
     "products": [61, 62, 63, 64]},
]


def centered(d, y, text, fnt, fill, W, maxw):
    for ln in m.wrap(d, text, fnt, maxw):
        d.text(((W - d.textlength(ln, font=fnt)) / 2, y), ln, font=fnt, fill=fill)
        y += int(fnt.size * 1.18)
    return y


def product_img(no, h):
    raw, _, crop, nocut = JOBS[no]
    path = ROOT / f"assets/raw/{raw}.jpg"
    im = m.photo_card(path, crop) if nocut else m.cutout(path, crop=crop)
    im.thumbnail((10_000, h))
    return im


def cover(c, W, H, out):
    c1, c2, ink = m.PALETTES[c["palette"]]
    cv = m.gradient((W, H), c1, c2).convert("RGBA")
    d = ImageDraw.Draw(cv)
    tall = H > 1500
    y = int(H * (0.185 if tall else 0.09))
    tw = 780 if tall else W - 140
    y = centered(d, y, c["kicker"], m.font("segoeuib.ttf", 34), ink, W, W)
    y = centered(d, y + 24, c["title"], m.font("segoeuib.ttf", 84), ink, W, tw)
    y = centered(d, y + 18, c["sub"], m.font("segoeui.ttf", 38), (90, 78, 96), W, tw - 20)
    # product row (TikTok: kept left of the right-side button strip)
    row_h = int(H * (0.22 if tall else 0.26))
    row_w = 760 if tall else W - 120
    ims = [product_img(n, row_h) for n in c["products"][:4]]
    gap = 24
    scale = min(1, (row_w - gap * (len(ims) - 1)) / sum(i.width for i in ims))
    ims = [i.resize((max(1, int(i.width * scale)), max(1, int(i.height * scale)))) for i in ims]
    x = (W - sum(i.width for i in ims) - gap * (len(ims) - 1)) // 2
    base = y + (int(H * 0.04) + max(i.height for i in ims) if tall else int(H * 0.06) + row_h)
    for i in ims:
        cv.alpha_composite(i, (x, base - i.height)); x += i.width + gap
    d = ImageDraw.Draw(cv)
    yy = centered(d, base + int(H * (0.04 if tall else 0.05)), "Geser untuk lihat semuanya  →", m.font("segoeuib.ttf", 36), ink, W, W)
    f_wm = m.font("segoeui.ttf", 32)
    wm = "@youfashion.girly"
    if tall:
        d.text((910 - d.textlength(wm, font=f_wm), max(yy + 30, int(H * 0.78))), wm, font=f_wm, fill=ink)
    else:
        d.text((W - 60 - d.textlength(wm, font=f_wm), H - 80), wm, font=f_wm, fill=ink)
    cv.convert("RGB").save(out, quality=95)


def cta(c, W, H, out):
    c1, c2, ink = m.PALETTES[c["palette"]]
    cv = m.gradient((W, H), c1, c2).convert("RGBA")
    d = ImageDraw.Draw(cv)
    tall = H > 1500
    y = int(H * (0.25 if tall else 0.30))
    y = centered(d, y, "Follow for more catalog", m.font("segoeuib.ttf", 86), ink, W, 760 if tall else W - 140)
    y = centered(d, y + 30, "@youfashion.girly", m.font("segoeui.ttf", 46), ink, W, W)
    # request box
    box_top = y + int(H * 0.07)
    lines = ["Mau produk apa lagi?", "Request di komen ya!", "Semua link: cari nomornya di link bio"]
    card = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    bx = 160 if tall else 110
    ImageDraw.Draw(card).rounded_rectangle([bx, box_top, W - bx, box_top + 300], 40, fill=(255, 255, 255, 200))
    cv = Image.alpha_composite(cv, card)
    d = ImageDraw.Draw(cv)
    yy = box_top + 50
    iw = 640 if tall else W - 260
    yy = centered(d, yy, lines[0], m.font("segoeuib.ttf", 48), ink, W, iw)
    yy = centered(d, yy + 6, lines[1], m.font("segoeuib.ttf", 48), ink, W, iw)
    centered(d, yy + 26, lines[2], m.font("segoeui.ttf", 32), (90, 78, 96), W, iw)
    cv.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    for c in CAROUSELS:
        for W, H, tag in [(1080, 1350, "ig"), (1080, 1920, "tiktok")]:
            folder = ROOT / f"posts/carousels/{c['slug']}/{tag}"
            folder.mkdir(parents=True, exist_ok=True)
            for f in folder.glob("*.jpg"):
                f.unlink()
            cover(c, W, H, folder / "01_cover.jpg")
            for i, no in enumerate(c["products"], start=2):
                shutil.copy(ROOT / f"posts/{no:02d}_{tag}.jpg", folder / f"{i:02d}_product_{no}.jpg")
            cta(c, W, H, folder / f"{len(c['products']) + 2:02d}_follow.jpg")
        print("built", c["slug"])
