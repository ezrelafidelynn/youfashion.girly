"""3D-style product mockup pins (1000x1500) for Pinterest: product on a stone podium in a soft studio scene.
Run: python tools/mockup3d.py [no ...]  -> posts/pinterest/NN.jpg"""
import json, random, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import make_post as m
from render_all import JOBS

ROOT = Path(__file__).resolve().parents[1]
W, H = 1000, 1500
SCENES = {  # wall top, wall bottom, podium top, podium side, ink
    "kpop-skincare": ((226, 205, 196), (240, 224, 216), (247, 238, 232), (214, 192, 184), (110, 66, 70)),
    "wonyoungism":   ((212, 206, 226), (234, 228, 240), (244, 240, 248), (200, 192, 214), (84, 66, 112)),
    "glow-up":       ((208, 224, 214), (228, 240, 232), (242, 248, 244), (186, 206, 194), (52, 84, 68)),
    "lip-makeup":    ((232, 208, 222), (244, 230, 240), (250, 242, 247), (214, 190, 206), (124, 62, 98)),
    "hair-care":     ((238, 208, 212), (250, 232, 234), (253, 244, 245), (222, 190, 196), (130, 62, 72)),
    "fragrance":     ((212, 206, 226), (234, 228, 240), (244, 240, 248), (200, 192, 214), (84, 66, 112)),
    "body-care":     ((200, 228, 228), (226, 242, 242), (240, 249, 249), (180, 206, 208), (44, 88, 92)),
    "sunscreen":     ((214, 214, 238), (236, 232, 248), (246, 244, 252), (194, 192, 220), (70, 68, 120)),
    "eye-makeup":    ((240, 208, 222), (250, 232, 240), (253, 244, 248), (222, 190, 204), (138, 54, 90)),
    "face-makeup":   ((232, 214, 244), (244, 232, 250), (250, 244, 252), (212, 192, 226), (108, 62, 138)),
    "cleanser":      ((214, 240, 228), (232, 248, 240), (244, 252, 248), (178, 218, 202), (30, 98, 78)),
    "hijab":         ((238, 214, 218), (250, 234, 236), (253, 245, 246), (222, 192, 198), (122, 62, 74)),
    "moisturizer":   ((240, 212, 232), (250, 234, 246), (253, 245, 251), (220, 190, 212), (128, 56, 112)),
    "fashion":       ((204, 220, 234), (232, 240, 247), (244, 248, 252), (190, 204, 220), (60, 80, 110)),
}


def scene(sc):
    top, bot, ptop, pside, ink = sc
    bg = m.gradient((W, H), top, bot).convert("RGBA")
    rnd = random.Random(7)
    # soft plaster texture
    n = Image.effect_noise((W, H), 38).convert("L").filter(ImageFilter.GaussianBlur(14))
    tex = Image.merge("RGBA", (n, n, n, n.point(lambda v: 26)))
    bg = Image.alpha_composite(bg, tex)
    # window light patch
    light = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(light).polygon([(520, 0), (1000, 0), (1000, 900), (700, 1000)], fill=(255, 255, 255, 70))
    bg = Image.alpha_composite(bg, light.filter(ImageFilter.GaussianBlur(40)))
    return bg


def podium(bg, sc, cx, top_y, w, depth, height):
    _, _, ptop, pside, _ = sc
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - w // 2 - 20, top_y + height - 10, cx + w // 2 + 60, top_y + height + 70], fill=(70, 50, 50, 90))
    bg = Image.alpha_composite(bg, sh.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(bg)
    # side (front face) then top face as a squashed rounded slab
    d.rounded_rectangle([cx - w // 2, top_y + depth // 2, cx + w // 2, top_y + height], 26, fill=pside)
    d.rounded_rectangle([cx - w // 2, top_y, cx + w // 2, top_y + depth + 14], 36, fill=ptop)
    d.rounded_rectangle([cx - w // 2 + 6, top_y + depth // 2 + 8, cx + w // 2 - 6, top_y + height - 8], 22, outline=(255, 255, 255, 90), width=3)
    return bg


def build(p, out):
    raw, _, crop, nocut = JOBS[p["no"]]
    sc = SCENES[p["category"]]
    ink = sc[4]
    bg = scene(sc)
    d = ImageDraw.Draw(bg)
    # title block (top)
    y = 120
    f_k = m.font("segoeuib.ttf", 30)
    kick = {"kpop-skincare": "K-BEAUTY PICK", "wonyoungism": "WONYOUNGISM", "fashion": "SOFT GIRL OUTFIT", "lip-makeup": "VIRAL LIP PICK", "glow-up": "GLOW-UP PICK", "hair-care": "HAIR CARE PICK", "fragrance": "PARFUM VIRAL", "body-care": "BODY CARE VIRAL", "sunscreen": "SUNSCREEN VIRAL", "eye-makeup": "EYE MAKEUP VIRAL", "face-makeup": "FACE MAKEUP VIRAL", "cleanser": "FACE WASH VIRAL", "hijab": "HIJAB INSTAN VIRAL", "moisturizer": "MOISTURIZER VIRAL"}[p["category"]]
    d.text(((W - d.textlength(kick, font=f_k)) / 2, y), kick, font=f_k, fill=ink)
    y += 60
    f_t = m.font("segoeuib.ttf", 70)
    for ln in m.wrap(d, p["title"], f_t, 820):
        d.text(((W - d.textlength(ln, font=f_t)) / 2, y), ln, font=f_t, fill=ink); y += 84
    # podium + product
    pod_top, pod_w, depth, height = 1040, 760, 90, 300
    bg = podium(bg, sc, W // 2, pod_top, pod_w, depth, height)
    path = ROOT / f"assets/raw/{raw}.jpg"
    im = m.photo_card(path, crop) if nocut else m.cutout(path, crop=crop)
    base = pod_top + depth // 2 + 30
    im.thumbnail((700, min(760, base - y - 24)))
    # contact shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([W // 2 - im.width // 2 + 10, base - 16, W // 2 + im.width // 2 - 10, base + 24], fill=(60, 40, 40, 110))
    bg = Image.alpha_composite(bg, sh.filter(ImageFilter.GaussianBlur(12)))
    bg.alpha_composite(im, (W // 2 - im.width // 2, base - im.height))
    d = ImageDraw.Draw(bg)
    # price + rating on the podium face
    f_p = m.font("segoeuib.ttf", 54)
    price = "Rp" + f"{p['price']:,}".replace(",", ".")
    d.text(((W - d.textlength(price, font=f_p)) / 2, pod_top + 150), price, font=f_p, fill=ink)
    f_s = m.font("segoeui.ttf", 32)
    txt = f"{str(p['rating']).replace('.', ',')} ({p['reviews']} penilaian)"
    ss = 30; sw = ss * 1.15 * 5
    tw = d.textlength(txt, font=f_s); x0 = (W - (sw + 18 + tw)) / 2
    m.stars(d, x0, pod_top + 226, p['rating'], ss, ink)
    d.text((x0 + sw + 18, pod_top + 222), txt, font=f_s, fill=ink)
    f_w = m.font("segoeui.ttf", 28)
    wm = "@youfashion.girly"
    d.text(((W - d.textlength(wm, font=f_w)) / 2, H - 90), wm, font=f_w, fill=ink)
    bg.convert("RGB").save(out, quality=94)


if __name__ == "__main__":
    prods = {p["no"]: p for p in json.loads((ROOT / "site/products.json").read_text(encoding="utf-8"))}
    only = [int(a) for a in sys.argv[1:]] or sorted(prods)
    (ROOT / "posts/pinterest").mkdir(parents=True, exist_ok=True)
    for no in only:
        build(prods[no], ROOT / f"posts/pinterest/{no:02d}.jpg"); print("ok", no)
