# KPI Dashboard + AI Assistant (Task 2)

A copy of the KPI dashboard (Task 1) plus an AI chat assistant (Google Gemini).

- Sidebar filter **Region** (All, North, South, East, West) – changes everything on the page, also the numbers the AI gets
- KPIs for yesterday: total revenue, number of orders, average order value
- Line chart: daily revenue over the last 30 days
- Bar chart: revenue by product category
- AI assistant: answers questions like "What was revenue in the previous week?" or
  "Show revenue by region for the last 30 days."

**How the AI works:** pandas calculates the revenue for yesterday, the last 7 days,
the last 30 days, the previous calendar week and all 90 days (each also by category
and by region). These numbers are put into the system prompt as text. Gemini only
formulates the answer and is told to use only these numbers.

## Files

| File | Purpose |
|---|---|
| `app.py` | The Streamlit dashboard + chat |
| `sales.csv` | Dummy sales data (727 orders, 90 days) |
| `generate_data.py` | Script that created `sales.csv` (only needed once) |
| `requirements.txt` | Python packages the app needs |
| `.gitignore` | Makes sure the secrets file is never uploaded to GitHub |

## Run locally

1. Install the packages:
   ```
   pip install -r requirements.txt
   ```
2. Get a Gemini API key at https://aistudio.google.com/apikey
3. Create the file `.streamlit/secrets.toml` with this line:
   ```
   GEMINI_API_KEY = "your-key-here"
   ```
4. Start the app:
   ```
   streamlit run app.py
   ```
