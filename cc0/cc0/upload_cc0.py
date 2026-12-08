"""Upload cc0/reel_day*.mp4 with the CC0 description from meta_day*.json. Secrets from env, never printed.
Usage: python3 upload_cc0.py PRIVACY   (private | unlisted | public)

Per-day guard: before uploading, read the channel's own uploads and refuse if a video is
already published on the target Cairo day (GUARD_DATE=YYYY-MM-DD overrides, default today).
The cron and a manual dispatch both run this script, so the guard covers every trigger and
a day can never produce two public reels."""
import datetime, glob, json, os, re, sys, urllib.parse, urllib.request, urllib.error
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
CAIRO = datetime.timezone(datetime.timedelta(hours=2))
def cairo_day(iso):
    utc = datetime.datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    return utc.astimezone(CAIRO).date()
want_in = os.environ.get("GUARD_DATE", "").strip()
want = datetime.date.fromisoformat(want_in) if want_in else datetime.datetime.now(CAIRO).date()
def get_json(url):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + tok})
    return json.load(urllib.request.urlopen(req, timeout=60))
try:
    chan = get_json("https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true")
    uploads = chan["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    items = get_json("https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=20&playlistId=" + uploads)["items"]
except Exception as e:
    print("guard: could not read the channel (%s) - refusing to upload" % e)
    sys.exit(2)
for it in items:
    ts = it["contentDetails"].get("videoPublishedAt")
    if ts and cairo_day(ts) == want:
        print("guard: %s already has a reel (%s, %s) - nothing uploaded" % (want, ts, it["contentDetails"]["videoId"]))
        sys.exit(0)
print("guard: %s has no reel yet - continuing" % want)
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
