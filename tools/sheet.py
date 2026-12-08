"""Contact sheet: one row per work, candidates labelled with their index."""
import hashlib, json, os, sys
from PIL import Image, ImageDraw
cands, cache, out = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
ids = sys.argv[4].split(",")
N, T = 8, 180
sheet = Image.new("RGB", (N * T + 200, len(ids) * T), "white"); d = ImageDraw.Draw(sheet)
for r, wid in enumerate(ids):
    d.text((4, r * T + 80), wid, fill="black")
    for i in range(N):
        p = os.path.join(cache, hashlib.sha1(c["title"].encode()).hexdigest()[:12] + ".jpg")
        if not os.path.exists(p): continue
        try: im = Image.open(p).convert("RGB")
        except Exception: continue
        im.thumbnail((T - 6, T - 6)); sheet.paste(im, (200 + i * T, r * T + 3))
        d.rectangle((200 + i * T, r * T + 3, 200 + i * T + 18, r * T + 18), fill="red"); d.text((204 + i * T, r * T + 4), str(i), fill="white")
sheet.save(out, quality=80)
