"""Upload cc0/reel_day*.mp4 with the CC0 description from meta_day*.json. Secrets from env, never printed.
Usage: python3 upload_cc0.py PRIVACY   (private | unlisted | public)"""
import glob, json, os, re, sys, urllib.parse, urllib.request, urllib.error
privacy = sys.argv[1] if len(sys.argv) > 1 else "private"
assert privacy in ("private", "unlisted", "public")
for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
    if not os.environ.get(k):
        sys.exit("missing secret " + k)
def post(url, data, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST")
    try:
        return urllib.request.urlopen(req, timeout=120)
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read()[:300].decode("utf8", "replace")); raise
body = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
tok = json.load(post("https://oauth2.googleapis.com/token", body))["access_token"]
here = os.path.dirname(os.path.abspath(__file__))
for f in sorted(glob.glob(os.path.join(here, "reel_day*.mp4"))):
    day = re.search(r"reel_day(-?\d+)", f).group(1)
    meta = json.load(open(os.path.join(here, "meta_day%s.json" % day)))
    snippet = {"title": meta["title"][:100], "description": meta["description"], "tags": meta["tags"], "categoryId": "22"}
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}
    data = open(f, "rb").read()
    init = post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        json.dumps({"snippet": snippet, "status": status}).encode(),
        {"Authorization": "Bearer " + tok, "Content-Type": "application/json; charset=UTF-8",
         "X-Upload-Content-Length": str(len(data)), "X-Upload-Content-Type": "video/mp4"})
    req = urllib.request.Request(init.headers["Location"], data=data, headers={"Content-Type": "video/mp4"}, method="PUT")
    res = json.load(urllib.request.urlopen(req, timeout=600))
    print("uploaded day %s -> https://www.youtube.com/watch?v=%s status=%s" % (day, res["id"], res["status"]["privacyStatus"]))
