# Fitfuel

A personalized workout and diet planner powered by Google Gemini AI.

Built with Python and Streamlit.

---

## Features

- **Workout Plan** — personalized weekly schedule with exercises, sets, reps, and a 4-week progression plan
- **Meal Plan** — 7-day culturally appropriate meal plan with macros and grocery list
- **Wellness Guide** — sleep, hydration, stress, and recovery tips
- **Quick Plan** — get a full plan in under 60 seconds with 4 questions
- **Snap & Analyze** — upload a meal photo and get calorie/macro estimates
- **Plan Chat** — ask follow-up questions about your plan
- **Progress Check-in** — log your week and get an adapted plan for next week
- **Ingredient Swap** — type what's in your kitchen, get meals built around it

---

## Setup

**1. Clone the repo**
```bash
git clone https://github.com/pgdev94/fitfuel.git
cd fitfuel
```

**2. Create and activate a virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Add your Gemini API key**
```bash
# Windows PowerShell
$env:GEMINI_API_KEY="AIza..."

# Mac / Linux
export GEMINI_API_KEY="AIza..."
```

**5. Run the app**
```bash
streamlit run app_v2_gemini.py
```

---

## Deployment

Deployed on [Streamlit Community Cloud](https://share.streamlit.io).

Add `GEMINI_API_KEY` under **Advanced settings → Secrets** before deploying.

---

## Tech Stack

- [Streamlit](https://streamlit.io)
- [Google Gemini API](https://ai.google.dev) — `gemini-2.5-flash-lite`
- Python 3.11+
