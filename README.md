<div align="center">

# Hotel Booking Assistant

**An LLM-powered chat assistant that turns budget, location and date preferences into a guided booking conversation.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Anthropic](https://img.shields.io/badge/LLM-Anthropic%20API-D97757)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

## Overview

The assistant extracts what the user has already said, asks only for what is missing, validates it, searches a hotel dataset and confirms the booking. It was built during my internship at the National Institute of Technology, Warangal (May to July 2026).
## Features

| Feature | Description |
|---|---|
| Natural-language slot filling | "Hotel in Goa under 6000 from 2027-03-10 to 2027-03-12" works in one message, or step by step. |
| LLM extraction with fallback | Uses the Anthropic API when `ANTHROPIC_API_KEY` is set, otherwise a regex extractor, so it runs offline. |
| Input validation | Rejects past dates and check-outs that are not after check-in, then re-asks. |
| Smart search | Filters by city and nightly budget, ranks by rating, shows the top 3 with total stay cost. |
| Booking confirmation | Reply `book 1`, `book 2` or `book 3` to get a booking reference. |
| Web chat UI | Lightweight single-page interface served by the same app. |
| Built-in evaluation | `eval.py` runs scripted scenarios and reports accuracy. |

## Conversation flow

```mermaid
flowchart TD
    A(["User message"]) --> B{"API key set?"}
    B -- Yes --> C["LLM extraction<br/>Anthropic API"]
    B -- No --> D["Regex fallback"]
    C --> E["Update session slots<br/>city, budget, dates"]
    D --> E
    E --> F{"Dates valid?"}
    F -- No --> G["Ask for a valid date"]
    F -- Yes --> H{"All slots filled?"}
    H -- No --> I["Ask for the missing detail"]
    H -- Yes --> J["Search hotels.json<br/>filter by city and budget<br/>rank by rating"]
    J --> K{"Results found?"}
    K -- No --> L["Suggest a higher budget"]
    K -- Yes --> M["Show top 3 hotels"]
    M --> N{"User says book N?"}
    N -- Yes --> O(["Booking reference"])
    N -- No --> A
    G --> A
    I --> A
    L --> A
```

## System architecture

```mermaid
flowchart LR
    U["User"] --> UI["Chat UI<br/>HTML, CSS, JS"]
    UI -->|"POST /chat"| API["FastAPI<br/>app.py"]
    API --> S[("In-memory<br/>sessions")]
    API --> L["llm.py"]
    L -->|"optional"| A["Anthropic API"]
    API --> D[("data/hotels.json")]
```

## Example request flow

```mermaid
sequenceDiagram
    actor U as User
    participant UI as Chat UI
    participant API as FastAPI
    participant LLM as Anthropic API
    participant DB as hotels.json

    U->>UI: Hotel in Goa under 6000
    UI->>API: POST /chat
    API->>LLM: Extract city, budget, dates
    LLM-->>API: city=goa, budget=6000
    API-->>UI: What is your check-in date?
    U->>UI: 2027-03-10 to 2027-03-12
    UI->>API: POST /chat
    API->>DB: Filter by city and budget
    DB-->>API: Matching hotels
    API-->>UI: Top 3 options with total cost
    U->>UI: book 1
    API-->>UI: Booked. Reference 3F9A1C2B
```

### Sample chat

```text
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
```

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| LLM | Anthropic API (default model `claude-sonnet-5-5`, override with `MODEL`) |
| Frontend | HTML, CSS, vanilla JavaScript |
| Data | JSON hotel dataset |

## Project structure

```text
hotel-booking-assistant/
├── app.py              # FastAPI app, conversation logic, slot extraction
├── llm.py              # Thin Anthropic API wrapper (returns None without a key)
├── eval.py             # Scenario-based accuracy evaluation
├── data/
│   └── hotels.json     # Sample hotel data (replace with real data)
├── static/
│   └── index.html      # Chat UI
└── requirements.txt
```

## Getting started

**Prerequisite:** Python 3.10 or newer.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) enable LLM-based extraction
$env:ANTHROPIC_API_KEY="your-key"     # Windows PowerShell
# export ANTHROPIC_API_KEY=your-key   # macOS / Linux

# 4. Run
uvicorn app:app --reload
```

Open <http://localhost:8000> for the chat UI, or <http://localhost:8000/docs> for the API docs.

### Configuration

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | No | Enables LLM slot extraction. Without it, the regex fallback is used. |
| `MODEL` | No | Overrides the default Anthropic model. |

## API

**`POST /chat`**

```json
{ "session_id": "abc123", "message": "Hotel in Goa under 6000" }
```

Response:

```json
{ "reply": "What's your check-in date? (YYYY-MM-DD)", "escalated": false }
```

Each `session_id` keeps its own conversation state.

## Evaluation

```bash
python eval.py
```

Runs scripted scenarios (searches across every city and several budgets, multi-step slot filling, invalid dates, reversed dates and a full booking) and prints the pass rate.

> The bundled scenarios are a small starter set. For a real measurement, extend `SCENARIOS` in `eval.py` to about 100 realistic conversations and run a pilot with real users. Report only numbers you have measured yourself.

## Roadmap

- [ ] Natural date parsing ("next Friday for 2 nights")
- [ ] Guest count, room type and amenity preferences
- [ ] Real hotel inventory and pricing through an API
- [ ] Persistent sessions in a database
- [ ] Payment and email confirmation

## Limitations

- Hotel data is a small fictional sample.
- Sessions live in memory and reset when the server restarts.
- The regex fallback understands only `YYYY-MM-DD` dates and a fixed set of budget phrases. The LLM path handles looser input.
- Bookings are simulated, with no real reservation system behind them.

## License

MIT