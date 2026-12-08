"""Download the 3 photos per work listed in index.html into a folder (slow, retries on 429)."""
import http.client, json, os, re, sys, time, urllib.error, urllib.request
UA = "ClaudeCode/1.0 (+https://claude.ai/code) educational-image-fetch"
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
html = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "index.html")).read()
W = json.loads(re.search(r"window\.WORKS = (\[.*?\]);</script>", html, re.S).group(1))
for w in W:
    for n, im in enumerate(w["images"], 1):
        p = os.path.join(out, f"{w['id']}-{n}.jpg")
        if os.path.exists(p) and os.path.getsize(p) > 1000: continue
        for attempt in range(12):
            try:
                data = urllib.request.urlopen(urllib.request.Request(im["src"], headers={"User-Agent": UA}), timeout=60).read()
                open(p, "wb").write(data); break
            except (OSError, http.client.HTTPException) as e:
                if not isinstance(e, urllib.error.HTTPError): time.sleep(20); continue
                if e.code not in (429, 503): print("fail", w["id"], n, e.code, flush=True); break
                time.sleep(30 + 15 * attempt)
        time.sleep(4)
    print("ok", w["id"], flush=True)
print("DONE", flush=True)
