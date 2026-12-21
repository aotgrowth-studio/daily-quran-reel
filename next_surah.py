import datetime, json, os, sys

# The rotation and its length live together, in one place. A chapter is added here only after
# its verse boundaries are verified in cc0/cc0/cc0_reel.py, and the modulo follows the list,
# so the workflow can never disagree with the pool it is choosing from.
ROT = [67, 106, 108, 112, 113, 114]

# Day number of the reel. REEL_DAY overrides it (used for batch runs); otherwise one new reel per day.
d = os.environ.get("REEL_DAY")
if d:
    day = int(d)
else:
    # The slot must come from the schedule entry that fired the run, not from the clock,
    # so a run GitHub delays by hours still posts the slot it was scheduled for instead of
    # repeating the next one. GitHub puts the event payload on disk for every run, and for
    # a scheduled run it carries the cron expression that triggered it.
    CRONS = {"10 8 * * *": 0, "5 10 * * *": 1, "5 17 * * *": 2}
    slot = None
    path = os.environ.get("GITHUB_EVENT_PATH")
    if path and os.path.exists(path):
        try:
            with open(path) as fh:
                sched = json.load(fh).get("schedule")
            if sched in CRONS:
                slot = CRONS[sched]
        except Exception:
            slot = None
    if slot is None:
        env_slot = os.environ.get("REEL_SLOT", "").strip()
        if env_slot:
            slot = int(env_slot)
    if slot is None:
        now = datetime.datetime.utcnow()
        slot = 0 if now.hour < 9 else (1 if now.hour < 15 else 2)
    day = (datetime.datetime.utcnow().date() - datetime.date(2026, 12, 4)).days * 3 + slot

print(ROT[day % len(ROT)] if "--chapter" in sys.argv else day)
