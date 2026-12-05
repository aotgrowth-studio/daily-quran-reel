"""Upload reel_day*.mp4 to YouTube using a stored OAuth refresh token (stdlib only).
Secrets come from env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. Nothing secret is ever printed.
Usage: python3 upload.py PRIVACY   (private | unlisted | public)
"""
import glob, json, os, re, subprocess, sys, urllib.parse, urllib.request, urllib.error

privacy = sys.argv[1] if len(sys.argv) > 1 else "private"
assert privacy in ("private", "unlisted", "public")
for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
    if not os.environ.get(k):
        print("missing secret", k, "- skipping upload"); sys.exit(0)

def post(url, data, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST")
    try:
        return urllib.request.urlopen(req, timeout=120)
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read()[:300].decode("utf8", "replace")); raise

def token():
    body = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    return json.load(post("https://oauth2.googleapis.com/token", body))["access_token"]

def duration(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

tok = token()
files = sorted(glob.glob("reel_day*.mp4"))
print("reels to upload:", files, "privacy:", privacy)
for f in files:
    day = re.search(r"reel_day(-?\d+)", f).group(1)
    meta = json.load(open(f"meta_day{day}.json"))
    dur = duration(f)
    desc = (meta["title"] + "\n\nRecitation by " + os.environ.get("RECITER_NAME", "Mishary Alafasy") + " with English translation (Saheeh International).\n"
            "Text and audio: AlQuran.cloud\n\n#Quran #Recitation #Shorts")
    suffix = os.environ.get("TITLE_SUFFIX", "")
    body = {"snippet": {"title": (meta["title"] + suffix)[:100], "description": desc, "tags": meta["tags"], "categoryId": "22"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}}
    data = open(f, "rb").read()
    init = post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        json.dumps(body).encode(), {"Authorization": "Bearer " + tok, "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Length": str(len(data)), "X-Upload-Content-Type": "video/mp4"})
    loc = init.headers["Location"]
    req = urllib.request.Request(loc, data=data, headers={"Content-Type": "video/mp4"}, method="PUT")
    res = json.load(urllib.request.urlopen(req, timeout=600))
    print(f"uploaded day {day} ({dur:.0f}s) -> https://www.youtube.com/watch?v={res['id']} status={res['status']['privacyStatus']}")

