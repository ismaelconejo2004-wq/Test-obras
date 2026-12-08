"""Batched: list images of English Wikipedia articles (50 titles/call), then imageinfo (50 files/call)."""
import json, sys, time, urllib.error, urllib.parse, urllib.request
UA = "TestObrasStudyGame/1.0 (educational flashcards; personal use)"
API = "https://en.wikipedia.org/w/api.php"
arts = json.load(open(sys.argv[1])); out_path = sys.argv[2]
def get(params):
    params = {**params, "format": "json", "formatversion": 2, "maxlag": 5}
    data = urllib.parse.urlencode(params).encode()
    for attempt in range(8):
        try:
            body = urllib.request.urlopen(urllib.request.Request(API, data=data, headers={"User-Agent": UA}), timeout=60).read().decode()
            if body.startswith("{"): return json.loads(body)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503): raise
        w = 30 * (attempt + 1); print("rate limited; wait", w, flush=True); time.sleep(w)
    raise SystemExit("gave up")
titles = list(arts.values()); files_by_title = {}
for k in range(0, len(titles), 50):
    batch = titles[k:k+50]; cont = {}
    while True:
        d = get({"action":"query","titles":"|".join(batch),"prop":"images","imlimit":"max","redirects":1, **cont})
        redir = {r["to"]: r["from"] for r in d["query"].get("redirects", [])}
        norm = {n["to"]: n["from"] for n in d["query"].get("normalized", [])}
        for p in d["query"]["pages"]:
            t = p["title"]; t = redir.get(t, t); t = norm.get(t, t)
            files_by_title.setdefault(t, []).extend(i["title"] for i in p.get("images", []))
        if "continue" not in d: break
        cont = d["continue"]; time.sleep(3)
    time.sleep(3)
allfiles = sorted({f for fs in files_by_title.values() for f in fs if f.lower().endswith((".jpg",".jpeg",".png",".tif",".tiff",".webp"))})
info = {}
for k in range(0, len(allfiles), 50):
    d = get({"action":"query","titles":"|".join(allfiles[k:k+50]),"prop":"imageinfo","iiprop":"url|size|extmetadata",
             "iiextmetadatafilter":"LicenseShortName|Artist","iiurlwidth":900})
    for p in d["query"]["pages"]:
        if not p.get("imageinfo"): continue
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
        info[p["title"]] = {"title":p["title"],"thumb":ii.get("thumburl"),"page":ii.get("descriptionurl"),"w":ii.get("width"),"h":ii.get("height"),
                            "license":md.get("LicenseShortName",{}).get("value",""),"artist":md.get("Artist",{}).get("value","")}
    print("imageinfo", k, flush=True); time.sleep(3)
out = {wid: [info[f] for f in files_by_title.get(t, []) if f in info and (info[f]["w"] or 0) >= 400] for wid, t in arts.items()}
json.dump(out, open(out_path, "w"), indent=1, ensure_ascii=False)
for wid, l in out.items(): print(wid, len(l))
