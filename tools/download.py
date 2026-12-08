"""Download the first N candidate thumbnails per work (polite, sequential) into a cache dir."""
import hashlib, json, os, sys, time, urllib.error, urllib.request
UA = "ClaudeCode/1.0 (+https://claude.ai/code) educational-image-fetch"
cands, cache, n = json.load(open(sys.argv[1])), sys.argv[2], int(sys.argv[3])
only = sys.argv[4:]  # optional work ids
os.makedirs(cache, exist_ok=True)
for wid, lst in cands.items():
    if only and wid not in only: continue
    for i, c in enumerate(lst[:n]):
        p = os.path.join(cache, hashlib.sha1(c["title"].encode()).hexdigest()[:12] + ".jpg")
        if os.path.exists(p) or not c.get("thumb"): continue
        for attempt in range(3):
            try:
                data = urllib.request.urlopen(urllib.request.Request(c["thumb"].replace("//thumb.wikimedia.org/", "//upload.wikimedia.org/").split("?")[0], headers={"User-Agent": UA}), timeout=60).read()
                open(p, "wb").write(data); break
            except urllib.error.HTTPError as e:
                if e.code not in (429, 503): print("skip", wid, i, e.code); break
                print("429", wid, i, flush=True); time.sleep(60)
        time.sleep(15)
    print(wid, flush=True)
