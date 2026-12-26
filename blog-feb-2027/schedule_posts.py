#!/usr/bin/env python3
"""Schedule the January 2027 blog posts on nsslaptopservicecenter.com.
Usage: python3 schedule_posts.py [--dry-run]
Reads WP_USER / WP_APP_PASSWORD from ../.nss-site.env (or NSS_ENV path) and posts.json next to this file.
Skips any post whose slug already exists. Writes results to schedule-log.json."""
import base64, datetime, json, os, sys, urllib.request, urllib.parse, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://www.nsslaptopservicecenter.com"
DRY = "--dry-run" in sys.argv

def load_env():
    for p in [os.environ.get("NSS_ENV", ""), os.path.join(HERE, "..", ".nss-site.env"), os.path.join(HERE, ".nss-site.env")]:
        if p and os.path.exists(p):
            env = {}
            for line in open(p):
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip().removeprefix("export ").strip()] = v.strip().strip('"').strip("'")
            return env
    sys.exit("env file not found")

env = load_env()
AUTH = "Basic " + base64.b64encode(f"{env['WP_USER']}:{env['WP_APP_PASSWORD']}".encode()).decode()

def api(method, path, data=None, params=None):
    url = SITE + "/wp-json" + path + ("?" + urllib.parse.urlencode(params) if params else "")
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers={
        "Authorization": AUTH, "Content-Type": "application/json", "User-Agent": "nss-scheduler/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")[:500]

posts = json.load(open(os.path.join(HERE, "posts.json")))
st, cats = api("GET", "/wp/v2/categories", params={"search": "Tips", "per_page": 20})
cat = next((c["id"] for c in cats if c["name"].lower().startswith("tips")), None) if st == 200 else None
print("category Tips and Guides id:", cat)

log = []
for p in posts:
    st, ex = api("GET", "/wp/v2/posts", params={"slug": p["slug"], "status": "publish,future,draft,pending,private", "context": "edit"})
    if st == 200 and ex:
        print("SKIP exists:", p["slug"], ex[0]["id"], ex[0]["status"]); log.append({"slug": p["slug"], "skipped": ex[0]["id"]}); continue
    # 10:00 IST = 04:30 UTC
    date_gmt = f"{p['date']}T04:30:00"
    payload = {"title": p["title"], "slug": p["slug"], "content": p["content"], "status": "future",
               "date_gmt": date_gmt}
    if cat: payload["categories"] = [cat]
    if DRY:
        print("DRY would create:", p["slug"], date_gmt); continue
    st, r = api("POST", "/wp/v2/posts", payload)
    if st not in (200, 201):
        print("FAIL create", p["slug"], st, r); log.append({"slug": p["slug"], "error": str(r)}); continue
    pid = r["id"]
    st2, r2 = api("POST", "/rankmath/v1/updateMeta", {"objectType": "post", "objectID": pid, "meta": {
        "rank_math_title": p["seo_title"], "rank_math_description": p["meta"], "rank_math_focus_keyword": p["focus_keyword"]}})
    print("OK", pid, r["status"], r["date"], p["slug"], "| rankmath", st2)
    log.append({"slug": p["slug"], "id": pid, "status": r["status"], "date": r["date"], "link": r.get("link"), "rankmath": st2})

json.dump(log, open(os.path.join(HERE, "schedule-log.json"), "w"), indent=1)
