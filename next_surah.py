import datetime, os
# Day number of the reel. REEL_DAY overrides it (used for batch runs); otherwise one new reel per day.
d = os.environ.get("REEL_DAY")
if d: print(int(d))
else:
    now=datetime.datetime.utcnow()
    slot=0 if now.hour<8 else (1 if now.hour<15 else 2)   # 03:05, 10:05, 17:05 UTC runs
    print((now.date()-datetime.date(2026,12,4)).days*3+slot)
