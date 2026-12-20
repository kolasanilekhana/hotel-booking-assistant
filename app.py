import json, re, uuid, datetime as dt
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from llm import complete

HOTELS = json.loads(Path(__file__).with_name("data").joinpath("hotels.json").read_text())
CITIES = sorted({h["city"] for h in HOTELS})
QUESTIONS = {
    "city": "Which city are you travelling to? (" + ", ".join(c.title() for c in CITIES) + ")",
    "budget_per_night": "What's your budget per night in INR?",
    "check_in": "What's your check-in date? (YYYY-MM-DD)",
    "check_out": "And your check-out date? (YYYY-MM-DD)",
}
SESS = {}
app = FastAPI()

class Msg(BaseModel):
    session_id: str = "default"
    message: str

def extract(text, sl=None):
    raw = complete(f"Extract JSON with keys city (one of {CITIES}), budget_per_night (number, INR), "
                   "check_in, check_out (YYYY-MM-DD). Use null when absent. Output JSON only.", text)
    if raw:
        try:
            d = {k: v for k, v in json.loads(re.sub(r"```json|```", "", raw)).items() if v}
            if "budget_per_night" in d:
                d["budget_per_night"] = int(float(d["budget_per_night"]))
            return d
        except Exception:
            pass
    out, low = {}, text.lower()
    for c in CITIES:
        if c in low:
            out["city"] = c
    m = re.search(r"(?:under|below|budget|within|₹|rs\.?|inr)\s*(\d[\d,]*)", low)
    if m:
        out["budget_per_night"] = int(m.group(1).replace(",", ""))
    d = re.findall(r"\d{4}-\d{2}-\d{2}", text)
    if d: out["check_in" if not (sl and "check_in" in sl and "check_out" not in sl and len(d) == 1) else "check_out"] = d[0]
    if len(d) > 1: out["check_out"] = d[1]
    return out

def date(s):
    try: return dt.date.fromisoformat(str(s))
    except ValueError: return None

def r(text): return {"reply": text, "escalated": False}

def handle(sid, text):
    s = SESS.setdefault(sid, {"slots": {}, "results": []})
    m = re.match(r"\s*book\s+(\d)", text.lower())
    if m and s["results"] and 0 <= int(m.group(1)) - 1 < len(s["results"]):
        h = s["results"][int(m.group(1)) - 1]
        SESS.pop(sid)
        return r(f"Booked {h['name']}. Reference: {uuid.uuid4().hex[:8].upper()}. Anything else?")
    sl = s["slots"]
    found = extract(text, sl)
    if "budget_per_night" not in sl and "budget_per_night" not in found and re.fullmatch(r"\s*\d[\d,]*\s*", text):
        found["budget_per_night"] = int(text.replace(",", ""))
    sl.update(found)
    ci, co = date(sl.get("check_in")), date(sl.get("check_out"))
    if "check_in" in sl and (ci is None or ci < dt.date.today()):
        sl.pop("check_in"); return r("Check-in must be a valid future date (YYYY-MM-DD).")
    if "check_out" in sl and (co is None or (ci and co <= ci)):
        sl.pop("check_out"); return r("Check-out must be a valid date after check-in (YYYY-MM-DD).")
    for k, q in QUESTIONS.items():
        if k not in sl: return r(q)
    n = (co - ci).days
    res = sorted([h for h in HOTELS if h["city"] == sl["city"] and h["price"] <= sl["budget_per_night"]],
                 key=lambda h: -h["rating"])[:3]
    s["results"] = res
    if not res:
        sl.pop("budget_per_night")
        return r(f"No hotels in {sl['city'].title()} within that budget. Try a higher budget per night?")
    lines = [f"{i+1}. {h['name']} - ₹{h['price']:,}/night, rating {h['rating']} (₹{h['price']*n:,} for {n} nights)"
             for i, h in enumerate(res)]
    return r("Top options:\n" + "\n".join(lines) + "\nReply 'book 1' (or 2, 3) to confirm.")

@app.post("/chat")
def chat(m: Msg): return handle(m.session_id, m.message)

@app.get("/")
def index(): return FileResponse(Path(__file__).with_name("static").joinpath("index.html"))
