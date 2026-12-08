"""Build data.js from works.json + shortlist.json + candidate metadata JSON files (args).
Images are hotlinked from Wikimedia Commons (960px standard thumbnails)."""
import html, json, os, re, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
works = json.load(open(os.path.join(root, "tools/works.json")))
short = json.load(open(os.path.join(root, "tools/shortlist.json")))
meta = {}
for f in sys.argv[1:]:
    for lst in json.load(open(f)).values():
        for c in lst: meta[c["title"]] = c
def clean(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()[:80]
def url(c):
    u = c["thumb"].split("?")[0].replace("//thumb.wikimedia.org/", "//upload.wikimedia.org/")
    return u
out = []
for wid, name, period, aliases, _ in works:
    imgs = [{"src": url(meta["File:" + t]), "credit": clean(meta["File:" + t]["artist"]) or "Wikimedia Commons",
             "license": clean(meta["File:" + t]["license"]), "page": meta["File:" + t]["page"]} for t in short[wid]]
    out.append({"id": wid, "name": name, "period": period, "aliases": aliases, "images": imgs[:3], "spare": imgs[3:]})
data = "window.WORKS = " + json.dumps(out, ensure_ascii=False) + ";"
page = open(os.path.join(root, "index.html")).read()
page = re.sub(r'<script id="data">.*?</script>', lambda m: '<script id="data">' + data + '</script>', page, count=1, flags=re.S)
open(os.path.join(root, "index.html"), "w").write(page)
print(len(out), "works,", sum(len(w["images"]) for w in out), "images")
