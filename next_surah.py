import datetime
# one surah per day, cycling 1..114 from a fixed start date
print((datetime.date.today()-datetime.date(2026,12,4)).days%114+1)
