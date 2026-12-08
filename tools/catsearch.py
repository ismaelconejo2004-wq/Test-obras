import json, sys, time, urllib.parse, urllib.request
UA = "ClaudeCode/1.0 (+https://claude.ai/code) educational-image-search"
def get(p):
    for a in range(5):
        try:
            b = urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({**p, "format": "json"}), headers={"User-Agent": UA}), timeout=30).read().decode()
            if b.startswith("{"): return json.loads(b)
        except Exception as e: print(e)
        time.sleep(40)
for q in sys.argv[1:]:
    d = get({"action": "query", "list": "search", "srsearch": q, "srnamespace": 14, "srlimit": 8})
    print(q, "->", [x["title"] for x in d["query"]["search"]]); time.sleep(8)
