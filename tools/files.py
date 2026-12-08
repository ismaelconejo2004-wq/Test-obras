import json, sys, time, urllib.parse, urllib.request
UA = "ClaudeCode/1.0 (+https://claude.ai/code) educational-image-search"
out_path = sys.argv[1]; out = json.load(open(out_path))
def get(p):
    for a in range(6):
        try:
            b = urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({**p, "format": "json"}), headers={"User-Agent": UA}), timeout=30).read().decode()
            if b.startswith("{"): return json.loads(b)
        except Exception as e: print(e)
        time.sleep(40)
II = {"prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiextmetadatafilter": "LicenseShortName|Artist", "iiurlwidth": 960}
for spec in sys.argv[2:]:
    wid, kind, q = spec.split("::")
    gen = {"generator": "categorymembers", "gcmtitle": q, "gcmtype": "file", "gcmlimit": 50} if kind == "cat" else {"generator": "search", "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": 15}
    d = get({"action": "query", **gen, **II})
    lst = []
    for p in (d or {}).get("query", {}).get("pages", {}).values():
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
        lst.append({"title": p["title"], "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"), "w": ii.get("width"), "h": ii.get("height"),
                    "license": md.get("LicenseShortName", {}).get("value", ""), "artist": md.get("Artist", {}).get("value", "")})
    out[wid] = out.get(wid, []) + lst; json.dump(out, open(out_path, "w"), indent=1, ensure_ascii=False)
    print(wid, [x["title"] for x in lst]); time.sleep(8)
