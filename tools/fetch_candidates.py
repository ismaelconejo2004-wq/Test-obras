"""Search Wikimedia Commons for candidate photos of each work (polite, sequential)."""
import json, sys, time, urllib.error, urllib.parse, urllib.request
UA = "ClaudeCode/1.0 (+https://claude.ai/code) educational-image-search"
API = "https://commons.wikimedia.org/w/api.php"
works = json.load(open(sys.argv[1]))
out_path = sys.argv[2]
try: out = json.load(open(out_path))
except Exception: out = {}
def get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(6):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try: body = urllib.request.urlopen(req, timeout=30).read().decode()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503): raise
            body = ""
        if body.startswith("{"): return json.loads(body)
        wait = 30 * (attempt + 1); print("  rate limited, waiting", wait, flush=True); time.sleep(wait)
    raise SystemExit("gave up")
for wid, name, period, aliases, q in works:
    if wid in out: continue
    d = get({"action":"query","format":"json","generator":"search","gsrsearch":q+" filetype:bitmap",
             "gsrnamespace":6,"gsrlimit":12,"prop":"imageinfo","iiprop":"url|size|extmetadata",
             "iiextmetadatafilter":"LicenseShortName|Artist","iiurlwidth":800,"maxlag":5})
    pages = sorted(d.get("query",{}).get("pages",{}).values(), key=lambda p:p.get("index",99))
    cands = []
    for p in pages:
        ii = p["imageinfo"][0]; md = ii.get("extmetadata",{})
        cands.append({"title":p["title"],"thumb":ii.get("thumburl"),"page":ii.get("descriptionurl"),
                      "w":ii.get("width"),"h":ii.get("height"),
                      "license":md.get("LicenseShortName",{}).get("value",""),
                      "artist":md.get("Artist",{}).get("value","")})
    out[wid] = cands; json.dump(out, open(out_path,"w"), indent=1, ensure_ascii=False)
    print(wid, len(cands), flush=True); time.sleep(10)
