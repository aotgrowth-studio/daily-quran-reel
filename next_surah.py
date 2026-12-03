import datetime, os
# Day number of the reel. REEL_DAY overrides it (used for batch runs); otherwise one new reel per day.
d = os.environ.get("REEL_DAY")
print(int(d) if d else (datetime.date.today() - datetime.date(2026, 12, 4)).days)
