import datetime, os
# Day number of the reel. REEL_DAY overrides it (used for batch runs); otherwise one new reel per day.
d = os.environ.get("REEL_DAY")
if d:
    print(int(d))
else:
    # The slot normally comes from the schedule entry, passed in as REEL_SLOT, so a run
    # that GitHub delays by hours still posts the slot it was scheduled for. Falling back
    # to the clock only happens for runs started by hand without a slot.
    slot = os.environ.get("REEL_SLOT", "").strip()
    if slot:
        slot = int(slot)
    else:
        now = datetime.datetime.utcnow()
        slot = 0 if now.hour < 8 else (1 if now.hour < 15 else 2)
    print((datetime.datetime.utcnow().date() - datetime.date(2026, 12, 4)).days * 3 + slot)
