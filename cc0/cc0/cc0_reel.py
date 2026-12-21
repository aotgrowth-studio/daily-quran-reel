"""Render a Quran reel from CC0 recitation audio (Aaqib Azeez, Wikimedia Commons).

Only surahs listed in CC0 are renderable. A surah goes into that table only after
its verse boundaries have been checked against the verse text, so nothing is ever
cut mid-verse. Licence details and the per-file record: cc0/LICENSE-RECORD.md.
Only CC0 files are used; CC BY-SA files are excluded.

A chapter whose file is longer than one reel can use carries a verse range instead of being
renderable whole: cuts still list every verse of the chapter, and range says which contiguous
verses to render. The range is part of the licence-checked spec, so a run cannot pick another.

Usage: python3 cc0_reel.py CHAPTER [DAY]
"""
import json, os, subprocess, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import skies

HERE = os.path.dirname(os.path.abspath(__file__))
RECITER = "Aaqib Azeez"
PAD = 0.8
W, H = 1080, 1920
ARF = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"
DJF = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# verse boundaries in the source mp3, seconds, from silencedetect on the pause runs.
# Verse 1 starts at the basmala, which the reciter performs before the verse.
CC0 = {
    67: dict(
        name="Al-Mulk",
        audio="https://upload.wikimedia.org/wikipedia/commons/6/6e/Chapter_67%2C_Al-Mulk_%28Murattal%29_-_Recitation_of_the_Holy_Qur%27an.mp3",
        page="https://commons.wikimedia.org/wiki/File:Chapter_67,_Al-Mulk_(Murattal)_-_Recitation_of_the_Holy_Qur%27an.mp3",
        licence="CC0",
        checked="2026-12-21",
        sha256="4db3f277ecf0c78f99ce215cdfafa20ce5341a47a5515c98a11ea9a6f2493b5b",
        note="30 verses, 500.51s, too long for one reel, so only a verse range renders. Verse boundaries from silencedetect on the pause runs plus a fit to Mishary Alafasy verse timings (r=0.953, every verse within 0.79-1.13 of its reference length); verse 1 starts at the basmala. Contiguous ranges inside 45-58s: 1-3 51.9s, 11-14 46.8s, 12-15 53.8s, 21-23 53.8s, 28-30 52.3s.",
        cuts=[
              (0.00, 15.40), (16.74, 30.43), (31.52, 51.90), (52.97, 64.76), (67.31, 88.81),
              (90.11, 101.16), (102.10, 112.46), (115.08, 134.48), (136.30, 160.35), (163.19, 176.16),
              (179.05, 187.55), (189.23, 203.85), (206.29, 218.30), (219.19, 225.89), (227.29, 243.04),
              (244.36, 258.44), (259.87, 277.30), (278.19, 287.60), (290.20, 315.09), (316.59, 336.29),
              (337.13, 351.79), (352.29, 371.21), (373.80, 390.97), (391.78, 399.48), (400.21, 409.28),
              (410.07, 423.12), (425.88, 444.40), (445.70, 461.65), (462.64, 478.35), (479.65, 497.98),
              ],
        range=(1, 3),
    ),
    114: dict(
        name="Al-Nas",
        audio="https://upload.wikimedia.org/wikipedia/commons/a/a4/Chapter_114%2C_Al-Nas_%28Murattal%29_-_Recitation_of_the_Holy_Qur%27an.mp3",
        page="https://commons.wikimedia.org/wiki/File:Chapter_114,_Al-Nas_(Murattal)_-_Recitation_of_the_Holy_Qur%27an.mp3",
        licence="CC0",
        checked="2026-12-06",
        sha256="176441a835915036e7b517f723d49d2954a86cfd8bfd12d6172c77edcc85405e",
        note="verses 2-6 duration correlation 0.992 against Mishary Alafasy verse timings",
        cuts=[(0.0, 12.07), (12.80, 16.53), (17.04, 20.90),
              (21.54, 28.10), (29.37, 36.18), (37.19, 43.81)],
    ),
    106: dict(
        name="Quraysh",
        audio="https://upload.wikimedia.org/wikipedia/commons/b/ba/Chapter_106%2C_Quraysh_%28Murattal%29_-_Recitation_of_the_Holy_Qur%27an.mp3",
        page="https://commons.wikimedia.org/wiki/File:Chapter_106,_Quraysh_(Murattal)_-_Recitation_of_the_Holy_Qur%27an.mp3",
        licence="CC0",
        checked="2026-12-06",
        sha256="d19956267c917110703c107e38eea112d3c9d678e3452d38a86c2b91094b0ee8",
        note="every gap between cuts is a real silence of 0.4s or more; verse lengths match Alafasy timings",
        cuts=[(0.75, 10.78), (12.39, 19.58), (21.64, 26.48), (27.9, 38.17)],
    ),
    108: dict(
        name="Al-Kawthar",
        audio="https://upload.wikimedia.org/wikipedia/commons/9/91/Chapter_108%2C_Al-Kawthar_%28Murattal%29_-_Recitation_of_the_Holy_Qur%27an.mp3",
        page="https://commons.wikimedia.org/wiki/File:Chapter_108,_Al-Kawthar_(Murattal)_-_Recitation_of_the_Holy_Qur%27an.mp3",
        licence="CC0",
        checked="2026-12-06",
        sha256="b973e5a7e4c582c95436187d99ea5bf315ef5c820a6d3114b81ab145519a86bb",
        note="every gap between cuts is a real silence of 0.4s or more; verse lengths match Alafasy timings",
        cuts=[(0.34, 7.45), (8.37, 15.62), (16.03, 26.64)],
    ),
    112: dict(
        name="Al-Ikhlas",
        audio="https://upload.wikimedia.org/wikipedia/commons/2/20/Chapter_112%2C_Al-Ikhlas_%28Murattal%29_-_Recitation_of_the_Holy_Qur%27an.mp3",
        page="https://commons.wikimedia.org/wiki/File:Chapter_112,_Al-Ikhlas_(Murattal)_-_Recitation_of_the_Holy_Qur%27an.mp3",
        licence="CC0",
        checked="2026-12-06",
        sha256="9ad15357702fd585cfc9a4cb082c65a7d3930ff34ed1c720f14447a0fc60d361",
        note="every gap between cuts is a real silence of 0.4s or more; verse lengths match Alafasy timings",
        cuts=[(1.0, 11.13), (11.99, 14.75), (15.6, 19.2), (19.96, 25.44)],
    ),
    113: dict(
        name="Al-Falaq",
        audio="https://upload.wikimedia.org/wikipedia/commons/b/b4/Chapter_113%2C_Al-Falaq_%28Murattal%29_-_Recitation_of_the_Holy_Qur%27an.mp3",
        page="https://commons.wikimedia.org/wiki/File:Chapter_113,_Al-Falaq_(Murattal)_-_Recitation_of_the_Holy_Qur%27an.mp3",
        licence="CC0",
        checked="2026-12-06",
        sha256="2e01e8048cca4ff3a7419331e119241d15565e1e5a531fab85bd53d7283afcc9",
        note="every gap between cuts is a real silence of 0.4s or more; verse lengths match Alafasy timings",
        cuts=[(0.39, 12.14), (12.94, 17.05), (17.8, 23.8), (24.48, 31.07), (31.98, 37.91)],
    ),
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "quran-reel/1.0"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def wrap(d, text, font, maxw, **kw):
    lines, cur = [], ""
    for word in text.split(" "):
        cand = (cur + " " + word).strip()
        if d.textlength(cand, font=font, **kw) <= maxw:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def dunes_clean(w, h, seed):
    """skies.dunes without the hanging lanterns, which drift over the surah name."""
    import random, math
    random.seed(seed)
    img = skies.grad(w, h, [(0, (20, 52, 88)), (0.5, (48, 88, 120)),
                            (0.8, (112, 100, 128)), (1, (158, 108, 112))])
    skies.clouds(img, 8, 300, 1000, (255, 230, 200, 30), seed)
    d = ImageDraw.Draw(img)
    for _ in range(140):
        x, y, r = random.randint(0, w), random.randint(0, 340), random.choice([1, 2, 2, 3])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 248, 225))
    for _ in range(16):
        skies.sparkle(d, random.randint(0, w), random.randint(40, 300),
                      random.randint(9, 15), (255, 248, 215))
    cols = [(150, 104, 112), (122, 84, 100), (88, 62, 84)]
    bases = [1720, 1790, 1860]
    for k in range(3):
        ph = random.random() * 6
        pts = [(0, h)]
        for x in range(0, w + 20, 20):
            pts.append((x, int(bases[k] + 60 * math.sin(x / (380 - k * 50) + ph)
                               + 25 * math.sin(x / 140 + ph))))
        pts.append((w, h))
        d.polygon(pts, fill=cols[k])
    for px in (320, 1000, 1700):
        py = 1880
        d.line((px, py, px + 14, py - 130), fill=(60, 44, 60), width=9)
        for ang in (-150, -110, -70, -30):
            ex = px + 14 + 90 * math.cos(math.radians(ang))
            ey = py - 130 + 60 * math.sin(math.radians(ang))
            d.line((px + 14, py - 130, ex, ey), fill=(52, 74, 84), width=10)
    return img


SKIES = [("day", skies.day, "light"), ("night", skies.night, "dark"),
         ("sunrise", skies.hills, "light"), ("dunes", dunes_clean, "dark")]


def title_scrim(im, tone):
    """Soft band behind the title so the panning sky can never wash out the name.

    The sky is twice the frame width and pans across it, so the band has to span the whole
    sky: drawn at frame width it leaves a hard edge that slides through the title."""
    band = Image.new("RGBA", (im.width, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    col = (0, 0, 0) if tone == "dark" else (255, 255, 255)
    peak = 120 if tone == "dark" else 155
    for i in range(300):
        a = int(peak * (1 - i / 300.0) ** 1.5)
        bd.line((0, 60 + i, im.width, 60 + i), fill=col + (a,))
    im.alpha_composite(band.filter(ImageFilter.GaussianBlur(6)))


def render(ch, day):
    if ch not in CC0:
        sys.exit("chapter %d has no verified verse boundaries; refusing to render" % ch)
    spec = CC0[ch]
    style = day % len(SKIES)
    sname, skyfn, tone = SKIES[style]

    ar = get("https://api.alquran.cloud/v1/surah/%d/quran-uthmani" % ch)["data"]
    en = get("https://api.alquran.cloud/v1/surah/%d/en.sahih" % ch)["data"]
    ayahs = ar["ayahs"]
    if len(ayahs) != len(spec["cuts"]):
        sys.exit("chapter %d: %d verses but %d cuts" % (ch, len(ayahs), len(spec["cuts"])))
    # A range renders only those verses. The cuts table still covers the whole chapter, so the
    # no-mid-verse check above stays against the chapter and the slice can only take whole verses.
    lo, hi = spec.get("range", (1, len(ayahs)))
    if not 1 <= lo <= hi <= len(ayahs):
        sys.exit("chapter %d: verse range %d-%d is outside the chapter" % (ch, lo, hi))
    ayahs = ayahs[lo - 1:hi]
    en_ayahs = en["ayahs"][lo - 1:hi]
    cuts = spec["cuts"][lo - 1:hi]

    audio = os.path.join(HERE, "cc0_audio_%d.mp3" % ch)
    if not (os.path.exists(audio) and os.path.getsize(audio) > 50000):
        req = urllib.request.Request(spec["audio"], headers={"User-Agent": "quran-reel/1.0 (CC0 audio fetch)"})
        open(audio, "wb").write(urllib.request.urlopen(req, timeout=120).read())
    import hashlib
    if hashlib.sha256(open(audio, "rb").read()).hexdigest() != spec["sha256"]:
        os.remove(audio); sys.exit("audio sha256 mismatch: not the licence-checked file")

    sky = skyfn(W * 2, H, day).convert("RGBA")
    title_scrim(sky, tone)
    sky.save(os.path.join(HERE, "sky.png"))

    if tone == "dark":
        GOLD, ARC, TRC, FOOT = (255, 214, 140), (255, 250, 238), (222, 230, 255), (190, 196, 230)
    else:
        GOLD, ARC, TRC, FOOT = (138, 98, 24), (16, 44, 84), (34, 64, 100), (80, 108, 134)

    clips = []
    for i, a in enumerate(ayahs):
        tr = en_ayahs[i]["text"].strip()
        if tr.endswith('"') and tr.count('"') % 2 == 1:
            tr = tr[:-1].rstrip()
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((W / 2, 140), "Surah %s" % ar["englishName"],
               font=ImageFont.truetype(DJF, 40), fill=GOLD, anchor="mm")
        d.text((W / 2, 232), ar["name"], font=ImageFont.truetype(ARF, 64), fill=GOLD,
               anchor="mm", direction="rtl", language="ar")
        ar_font = ImageFont.truetype(ARF, 84)
        tr_font = ImageFont.truetype(DJF, 42)
        ls, ts = 130, 62
        for sc in (1, 0.85, 0.7, 0.58, 0.48, 0.4):
            ar_font = ImageFont.truetype(ARF, int(84 * sc))
            tr_font = ImageFont.truetype(DJF, int(42 * sc))
            ls, ts = int(130 * sc), int(62 * sc)
            al = wrap(d, a["text"], ar_font, 900, direction="rtl", language="ar")
            tl = wrap(d, tr, tr_font, 900)
            if len(al) * ls + len(tl) * ts + 130 <= 1300:
                break
        tot = len(al) * ls + 130 + len(tl) * ts
        y = max(340, int(1050 - tot / 2)) + ls // 2
        for line in al:
            d.text((W / 2, y), line, font=ar_font, fill=ARC, anchor="mm",
                   direction="rtl", language="ar")
            y += ls
        y += 40
        d.line((340, y, 740, y), fill=GOLD, width=3)
        y += 60
        for line in tl:
            d.text((W / 2, y), line, font=tr_font, fill=TRC, anchor="mm")
            y += ts
        foot = ImageFont.truetype(DJF, 26)
        d.text((W / 2, 1750), "Verse %d  ·  Reciter: %s (CC0)" % (a["numberInSurah"], RECITER),
               font=foot, fill=FOOT, anchor="mm")
        d.text((W / 2, 1790), "Audio: Wikimedia Commons  ·  Text: AlQuran.cloud",
               font=foot, fill=FOOT, anchor="mm")
        im.save(os.path.join(HERE, "f%d.png" % i))

        s, e = cuts[i]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "%.3f" % s, "-to", "%.3f" % e,
                        "-i", audio, "-af", "apad=pad_dur=%s" % PAD, "-ar", "48000", "-ac", "2",
                        os.path.join(HERE, "p%d.wav" % i)], check=True)
        dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
             os.path.join(HERE, "p%d.wav" % i)]).strip())
        clips.append((i, dur))

    # Quran reels keep a 45.6s floor and a 58s cap. Repeat the whole surah when that fits,
    # then hold the last caption (silence, never a cut) for whatever is still missing.
    one = sum(d for _, d in clips)
    reps = 2 if 2 * one >= 45.6 and 2 * one <= 58.0 and one < 45.6 else 1
    clips = clips * reps
    total = sum(d for _, d in clips)
    if total < 45.6:
        extra = 45.6 - total
        hold = len(cuts)
        import shutil
        shutil.copy(os.path.join(HERE, "f%d.png" % (hold - 1)), os.path.join(HERE, "f%d.png" % hold))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                        "-t", "%.3f" % extra, os.path.join(HERE, "p%d.wav" % hold)], check=True)
        clips.append((hold, extra))
    if sum(d for _, d in clips) > 58.5:
        sys.exit("reel longer than the 58s cap")
    total = sum(d for _, d in clips)
    print("total %.2fs over %d verses" % (total, len(clips)))
    with open(os.path.join(HERE, "list.txt"), "w") as fh:
        fh.write("".join("file 'p%d.wav'\n" % i for i, _ in clips))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i",
                    os.path.join(HERE, "list.txt"), "-c", "copy",
                    os.path.join(HERE, "all.wav")], check=True)

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30",
           "-i", os.path.join(HERE, "sky.png"), "-i", os.path.join(HERE, "all.wav")]
    for i, _ in clips:
        cmd += ["-i", os.path.join(HERE, "f%d.png" % i)]
    fc = "[0:v]crop=1080:1920:x='(iw-1080)*t/%.3f':y=0,fps=30[b0];" % total
    t, prev = 0.0, "b0"
    for k, (i, d) in enumerate(clips):
        fc += "[%s][%d:v]overlay=0:0:enable='between(t,%.3f,%.3f)'[b%d];" % (prev, k + 2, t, t + d, k + 1)
        prev, t = "b%d" % (k + 1), t + d
    fc += "[%s]format=yuv420p[v]" % prev
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "1:a", "-t", "%.3f" % total,
            "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac",
            os.path.join(HERE, "reel_day%d.mp4" % day)]
    subprocess.run(cmd, check=True)

    title = "Surah %s %d-%d | Quran Recitation" % (
        ar["englishName"], ayahs[0]["numberInSurah"], ayahs[-1]["numberInSurah"])
    desc = "\n".join([
        title, "",
        "Recitation by %s (Hafs an Asim), released under CC0 (public domain dedication)." % RECITER,
        "Audio: %s" % spec["page"],
        "Arabic text and English translation (Saheeh International): AlQuran.cloud",
        "", "#Quran #Recitation #Shorts",
    ])
    json.dump({"title": title, "description": desc,
               "tags": ["quran", "recitation", "shorts", ar["englishName"]],
               "licence": spec["licence"], "licence_checked": spec["checked"],
               "audio_page": spec["page"], "audio_sha256": spec["sha256"]},
              open(os.path.join(HERE, "meta_day%d.json" % day), "w"), indent=1)
    print("wrote reel_day%d.mp4" % day)


if __name__ == "__main__":
    render(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 7)
