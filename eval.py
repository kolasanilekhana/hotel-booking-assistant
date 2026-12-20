"""Scenario evaluation. Extend SCENARIOS to 100 for a stronger measurement."""
import datetime as dt, app
FUT = (dt.date.today() + dt.timedelta(days=60)).isoformat()
FUT2 = (dt.date.today() + dt.timedelta(days=62)).isoformat()
S = []
for c in app.CITIES:
    for b in (2000, 3500, 6000, 12000):
        exp = [h for h in app.HOTELS if h["city"] == c and h["price"] <= b]
        S.append(([f"I need a hotel in {c} under {b} from {FUT} to {FUT2}"],
                  (lambda rep, e=exp: all(h["name"] in rep for h in sorted(e, key=lambda x: -x["rating"])[:3]) if e else "No hotels" in rep)))
S += [(["Hello", "goa", "5000", FUT, FUT2], lambda rep: "Top options" in rep),
      (["hotel in goa", "6000", "2020-01-01"], lambda rep: "future date" in rep),
      ([f"goa under 5000 {FUT2} {FUT}"], lambda rep: "after check-in" in rep),
      (["mumbai under 8000", FUT, FUT2, "book 1"], lambda rep: "Booked" in rep)]
ok = 0
for i, (msgs, check) in enumerate(S):
    rep = ""
    for m in msgs: rep = app.handle(f"e{i}", m)["reply"]
    good = bool(check(rep)); ok += good
    if not good: print("FAIL", msgs, "->", rep[:80])
print(f"{ok}/{len(S)} scenarios passed = {100*ok/len(S):.1f}% accuracy")
