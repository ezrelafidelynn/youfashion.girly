"""Render every product in Style B (IG 4:5 + TikTok 9:16). Edit JOBS to change photo/crop/headline."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import make_post as m

ROOT = Path(__file__).resolve().parents[1]
# no: (raw image, headline, crop fractions or None, nocut)
JOBS = {
    1: ("1_1", "Dr.Althea 345 Relief Cream is THAT GIRL", [0, 0.12, 0.55, 1], False),
    2: ("2_0", "Vaseline Gluta-Hya serum is THAT GIRL", [0, 0.2, 1, 0.86], False),
    3: ("3_0", "Pond's Bright Miracle foam is THAT GIRL", None, True),
    4: ("4_0", "barenbliss Bloomvegan cushion is THAT GIRL", None, True),
    5: ("5_0", "Dyson Airwrap is THAT GIRL", [0.38, 0.2, 1, 1], False),
    6: ("6_0", "Medicube AGE-R Booster Pro is THAT GIRL", None, True),
    7: ("7_0", "SOME BY MI Yuja Niacin set is THAT GIRL", [0, 0.12, 0.7, 0.92], False),
    8: ("8_0", "LANEIGE Water Bank serum is THAT GIRL", [0.15, 0.1, 0.45, 1], False),
    9: ("9_0", "Kin + Ally yoga mat is THAT GIRL", [0, 0.15, 0.5, 0.75], False),
    10: ("10_0", "En-Ji Miryun bag is THAT GIRL", None, False),
    11: ("11_0", "Coquette ribbon cardigan is THAT GIRL", [0, 0.08, 1, 1], False),
    12: ("12_0", "Margaret Ballet Flats are THAT GIRL", None, False),
    13: ("13_1", "Soft girl ruffle dress is THAT GIRL", None, True),
    15: ("15_0", "Dr.Althea Vitamin C serum is THAT GIRL", None, True),
    16: ("16_0", "Dr.Althea Aqua Glowing sunscreen is THAT GIRL", None, True),
    17: ("17_0", "Dr.Althea 147 Barrier Cream is THAT GIRL", None, True),
    18: ("18_0", "Dr.Althea 345 Relief Mist is THAT GIRL", None, True),
    19: ("19_0", "Dyson Supersonic is THAT GIRL", [0.36, 0.08, 1, 1], False),
    20: ("20_0", "Wardah Matte Lip Cream", None, True),
    21: ("21_0", "Hanasui Liplast Cream", None, True),
    22: ("22_0", "Timephoria Eternal Lip Matte", [0.25, 0.02, 0.75, 0.78], True),
    23: ("23_0", "Maybelline Superstay Matte Ink", None, True),
    24: ("24_0", "TIRTIR Mask Fit Red Cushion", [0.2, 0.40, 0.92, 0.97], True),
    25: ("25_0", "LANEIGE Lip Sleeping Mask", [0.1, 0.37, 0.40, 0.80], True),
    26: ("26_1", "rom&nd Juicy Lasting Tint", [0, 0.3, 1, 0.95], True),
    27: ("27_0", "Hanasui Next Level Butter Balm", [0.04, 0.05, 0.46, 0.97], True),
    28: ("28_0", "Elfisha Skin Paket Lengkap", [0.17, 0.5, 0.82, 0.93], True),
    29: ("29_1", "Billiondollarlab Super Smooth Hair Serum", [0.34, 0.25, 0.66, 0.72], True),
    30: ("30_0", "Daeng Gi Meo Ri Shampoo for Damaged Hair", [0.1, 0.15, 0.36, 0.97], False),
    31: ("31_1", "Billiondollarlab Hair Glaze Hair Mask", [0.3, 0.28, 0.7, 0.68], True),
    32: ("32_0", "Xiaomi Ionic Hair Dryer H300", [0.15, 0.05, 0.9, 0.95], True),
    33: ("33_0", "Botanical Essentials Hair & Body Moodshake Mist", [0.03, 0.35, 0.64, 0.97], True),
    34: ("34_0", "FLOWERGLASS Hair & Body Mist La Vie En Rose", [0.07, 0.16, 0.255, 0.97], True),
    35: ("35_0", "HMNS Philea Eau De Parfum", [0.27, 0.12, 0.6, 0.9], True),
    36: ("36_0", "Pinkberry Hair & Body Mist Evening Tea", [0.09, 0.2, 0.345, 0.97], True),
    37: ("37_0", "Amura Double Action Body Serum", [0.07, 0.17, 0.37, 0.86], True),
    38: ("38_0", "NR Beauty AHA Body Lotion", [0.28, 0.2, 0.75, 0.86], True),
    39: ("39_0", "Wardah Soft Body Scrub", [0.03, 0.5, 0.9, 0.9], True),
    40: ("40_0", "Hanasui Brightening Body Scrub", [0.07, 0.18, 0.45, 0.78], True),
    41: ("41_0", "Facetology Triple Care Sunscreen SPF 40", [0.52, 0.22, 0.88, 0.97], True),
    42: ("42_0", "The Originote Ceramella Sunscreen SPF 50", [0.18, 0.14, 0.45, 0.78], True),
    43: ("43_0", "OMG Oh My Glow UV Sunscreen SPF 50", [0.4, 0.25, 0.66, 0.9], True),
    44: ("44_0", "EMINA Sun Battle Bright Glow SPF 35", [0.03, 0.17, 0.40, 0.97], True),
    45: ("45_0", "BNB barenbliss Roll To Volume & High Mascara", [0.22, 0.3, 0.56, 0.86], True),
    46: ("46_1", "PINKFLASH Liquid Eyeliner Waterproof Black E01", [0.0, 0.1, 0.38, 1.0], True),
    47: ("47_1", "FOCALLURE Waterproof Long-Lasting Eyebrow Pencil", [0.0, 0.0, 0.42, 1.0], True),
    48: ("48_0", "DAZZLE ME Lock & Wing! Duo Eyeliner", [0.05, 0.1, 0.45, 0.95], True),
    49: ("fm49_1", "MAKE OVER Hydrastay Prismatic Glass Cushion", [0.125, 0.25, 0.68, 0.74], True),
    50: ("fm50_1", "MAKE OVER Powerstay Sync Matte Cushion", [0.13, 0.37, 0.68, 0.9], True),
    51: ("fm51_0", "ESQA Flawless Liquid Concealer", [0.17, 0.14, 0.5, 0.88], True),
    52: ("fm52_1", "ESQA Wonder Crush Liquid Blush", [0.115, 0.18, 0.5, 0.88], True),
    53: ("cl53_1", "Scora Succinic Acid Hydra Calm Cleanser", [0.06, 0.05, 0.43, 0.97], True),
    54: ("cl54_0", "Glad2Glow Facial Wash All Series", [0.03, 0.22, 0.97, 0.8], True),
    55: ("cl55_0", "EMINA Gelato Cleanser", [0.0, 0.3, 0.5, 0.9], True),
    56: ("cl56_0", "WARDAH Facial Wash All Series", [0.03, 0.25, 0.97, 0.98], True),
    57: ("hj57_1", "KENAN Dzevada Instan Bergo Daily Hijab", None, True),
    58: ("hj58_1", "KENAN Tirany Hijab Segitiga Instan", None, True),
    59: ("hj59_2", "Kalisha Saira Hijab Bergo Instan Bandana", None, True),
    60: ("hj60_2", "Kalisha x Mima Vanya Hijab Bergo Instan", None, True),
    61: ("61_0", "Cetaphil Moisturizing Cream 100g", [0.36, 0.26, 0.66, 0.88], True),
    62: ("62_1", "SKIN1004 Centella Soothing Cream 75ml", [0.33, 0.37, 0.69, 0.95], True),
    63: ("63_clean", "Skin Game Kind Watery Moisturizer", [0.17, 0.275, 0.315, 0.825], True),
    64: ("64_1", "Hanasui Ceramide Probiotics Moisturizer Gel", [0.08, 0.34, 0.44, 0.97], True),
    14: ("14_1", "Elavoz Lara crop tee is THAT GIRL", [0, 0, 1, 0.8], True),
}

if __name__ == "__main__":
    prods = {p["no"]: p for p in json.loads((ROOT / "site/products.json").read_text(encoding="utf-8"))}
    only = {int(a) for a in sys.argv[1:]} or set(JOBS)
    for no in sorted(only):
        raw, head, crop, nocut = JOBS[no]
        p = prods[no]
        pal = m.CAT_PALETTE[p["category"]]
        for W, H, tag in [(1080, 1350, "ig"), (1080, 1920, "tiktok")]:
            m.build_classic(p, ROOT / f"assets/raw/{raw}.jpg", head, pal, W, H, ROOT / f"posts/{no:02d}_{tag}.jpg", crop, nocut)
        print("rendered", no)
