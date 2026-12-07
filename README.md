# yourfashion.girly affiliate

- `site/` static product finder (deploy this folder on Vercel; no build step). Edit `site/products.json` to add products; set `thumbnail` to your own posted photo URL.
- `tools/make_post.py` reusable post template (IG 4:5 + TikTok 9:16). Example:
  `python tools/make_post.py 12 assets/raw/12_0.jpg --headline "Margaret Ballet Flats are THAT GIRL"`
- `posts/` rendered drafts.
- `research/shortlist.md` verified offers with estimated commission (keep private).
