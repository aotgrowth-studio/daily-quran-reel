"""Upload cc0/reel_day*.mp4 with the CC0 description from meta_day*.json. Secrets from env, never printed.
Usage: python3 upload_cc0.py PRIVACY   (private | unlisted | public)

Per-day guard: before uploading, read the channel's public feed and refuse if a reel is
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
from zoneinfo import ZoneInfo
CAIRO = ZoneInfo("Africa/Cairo")
CHANNEL = "UCXrtGFRfcGOLNnx3UyV6YSA"
def cairo_day(iso):
    dt = datetime.datetime.fromisoformat(iso.strip().replace("Z", "+00:00"))
    return dt.astimezone(CAIRO).date()
want_in = os.environ.get("GUARD_DATE", "").strip()
want = datetime.date.fromisoformat(want_in) if want_in else datetime.datetime.now(CAIRO).date()
here = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(here, "published.txt")
# The feed guard below reads the public RSS feed, which lags a new upload by minutes, so two runs
# close together can both think the day is empty. This file is this pipeline's own record: the run
# that uploads writes the day here and commits it, so a later run sees that day even before YouTube
# shows the video anywhere.
record = {}
if os.path.exists(STATE):
    for line in open(STATE):
        bits = line.split()
        if len(bits) >= 2:
            record[bits[0]] = bits[1]
if str(want) in record:
    print("guard: %s is already recorded in published.txt (%s) - nothing uploaded" % (want, record[str(want)]))
    sys.exit(0)
try:
    feed = urllib.request.urlopen("https://www.youtube.com/feeds/videos.xml?channel_id=" + CHANNEL, timeout=60).read().decode("utf8", "replace")
except Exception as e:
    print("guard: could not read the channel feed (%s) - refusing to upload" % e)
    sys.exit(2)
for m in re.finditer(r"<entry>(.*?)</entry>", feed, re.S):
    e = m.group(1)
    ts = re.search(r"<published>([^<]+)</published>", e)
    vid = re.search(r"<yt:videoId>([^<]+)</yt:videoId>", e)
    if ts and cairo_day(ts.group(1)) == want:
        print("guard: %s already has a reel (%s, %s) - nothing uploaded" % (want, ts.group(1).strip(), vid.group(1) if vid else "?"))
        sys.exit(0)
print("guard: %s has no reel yet - continuing" % want)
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
    with open(STATE, "a") as fh:
        fh.write("%s %s\n" % (want, res["id"]))
    print("recorded %s %s in published.txt" % (want, res["id"]))
