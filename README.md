🏨 LLM-Based Hotel Booking Assistant

A website chat assistant that turns free-text travel preferences (city, budget, dates) into a guided booking conversation. It extracts what the user has already said, asks only for what is missing, validates it, searches a hotel dataset, and confirms the booking.

Built during my internship at the National Institute of Technology, Warangal (May – July 2026).

✨ Features
Natural-language slot filling: "Hotel in Goa under 6000 from 2027-03-10 to 2027-03-12" is understood in one message, or step by step over several.
LLM extraction with offline fallback: uses the Anthropic API when ANTHROPIC_API_KEY is set, and a regex-based extractor otherwise, so the project runs without any key.
Input validation: rejects past dates and check-outs that are not after check-in, then re-asks.
Smart search: filters by city and nightly budget, ranks by rating, and shows the top 3 with the total cost for the stay.
Booking confirmation: reply book 1, book 2 or book 3 to get a booking reference.
Web chat UI: a lightweight single-page interface served by the same app.
Built-in evaluation: eval.py runs scripted booking scenarios and reports accuracy.
💬 Example conversation
Bot:  Hi! Tell me where, when and your budget.
You:  I need a hotel in Goa under 6000
Bot:  What's your check-in date? (YYYY-MM-DD)
You:  2027-03-10
Bot:  And your check-out date? (YYYY-MM-DD)
You:  2027-03-12
Bot:  Top options:
      1. Panjim Heritage - ₹5,800/night, rating 4.4 (₹11,600 for 2 nights)
      2. Palolem Huts - ₹3,200/night, rating 4.0 (₹6,400 for 2 nights)
      Reply 'book 1' (or 2, 3) to confirm.
You:  book 1
Bot:  Booked Panjim Heritage. Reference: 3F9A1C2B. Anything else?
🧠 How it works
User message
     │
     ▼
 extract()  ── LLM (Anthropic API) ──► JSON {city, budget, dates}
     │            └─ no API key? ──► regex fallback
     ▼
 Session state (slots remembered per session_id)
     │
     ├─ invalid date?   ──► ask again
     ├─ missing slot?   ──► ask for it
     ▼
 Search hotels.json → filter by city + budget → rank by rating → top 3
     │
     ▼
 "book N" → booking reference
🧰 Tech stack
Layer	Tools
Backend	Python, FastAPI, Uvicorn, Pydantic
LLM	Anthropic API (default model claude-sonnet-5-5, override with MODEL)
Frontend	HTML, CSS and vanilla JavaScript
Data	JSON hotel dataset (data/hotels.json)
📁 Project structure
hotel-booking-assistant/
├── app.py              # FastAPI app, conversation logic, slot extraction
├── llm.py              # Thin Anthropic API wrapper (returns None without a key)
├── eval.py             # Scenario-based accuracy evaluation
├── data/hotels.json    # Sample hotel data (replace with real data)
├── static/index.html   # Chat UI
└── requirements.txt
🚀 Getting started

Prerequisite: Python 3.10 or newer.

bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) enable LLM-based extraction
set ANTHROPIC_API_KEY=your-key            # Windows CMD
# $env:ANTHROPIC_API_KEY="your-key"       # Windows PowerShell
# export ANTHROPIC_API_KEY=your-key       # macOS / Linux

# 4. Run
uvicorn app:app --reload

Open http://localhost:8000 for the chat UI, or http://localhost:8000/docs for the interactive API docs.

Configuration
Variable	Required	Description
ANTHROPIC_API_KEY	No	Enables LLM slot extraction. Without it, the regex fallback is used.
MODEL	No	Overrides the default Anthropic model.
🔌 API

POST /chat

json
{ "session_id": "abc123", "message": "Hotel in Goa under 6000" }

Response:

json
{ "reply": "What's your check-in date? (YYYY-MM-DD)", "escalated": false }

Each session_id keeps its own conversation state.

📊 Evaluation
bash
python eval.py

This runs scripted scenarios (single-message searches across every city and several budgets, multi-step slot filling, invalid dates, reversed dates, and a full booking) and prints the pass rate.

The bundled scenarios are a small starter set. To measure real performance, extend SCENARIOS in eval.py to ~100 realistic conversations and run a pilot with real users. Report only numbers you have measured yourself.

🛣️ Roadmap
Natural date parsing ("next Friday for 2 nights")
Guest count, room type and amenity preferences
Real hotel inventory and pricing via an API
Persistent sessions in a database instead of in-memory storage
Payment and email confirmation
⚠️ Limitations
Hotel data is a small fictional sample.
Sessions are stored in memory and reset when the server restarts.
The regex fallback only understands YYYY-MM-DD dates and a fixed set of budget phrases. The LLM path handles looser input.
Bookings are simulated, with no real reservation system behind them.
📄 License

MIT. Free to use and modify.