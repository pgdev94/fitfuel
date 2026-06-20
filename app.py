import streamlit as st
import google.generativeai as genai
from google.generativeai.types import content_types
import base64
import json
import re
import os
import io
from datetime import datetime
import matplotlib

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FitFuel – Workout & Diet Planner",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap');

:root {
  --accent:   #16A34A;
  --accent2:  #0891B2;
  --accent3:  #DC2626;
  --bg:       #FFFFFF;
  --surface:  #F9FAFB;
  --surface2: #F3F4F6;
  --border:   #E5E7EB;
  --text:     #111827;
  --text-dim: #6B7280;
  --radius:   12px;
  --font:     'Inter', sans-serif;
  --mono:     'Space Mono', monospace;
}

html, body, [class*="css"] {
  font-family: var(--font) !important;
}

.main .block-container { padding: 1.5rem 2rem 3rem; max-width: 1200px; }

/* ── Hero ── */
.hero {
  background: linear-gradient(135deg, #F0FDF4 0%, #ECFDF5 100%);
  border: 1px solid #BBF7D0;
  border-left: 4px solid var(--accent);
  border-radius: var(--radius);
  padding: 2rem 2.5rem;
  margin-bottom: 1.5rem;
}
.hero h1 { font-size: 2.2rem; font-weight: 700; margin: 0 0 .3rem; color: #111827; letter-spacing: -.5px; }
.hero h1 span { color: var(--accent); }
.hero p  { color: var(--text-dim); margin: 0; font-size: 1.05rem; }

/* ── Feature strip: quiet inline list, not competing with the hero ── */
.feat-strip {
  display:flex; flex-wrap:wrap; align-items:center;
  gap:.45rem .85rem;
  margin: 0 0 1.75rem;
  padding: 0 .1rem;
  font-family: var(--mono);
  font-size: .78rem;
  color: var(--text-dim);
}
.feat-strip .sep { color: var(--border); }

/* ── Stat bar: one unified card with internal dividers instead of loose chips ── */
.stat-bar {
  display:flex; flex-wrap:wrap; align-items:stretch;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: .9rem 0;
  margin-bottom: 1.75rem;
}
.stat {
  flex: 1 1 0;
  min-width: 112px;
  padding: 0 1.4rem;
  border-left: 1px solid var(--border);
  display:flex; flex-direction:column; gap:.2rem; justify-content:center;
}
.stat:first-child { border-left: none; }
.stat .k {
  font-size:.68rem; color:var(--text-dim); text-transform:uppercase;
  letter-spacing:.07em; font-family:var(--mono);
}
.stat .v { font-size:.95rem; font-weight:700; color:var(--text); line-height:1.3; }
.stat .sub { font-size:.72rem; font-weight:600; color:var(--accent); }

/* ── Section header ── */
.sec-head { display:flex; align-items:center; gap:.75rem; margin:1.8rem 0 1rem; }
.sec-head .bar { width:4px; height:1.6rem; background:var(--accent); border-radius:2px; }
.sec-head h2  { margin:0; font-size:1.3rem; font-weight:600; color:var(--text); }

/* ── Tip box ── */
.tip {
  background: #F0FDF4;
  border-left: 3px solid var(--accent);
  border-radius: 6px;
  padding: .7rem 1rem;
  margin: .8rem 0;
  font-size: .88rem;
  color: #374151;
}

/* ── Output prose ── */
.output-prose {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.6rem 2rem;
  line-height: 1.85;
  font-size: .95rem;
  color: var(--text);
}
.output-prose h2 { color: var(--accent) !important; margin-top:1.4rem; font-size:1.2rem; }
.output-prose h3 { color: var(--accent2) !important; margin-top:1.1rem; font-size:1rem; }
.output-prose strong { color: var(--accent); }
.output-prose ul, .output-prose ol { padding-left:1.4rem; }
.output-prose li { margin-bottom:.35rem; color:#374151; }
.output-prose table { width:100%; border-collapse:collapse; margin:1rem 0; }
.output-prose th { background:#F0FDF4; color:var(--accent); padding:.5rem .75rem; text-align:left; font-family:var(--mono); font-size:.82rem; border-bottom:2px solid #BBF7D0; }
.output-prose td { padding:.5rem .75rem; border-top:1px solid var(--border); color:#374151; font-size:.9rem; }
.output-prose tr:nth-child(even) td { background:var(--surface2); }

/* ── Chat bubbles ── */
.chat-wrap { display:flex; flex-direction:column; gap:.75rem; margin-bottom:1rem; }
.bubble { max-width:85%; padding:.8rem 1.1rem; border-radius:14px; font-size:.92rem; line-height:1.6; }
.bubble.user {
  align-self:flex-end;
  background: var(--accent);
  color: #fff;
  border-bottom-right-radius:4px;
  font-weight:500;
}
.bubble.ai {
  align-self:flex-start;
  background: var(--surface2);
  color: var(--text);
  border-bottom-left-radius:4px;
  border:1px solid var(--border);
}

/* ── Quick plan steps ── */
.qp-step {
  background:var(--surface2); border:1px solid var(--border);
  border-radius:10px; padding:.9rem 1.2rem; margin-bottom:.6rem;
  display:flex; align-items:center; gap:1rem;
}
.qp-num {
  background:var(--accent); color:#fff;
  width:28px; height:28px; border-radius:50%;
  display:flex; align-items:center; justify-content:center;
  font-weight:700; font-size:.85rem; flex-shrink:0;
}

/* ── Ingredient tags ── */
.ing-tag {
  display:inline-block;
  background:#EFF6FF; border:1px solid #BFDBFE;
  color:#1D4ED8; border-radius:6px;
  padding:.2rem .65rem; font-size:.8rem; margin:.2rem;
  font-family:var(--mono);
}

/* ── Snap result ── */
.snap-result {
  background:var(--surface); border:1px solid #BBF7D0;
  border-radius:var(--radius); padding:1.4rem 1.8rem;
}
.snap-result h3 { color:var(--accent) !important; margin-top:.5rem; }

/* ── Macro grid ── */
.macro-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:.75rem; margin:1rem 0 1.5rem; }
.macro-card { background:var(--surface2); border:1px solid var(--border); border-radius:10px; padding:1rem; text-align:center; }
.macro-card .val { font-size:1.8rem; font-weight:700; color:var(--accent); font-family:var(--mono); }
.macro-card .lbl { font-size:.72rem; color:var(--text-dim); text-transform:uppercase; letter-spacing:.06em; margin-top:.2rem; }

/* ── Streamlit widget overrides ── */
.stButton > button {
  background: var(--accent) !important;
  color: #fff !important;
  font-weight: 600 !important;
  border: none !important;
  border-radius: 8px !important;
  padding: .55rem 1.8rem !important;
  font-family: var(--font) !important;
  transition: opacity .2s, box-shadow .2s;
  width: 100%;
}
.stButton > button:hover {
  opacity: .9 !important;
  box-shadow: 0 4px 12px rgba(22,163,74,.3) !important;
}

.stTabs [data-baseweb="tab-list"] {
  background: var(--surface2) !important;
  border-radius: 10px !important;
  padding: .3rem !important;
  gap: .2rem !important;
  border: 1px solid var(--border) !important;
  flex-wrap: wrap !important;
}
.stTabs [data-baseweb="tab"] {
  border-radius: 8px !important;
  color: var(--text-dim) !important;
  font-weight: 500 !important;
  font-size: .85rem !important;
  padding: .55rem 1.05rem !important;
}
.stTabs [aria-selected="true"] {
  background: var(--accent) !important;
  color: #fff !important;
  font-weight: 700 !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-track { background: var(--surface2); }

/* ── PDF download button ── */
.stDownloadButton > button {
  background: var(--surface) !important;
  color: var(--accent) !important;
  border: 1.5px solid var(--accent) !important;
  font-size: .85rem !important;
  padding: .45rem 1.3rem !important;
  width: auto !important;
  font-weight: 600 !important;
  margin-top: .75rem !important;
}
.stDownloadButton > button:hover {
  background: #F0FDF4 !important;
  box-shadow: none !important;
}
</style>
""", unsafe_allow_html=True)

# ── Session state init ────────────────────────────────────────────────────────
_PLAN_KEYS = {"workout": "", "diet": "", "tips": "", "chat_history": [], "profile_complete": ""}
for key, default in _PLAN_KEYS.items():
    if key not in st.session_state:
        st.session_state[key] = default

# Profile defaults — persisted across reruns within the session
_PROFILE_DEFAULTS = {
    "p_name": "",
    "p_age": 20,
    "p_gender": "Male",
    "p_weight": 65.0,
    "p_height": 165,
    "p_goal": "Lose weight / reduce fat",
    "p_fitness": "Beginner (little/no exercise)",
    "p_days": 3,
    "p_duration": "20–30 min",
    "p_equipment": ["No equipment (bodyweight only)"],
    "p_location": "Home",
    "p_diet": "No restriction",
    "p_cuisine": ["No preference"],
    "p_budget": "Very tight (₹500–₹800/week)",
    "p_allergies": "",
    "p_health": ["None"],
    "p_notes": "",
}
for key, default in _PROFILE_DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>⚡ Fit<span style="color:#16A34A">Fuel</span></h1>
  <p>Personalized workout routines &amp; meal plans — built around your body, budget, and culture.</p>
</div>
<div class="feat-strip">
  <span>📸 Snap &amp; Analyze</span><span class="sep">·</span>
  <span>💬 Plan Chat</span><span class="sep">·</span>
  <span>📊 Progress Check-in</span><span class="sep">·</span>
  <span>🔄 Ingredient Swap</span><span class="sep">·</span>
  <span>⏱️ Quick Plan Mode</span>
</div>
""", unsafe_allow_html=True)

# ── Sidebar – profile inputs (all keyed to session_state) ────────────────────
with st.sidebar:
    st.markdown("## 👤 Your Profile")

    name = st.text_input("Name", placeholder="e.g. John", key="p_name")

    col1, col2 = st.columns(2)
    with col1:
        age = st.number_input("Age", 14, 80, key="p_age")
    with col2:
        gender = st.selectbox("Gender", ["Male", "Female", "Non-binary / Prefer not to say"], key="p_gender")

    col3, col4 = st.columns(2)
    with col3:
        weight = st.number_input("Weight (kg)", 30.0, 200.0, step=0.5, key="p_weight")
    with col4:
        height = st.number_input("Height (cm)", 120, 230, key="p_height")

    st.markdown("---")
    st.markdown("## 🎯 Goals")

    primary_goal = st.selectbox("Primary goal", [
        "Lose weight / reduce fat",
        "Build muscle / gain strength",
        "Improve endurance / cardio",
        "Stay active & healthy",
        "Improve flexibility & mobility",
        "Manage stress & mental wellbeing",
    ], key="p_goal")

    fitness_level = st.selectbox("Current fitness level", [
        "Beginner (little/no exercise)",
        "Intermediate (exercise 2–3×/week)",
        "Active (exercise 4–5×/week)",
        "Advanced (daily training)",
    ], key="p_fitness")

    days_per_week = st.slider("Workout days per week", 2, 7, key="p_days")
    session_duration = st.selectbox("Session duration", ["20–30 min", "30–45 min", "45–60 min", "60–90 min"], key="p_duration")

    st.markdown("---")
    st.markdown("## 🏋️ Equipment & Space")

    equipment = st.multiselect("Available equipment", [
        "No equipment (bodyweight only)",
        "Resistance bands",
        "Dumbbells",
        "Barbell & plates",
        "Pull-up bar",
        "Yoga mat",
        "Gym access (full)",
        "Cardio machine (treadmill/cycle)",
    ], key="p_equipment")

    location = st.selectbox("Workout location", ["Home", "Hostel / small room", "Outdoor (park)", "Gym"], key="p_location")

    st.markdown("---")
    st.markdown("## 🍽️ Diet Preferences")

    diet_type = st.selectbox("Diet type", [
        "No restriction", "Vegetarian", "Vegan", "Eggetarian",
        "Non-vegetarian", "Jain (no root vegetables)", "Halal",
        "Gluten-free", "Lactose-free",
    ], key="p_diet")

    cuisine = st.multiselect("Cultural / cuisine preference", [
        "North Indian", "South Indian", "Bengali", "Gujarati",
        "Maharashtrian", "Punjabi", "East Asian", "Mediterranean",
        "Mexican / Latin", "Western / continental", "Middle Eastern","No preference",
    ], key="p_cuisine")

    budget = st.selectbox("Weekly food budget", [
        "Very tight (₹500–₹800/week)",
        "Budget (₹800–₹1500/week)",
        "Moderate (₹1500–₹2500/week)",
        "Comfortable (₹2500+/week)",
    ], key="p_budget")

    allergies = st.text_input("Allergies / foods to avoid", placeholder="e.g. peanuts, dairy", key="p_allergies")

    st.markdown("---")
    st.markdown("## 🩺 Health Notes")

    health_conditions = st.multiselect("Any health considerations?", [
        "None", "Lower-back pain", "Knee issues", "Hypertension",
        "Diabetes (Type 2)", "PCOS / hormonal imbalance",
        "Anxiety / stress", "Asthma", "Thyroid condition",
    ], key="p_health")

    extra_notes = st.text_area("Anything else FitFuel should know?",
        placeholder="e.g. hostel kitchen, irregular sleep, exam season…",
        height=80, key="p_notes")

    st.markdown("---")
    generate_btn = st.button("⚡ Generate My Full Plan")

# ── Derived values ─────────────────────────────────────────────────────────────
bmi = weight / ((height / 100) ** 2)
bmi_label = ("Underweight" if bmi < 18.5 else "Normal" if bmi < 25
             else "Overweight" if bmi < 30 else "Obese")

def user_profile_str() -> str:
    return f"""
USER PROFILE
============
Name       : {name or 'Student'}
Age/Gender : {age} / {gender}
Weight     : {weight} kg  |  Height: {height} cm  |  BMI: {bmi:.1f} ({bmi_label})
Goal       : {primary_goal}
Fitness lvl: {fitness_level}
Workout    : {days_per_week} days/week, {session_duration} sessions
Location   : {location}
Equipment  : {', '.join(equipment) if equipment else 'None'}
Diet type  : {diet_type}
Cuisines   : {', '.join(cuisine) if cuisine else 'Any'}
Budget     : {budget}
Allergies  : {allergies or 'None'}
Health     : {', '.join(health_conditions)}
Notes      : {extra_notes or 'None'}
"""

# ── BMI chips ─────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="stat-bar">
  <div class="stat"><span class="k">BMI</span><span class="v">{bmi:.1f}</span><span class="sub">{bmi_label}</span></div>
  <div class="stat"><span class="k">Goal</span><span class="v">{primary_goal.split('/')[0].strip()}</span></div>
  <div class="stat"><span class="k">Level</span><span class="v">{fitness_level.split(' ')[0]}</span></div>
  <div class="stat"><span class="k">Budget</span><span class="v">{budget.split('(')[0].strip()}</span></div>
  <div class="stat"><span class="k">Diet</span><span class="v">{diet_type}</span></div>
</div>
""", unsafe_allow_html=True)

# ── Shared AI helpers ─────────────────────────────────────────────────────────
SYSTEM = (
    "You are FitFuel — an expert fitness coach and registered dietitian "
    "specialising in student health. You give warm, practical, science-backed "
    "advice that respects cultural food traditions and real-world budget constraints. "
    "Format responses with clear markdown: headers, tables, bullet lists. "
    "Be specific with exercises, foods, and quantities. Never give generic advice."
)

def _configure():
    genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

def stream_into(placeholder, prompt: str, system: str = SYSTEM) -> str:
    _configure()
    model = genai.GenerativeModel(
        model_name="gemini-3.1-flash-lite",
        system_instruction=system,
    )
    full = ""
    response = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(max_output_tokens=4000),
        stream=True,
    )
    for chunk in response:
        delta = chunk.text or ""
        full += delta
        placeholder.markdown(
            f'<div class="output-prose">{full}▌</div>',
            unsafe_allow_html=True
        )
    placeholder.markdown(
        f'<div class="output-prose">{full}</div>',
        unsafe_allow_html=True
    )
    return full

def simple_stream(placeholder, messages: list, system: str = SYSTEM) -> str:
    """Multi-turn version for chat."""
    _configure()
    model = genai.GenerativeModel(
        model_name="gemini-3.1-flash-lite",
        system_instruction=system,
    )
    # Convert OpenAI-style messages to Gemini history format
    history = []
    for m in messages[:-1]:
        role = "user" if m["role"] == "user" else "model"
        history.append({"role": role, "parts": [m["content"]]})
    chat = model.start_chat(history=history)
    last_user_msg = messages[-1]["content"]
    full = ""
    response = chat.send_message(
        last_user_msg,
        generation_config=genai.GenerationConfig(max_output_tokens=2000),
        stream=True,
    )
    for chunk in response:
        delta = chunk.text or ""
        full += delta
        placeholder.markdown(
            f'<div class="bubble ai">{full}▌</div>',
            unsafe_allow_html=True
        )
    placeholder.markdown(
        f'<div class="bubble ai">{full}</div>',
        unsafe_allow_html=True
    )
    return full

def one_shot(prompt: str, max_tokens: int = 2000, system: str = SYSTEM) -> str:
    _configure()
    model = genai.GenerativeModel(
        model_name="gemini-3.1-flash-lite",
        system_instruction=system,
    )
    resp = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(max_output_tokens=max_tokens),
    )
    return resp.text


# ── Prompt builders ───────────────────────────────────────────────────────────
def build_prompt(tab: str) -> str:
    profile = user_profile_str()
    if tab == "workout":
        return profile + """
TASK
====
Return ONLY a JSON object (no markdown fences, no explanation) with this exact structure:

{
  "schedule": [
    {"day": "Monday", "focus": "Upper Body Push", "duration": "45-60 min", "intensity": "Moderate-High"}
  ],
  "days": [
    {
      "day": "Monday",
      "focus": "Upper Body Push",
      "warmup": ["Jumping jacks 2 min", "Arm circles 1 min"],
      "exercises": [
        {"name": "Push-ups", "sets": 3, "reps": "12-15", "rest": "60 sec", "tip": "Keep core tight"}
      ],
      "cooldown": ["Chest stretch 1 min", "Tricep stretch 1 min"]
    }
  ],
  "progression": [
    {"week": "Week 1", "focus": "Learn form", "details": "Complete all sets at comfortable weight"},
    {"week": "Week 2", "focus": "Add volume", "details": "Add 1 rep per set where possible"}
  ],
  "safety_tips": ["Tip 1", "Tip 2"],
  "student_tips": ["Tip 1", "Tip 2", "Tip 3"]
}

Include ALL 7 days (use rest days too). Only include days that match their schedule for workouts.
Be specific and practical. Use only their available equipment.
"""
    elif tab == "diet":
        return profile + """
TASK
====
Return ONLY a JSON object (no markdown fences, no explanation) with this exact structure:

{
  "macros": {"calories": 1800, "protein": 120, "carbs": 200, "fats": 60, "rationale": "Brief explanation"},
  "days": [
    {
      "day": "Day 1",
      "meals": [
        {"meal": "Breakfast", "items": "Oats with banana and peanut butter", "calories": 350, "protein": 12},
        {"meal": "Mid-morning Snack", "items": "Handful of almonds + chai", "calories": 150, "protein": 5},
        {"meal": "Lunch", "items": "Dal chawal with sabzi", "calories": 450, "protein": 18},
        {"meal": "Evening Snack", "items": "Curd with fruit", "calories": 120, "protein": 6},
        {"meal": "Dinner", "items": "Roti with paneer sabzi", "calories": 450, "protein": 22}
      ],
      "total_calories": 1520,
      "total_protein": 63
    }
  ],
  "grocery": [
    {"category": "Grains & Legumes", "items": [{"name": "Rice 1kg", "cost": "₹60"}, {"name": "Dal 500g", "cost": "₹80"}]},
    {"category": "Vegetables", "items": [{"name": "Spinach 250g", "cost": "₹20"}]}
  ],
  "prep_tips": ["Tip 1", "Tip 2", "Tip 3", "Tip 4", "Tip 5"],
  "supplements": ["Item 1", "Item 2"],
  "performance_foods": [
    {"food": "Banana", "timing": "Pre-workout", "reason": "Quick carbs"}
  ]
}

Use culturally appropriate foods. Respect budget, diet type, allergies. Include all 7 days.
"""
    else:
        return profile + """
TASK
====
Return ONLY a JSON object (no markdown fences, no explanation) with this exact structure:

{
  "sleep": {"target_hours": "7-8", "tips": ["Tip 1", "Tip 2", "Tip 3"], "bedtime_routine": "Brief routine description"},
  "stress": [{"technique": "Box Breathing", "duration": "5 min", "how": "Inhale 4s, hold 4s, exhale 4s, hold 4s"}],
  "hydration": {"daily_target": "2.5L", "schedule": ["Morning: 500ml", "Pre-workout: 300ml"], "tips": ["Tip 1"]},
  "tracking": [{"tool": "Notebook", "what": "Log workouts", "why": "Tracks progress"}],
  "recovery": ["Active recovery tip 1", "Active recovery tip 2", "Rest day activity"],
  "student_hacks": [
    {"hack": "Dorm Room HIIT", "detail": "Full workout in 4x4m space using only bodyweight"}
  ],
  "checklist": [
    {"week": "Week 1", "tasks": ["Task 1", "Task 2", "Task 3"]},
    {"week": "Week 2", "tasks": ["Task 1", "Task 2"]}
  ]
}
"""


# ── Structured renderers ───────────────────────────────────────────────────────
import json as _json

def _parse_json(raw: str) -> dict | None:
    text = raw.strip()

    # 1. Try parsing as-is first
    try:
        return _json.loads(text)
    except Exception:
        pass

    # 2. Strip markdown fences — handles ```json\n, ```\n, with any whitespace
    text = re.sub(r"^```[a-zA-Z]*\s*\n?", "", text, flags=re.MULTILINE)
    text = re.sub(r"\n?```\s*$", "", text.strip(), flags=re.MULTILINE)
    text = text.strip()
    try:
        return _json.loads(text)
    except Exception:
        pass

    # 3. Extract the first { ... } block (handles any leading/trailing prose)
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return _json.loads(match.group())
        except Exception:
            pass

    # 4. Show a debug expander so the user can see what went wrong
    with st.expander("⚠️ Could not parse structured response — showing raw output", expanded=True):
        st.code(raw[:3000], language="markdown")
    return None



# ══════════════════════════════════════════════════════════════════════════════
# PDF EXPORT
# ══════════════════════════════════════════════════════════════════════════════
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors as _rl_colors
from reportlab.lib.styles import ParagraphStyle as _RLParagraphStyle
from reportlab.platypus import (SimpleDocTemplate as _RLDoc, Paragraph as _RLP, Spacer as _RLSpacer,
                                 Table as _RLTable, TableStyle as _RLTableStyle, KeepTogether as _RLKeep)
from reportlab.pdfbase import pdfmetrics as _rl_pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as _RLTTFont

_DEJAVU_DIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf") + "/"
_DEJAVU_REGISTERED = False
try:
    _rl_pdfmetrics.registerFont(_RLTTFont("DejaVu",            _DEJAVU_DIR + "DejaVuSans.ttf"))
    _rl_pdfmetrics.registerFont(_RLTTFont("DejaVu-Bold",       _DEJAVU_DIR + "DejaVuSans-Bold.ttf"))
    _rl_pdfmetrics.registerFont(_RLTTFont("DejaVu-Italic",     _DEJAVU_DIR + "DejaVuSans-Oblique.ttf"))
    _rl_pdfmetrics.registerFont(_RLTTFont("DejaVu-BoldItalic", _DEJAVU_DIR + "DejaVuSans-BoldOblique.ttf"))
    _rl_pdfmetrics.registerFontFamily("DejaVu",
                 normal="DejaVu",
                 bold="DejaVu-Bold",
                 italic="DejaVu-Italic",
                 boldItalic="DejaVu-BoldItalic")
    _DEJAVU_REGISTERED = True
except Exception as e:
    st.warning(f"⚠️ DejaVu fonts not found — PDF export may fail. ({e})")

_PDF_ACCENT       = _rl_colors.HexColor("#16A34A")
_PDF_ACCENT_DK    = _rl_colors.HexColor("#166534")
_PDF_TEXT         = _rl_colors.HexColor("#111827")
_PDF_TEXT_DIM     = _rl_colors.HexColor("#6B7280")
_PDF_LIGHT_BG     = _rl_colors.HexColor("#F0FDF4")
_PDF_LIGHT_BORDER = _rl_colors.HexColor("#BBF7D0")
_PDF_ROW_ALT      = _rl_colors.HexColor("#F9FAFB")
_PDF_GRID         = _rl_colors.HexColor("#E5E7EB")
_PDF_BLUE         = _rl_colors.HexColor("#0891B2")
_PDF_ORANGE       = _rl_colors.HexColor("#C2410C")


def _pdf_styles():
    return {
        "DocTitle": _RLParagraphStyle("DocTitle", fontName="DejaVu-Bold", fontSize=20,
                                       textColor=_PDF_TEXT, spaceAfter=2, leading=24),
        "DocSub": _RLParagraphStyle("DocSub", fontName="DejaVu", fontSize=10,
                                     textColor=_PDF_TEXT_DIM, spaceAfter=0),
        "H1": _RLParagraphStyle("H1", fontName="DejaVu-Bold", fontSize=14,
                                 textColor=_PDF_ACCENT_DK, spaceBefore=14, spaceAfter=8),
        "H2": _RLParagraphStyle("H2", fontName="DejaVu-Bold", fontSize=11.5,
                                 textColor=_PDF_TEXT, spaceBefore=8, spaceAfter=4),
        "Body": _RLParagraphStyle("Body", fontName="DejaVu", fontSize=9.5,
                                   textColor=_PDF_TEXT, leading=14),
        "BodyDim": _RLParagraphStyle("BodyDim", fontName="DejaVu", fontSize=9,
                                      textColor=_PDF_TEXT_DIM, leading=13),
        "Bullet": _RLParagraphStyle("Bullet", fontName="DejaVu", fontSize=9.5,
                                     textColor=_PDF_TEXT, leading=14, leftIndent=10, spaceAfter=3),
        "TableHead": _RLParagraphStyle("TableHead", fontName="DejaVu-Bold", fontSize=9,
                                        textColor=_rl_colors.white, leading=12),
        "TableCell": _RLParagraphStyle("TableCell", fontName="DejaVu", fontSize=9,
                                        textColor=_PDF_TEXT, leading=12.5),
        "TableCellBold": _RLParagraphStyle("TableCellBold", fontName="DejaVu-Bold", fontSize=9,
                                            textColor=_PDF_TEXT, leading=12.5),
    }


def _pdf_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("DejaVu", 8)
    canvas.setFillColor(_PDF_TEXT_DIM)
    canvas.drawString(20 * mm, 12 * mm, "Generated by FitFuel")
    canvas.drawRightString(190 * mm, 12 * mm, f"Page {doc.page}")
    canvas.setStrokeColor(_PDF_LIGHT_BORDER)
    canvas.setLineWidth(2)
    canvas.line(20 * mm, 17 * mm, 190 * mm, 17 * mm)
    canvas.restoreState()


def _pdf_header_block(title, subtitle, profile, styles):
    flow = [
        _RLP('<font color="#16A34A">&#9654;</font> FitFuel', styles["DocTitle"]),
        _RLP(title, _RLParagraphStyle("t2", fontName="DejaVu-Bold", fontSize=15,
                                       textColor=_PDF_ACCENT_DK, spaceAfter=4, leading=19)),
        _RLP(subtitle, styles["DocSub"]),
        _RLSpacer(1, 10),
    ]
    rows = [
        ["Name", profile.get("name") or "—", "Goal", profile.get("goal", "—")],
        ["Age", str(profile.get("age", "—")), "Fitness Level", profile.get("fitness", "—")],
        ["Weight", f'{profile.get("weight","—")} kg', "Diet Type", profile.get("diet", "—")],
        ["Height", f'{profile.get("height","—")} cm', "Weekly Budget", profile.get("budget", "—")],
        ["BMI", f'{profile.get("bmi","—")} ({profile.get("bmi_label","—")})', "Generated", profile.get("date", "—")],
    ]
    t = _RLTable(rows, colWidths=[28*mm, 57*mm, 32*mm, 53*mm])
    t.setStyle(_RLTableStyle([
        ("FONTNAME", (0, 0), (0, -1), "DejaVu-Bold"), ("FONTNAME", (2, 0), (2, -1), "DejaVu-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "DejaVu"),       ("FONTNAME", (3, 0), (3, -1), "DejaVu"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (0, -1), _PDF_ACCENT_DK), ("TEXTCOLOR", (2, 0), (2, -1), _PDF_ACCENT_DK),
        ("TEXTCOLOR", (1, 0), (1, -1), _PDF_TEXT),      ("TEXTCOLOR", (3, 0), (3, -1), _PDF_TEXT),
        ("BACKGROUND", (0, 0), (-1, -1), _PDF_LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.75, _PDF_LIGHT_BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, _PDF_LIGHT_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    flow.append(t)
    flow.append(_RLSpacer(1, 6))
    return flow


def _pdf_styled_table(header, rows, col_widths, styles, header_bg=None):
    header_bg = header_bg or _PDF_ACCENT
    data = [[_RLP(h, styles["TableHead"]) for h in header]]
    for r in rows:
        data.append([_RLP(str(c), styles["TableCell"]) for c in r])
    t = _RLTable(data, colWidths=col_widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("GRID", (0, 0), (-1, -1), 0.5, _PDF_GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), _PDF_ROW_ALT))
    t.setStyle(_RLTableStyle(style))
    return t


def _pdf_bullets(items, styles, bullet_char="•"):
    return [_RLP(f'<font color="#16A34A">{bullet_char}</font>&nbsp;&nbsp;{it}', styles["Bullet"]) for it in items]


def _build_profile_dict():
    """Snapshot the current sidebar profile values for use in PDF headers."""
    try:
        bmi_val = f"{bmi:.1f}"
        bmi_lbl = bmi_label
    except NameError:
        bmi_val, bmi_lbl = "—", "—"
    return {
        "name": st.session_state.get("p_name", ""),
        "age": st.session_state.get("p_age", "—"),
        "weight": st.session_state.get("p_weight", "—"),
        "height": st.session_state.get("p_height", "—"),
        "bmi": bmi_val,
        "bmi_label": bmi_lbl,
        "goal": st.session_state.get("p_goal", "—"),
        "fitness": st.session_state.get("p_fitness", "—"),
        "diet": st.session_state.get("p_diet", "—"),
        "budget": st.session_state.get("p_budget", "—"),
        "date": datetime.now().strftime("%d %b %Y"),
    }


def build_workout_pdf(data: dict, profile: dict) -> bytes:
    styles = _pdf_styles()
    buf = io.BytesIO()
    doc = _RLDoc(buf, pagesize=A4, topMargin=18*mm, bottomMargin=20*mm, leftMargin=20*mm, rightMargin=20*mm)
    flow = _pdf_header_block("Weekly Workout Plan", "Your personalised training schedule", profile, styles)

    schedule = data.get("schedule", [])
    if schedule:
        flow.append(_RLP("Weekly Schedule", styles["H1"]))
        rows = [[d.get("day",""), d.get("focus",""), d.get("duration",""), d.get("intensity","")] for d in schedule]
        flow.append(_pdf_styled_table(["Day", "Focus", "Duration", "Intensity"], rows,
                                       [25*mm, 65*mm, 30*mm, 50*mm], styles))

    days = data.get("days", [])
    if days:
        flow.append(_RLP("Workout Details", styles["H1"]))
        for d in days:
            block = [_RLP(f'{d.get("day","")} — {d.get("focus","")}', styles["H2"])]
            if d.get("warmup"):
                block.append(_RLP("Warm-up", styles["TableCellBold"]))
                block += _pdf_bullets(d["warmup"], styles)
            exercises = d.get("exercises", [])
            if exercises:
                block.append(_RLSpacer(1, 3))
                ex_rows = [[e.get("name",""), e.get("sets","-"), e.get("reps","-"), e.get("rest","-")] for e in exercises]
                block.append(_pdf_styled_table(["Exercise", "Sets", "Reps", "Rest"], ex_rows,
                                                [80*mm, 25*mm, 25*mm, 40*mm], styles, header_bg=_PDF_BLUE))
                tips = [e.get("tip") for e in exercises if e.get("tip")]
                if tips:
                    block.append(_RLSpacer(1, 3))
                    for tip in tips:
                        block.append(_RLP(f'<i>Tip: {tip}</i>', styles["BodyDim"]))
            if d.get("cooldown"):
                block.append(_RLSpacer(1, 3))
                block.append(_RLP("Cool-down", styles["TableCellBold"]))
                block += _pdf_bullets(d["cooldown"], styles)
            block.append(_RLSpacer(1, 8))
            flow.append(_RLKeep(block))

    prog = data.get("progression", [])
    if prog:
        flow.append(_RLP("4-Week Progression", styles["H1"]))
        rows = [[p.get("week",""), p.get("focus",""), p.get("details","")] for p in prog]
        flow.append(_pdf_styled_table(["Week", "Focus", "Details"], rows, [25*mm, 45*mm, 100*mm], styles))

    if data.get("safety_tips"):
        flow.append(_RLP("Safety & Modifications", styles["H1"]))
        flow += _pdf_bullets(data["safety_tips"], styles)
    if data.get("student_tips"):
        flow.append(_RLP("Student Tips", styles["H1"]))
        flow += _pdf_bullets(data["student_tips"], styles)

    doc.build(flow, onFirstPage=_pdf_footer, onLaterPages=_pdf_footer)
    return buf.getvalue()


def build_diet_pdf(data: dict, profile: dict) -> bytes:
    styles = _pdf_styles()
    buf = io.BytesIO()
    doc = _RLDoc(buf, pagesize=A4, topMargin=18*mm, bottomMargin=20*mm, leftMargin=20*mm, rightMargin=20*mm)
    flow = _pdf_header_block("7-Day Meal Plan", "Culturally relevant, budget-aware nutrition", profile, styles)

    macros = data.get("macros", {})
    if macros:
        flow.append(_RLP("Daily Targets", styles["H1"]))
        rows = [[f'{macros.get("calories","—")} kcal', f'{macros.get("protein","—")} g',
                 f'{macros.get("carbs","—")} g', f'{macros.get("fats","—")} g']]
        flow.append(_pdf_styled_table(["Calories", "Protein", "Carbs", "Fats"], rows,
                                       [45*mm, 45*mm, 45*mm, 35*mm], styles))
        if macros.get("rationale"):
            flow.append(_RLSpacer(1, 4))
            flow.append(_RLP(macros["rationale"], styles["BodyDim"]))

    days = data.get("days", [])
    if days:
        flow.append(_RLP("7-Day Meal Plan", styles["H1"]))
        for d in days:
            block = [_RLP(f'{d.get("day","")} — ~{d.get("total_calories","")} kcal · '
                          f'{d.get("total_protein","")}g protein', styles["H2"])]
            meals = d.get("meals", [])
            if meals:
                rows = [[m.get("meal",""), m.get("items",""), f'{m.get("calories","—")}',
                         f'{m.get("protein","—")}g'] for m in meals]
                block.append(_pdf_styled_table(["Meal", "Items", "Cal", "Protein"], rows,
                                                [28*mm, 92*mm, 20*mm, 30*mm], styles, header_bg=_PDF_BLUE))
            block.append(_RLSpacer(1, 8))
            flow.append(_RLKeep(block))

    grocery = data.get("grocery", [])
    if grocery:
        flow.append(_RLP("Weekly Grocery List", styles["H1"]))
        for cat in grocery:
            flow.append(_RLP(cat.get("category",""), styles["H2"]))
            rows = [[it.get("name",""), it.get("cost","")] for it in cat.get("items", [])]
            flow.append(_pdf_styled_table(["Item", "Cost"], rows, [120*mm, 50*mm], styles, header_bg=_PDF_ORANGE))
            flow.append(_RLSpacer(1, 6))

    if data.get("prep_tips"):
        flow.append(_RLP("Prep Tips", styles["H1"]))
        flow += _pdf_bullets(data["prep_tips"], styles)
    if data.get("supplements"):
        flow.append(_RLP("Supplements", styles["H1"]))
        flow += _pdf_bullets(data["supplements"], styles)
    if data.get("performance_foods"):
        flow.append(_RLP("Performance Foods", styles["H1"]))
        rows = [[pf.get("food",""), pf.get("timing",""), pf.get("reason","")] for pf in data["performance_foods"]]
        flow.append(_pdf_styled_table(["Food", "Timing", "Reason"], rows, [40*mm, 30*mm, 100*mm], styles,
                                       header_bg=_PDF_ORANGE))

    doc.build(flow, onFirstPage=_pdf_footer, onLaterPages=_pdf_footer)
    return buf.getvalue()


def build_wellness_pdf(data: dict, profile: dict) -> bytes:
    styles = _pdf_styles()
    buf = io.BytesIO()
    doc = _RLDoc(buf, pagesize=A4, topMargin=18*mm, bottomMargin=20*mm, leftMargin=20*mm, rightMargin=20*mm)
    flow = _pdf_header_block("Wellness & Lifestyle Guide", "Sleep, recovery, hydration & student hacks", profile, styles)

    sleep = data.get("sleep", {})
    if sleep:
        flow.append(_RLP("Sleep", styles["H1"]))
        flow.append(_RLP(f'Target: {sleep.get("target_hours","7-8")} hours/night', styles["TableCellBold"]))
        if sleep.get("bedtime_routine"):
            flow.append(_RLP(sleep["bedtime_routine"], styles["BodyDim"]))
        if sleep.get("tips"):
            flow.append(_RLSpacer(1, 3))
            flow += _pdf_bullets(sleep["tips"], styles)

    stress = data.get("stress", [])
    if stress:
        flow.append(_RLP("Stress Techniques", styles["H1"]))
        rows = [[t.get("technique",""), t.get("duration",""), t.get("how","")] for t in stress]
        flow.append(_pdf_styled_table(["Technique", "Duration", "How"], rows, [35*mm, 25*mm, 110*mm], styles))

    hydration = data.get("hydration", {})
    if hydration:
        flow.append(_RLP("Hydration", styles["H1"]))
        flow.append(_RLP(f'Daily target: {hydration.get("daily_target","2L")}', styles["TableCellBold"]))
        if hydration.get("schedule"):
            flow.append(_RLSpacer(1, 3))
            flow.append(_RLP("Schedule", styles["TableCellBold"]))
            flow += _pdf_bullets(hydration["schedule"], styles)
        if hydration.get("tips"):
            flow += _pdf_bullets(hydration["tips"], styles)

    tracking = data.get("tracking", [])
    if tracking:
        flow.append(_RLP("Tracking Tools", styles["H1"]))
        rows = [[t.get("tool",""), t.get("what",""), t.get("why","")] for t in tracking]
        flow.append(_pdf_styled_table(["Tool", "What", "Why"], rows, [35*mm, 55*mm, 80*mm], styles))

    if data.get("recovery"):
        flow.append(_RLP("Recovery", styles["H1"]))
        flow += _pdf_bullets(data["recovery"], styles)

    hacks = data.get("student_hacks", [])
    if hacks:
        flow.append(_RLP("Student-Specific Hacks", styles["H1"]))
        for h in hacks:
            flow.append(_RLP(f'<b>{h.get("hack","")}</b> — {h.get("detail","")}', styles["Body"]))
            flow.append(_RLSpacer(1, 3))

    checklist = data.get("checklist", [])
    if checklist:
        flow.append(_RLP("30-Day Checklist", styles["H1"]))
        for week in checklist:
            flow.append(_RLP(week.get("week",""), styles["H2"]))
            flow += _pdf_bullets(week.get("tasks", []), styles, bullet_char="\u2610")

    doc.build(flow, onFirstPage=_pdf_footer, onLaterPages=_pdf_footer)
    return buf.getvalue()


def _pdf_download_button(label, build_fn, raw_data_key, file_name, button_key):
    """Render a PDF download button for a generated plan, if available."""
    raw = st.session_state.get(raw_data_key, "")
    if not raw:
        return
    parsed = _parse_json(raw)
    if not parsed:
        return
    try:
        pdf_bytes = build_fn(parsed, _build_profile_dict())
    except Exception as e:
        st.caption(f"⚠️ Could not generate PDF: {e}")
        return
    st.download_button(label, data=pdf_bytes, file_name=file_name,
                        mime="application/pdf", key=button_key)


def render_workout(raw: str):
    data = _parse_json(raw)
    if not data:
        st.markdown(f'<div class="output-prose">{raw}</div>', unsafe_allow_html=True)
        return

    # ── Schedule overview ──────────────────────────────────────────────────────
    st.markdown("### 🗓️ Weekly Schedule")
    schedule = data.get("schedule", [])
    if schedule:
        cols = st.columns(len(schedule))
        intensity_color = {"High": "🔴", "Moderate-High": "🟠", "Moderate": "🟡",
                           "Low-Moderate": "🟢", "Low": "🔵", "Rest": "⚪"}
        for i, day in enumerate(schedule):
            with cols[i]:
                intensity = day.get("intensity", "")
                icon = intensity_color.get(intensity, "⚫")
                st.markdown(f"""
                <div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:10px;
                     padding:.75rem .6rem;text-align:center;">
                  <div style="font-family:'Space Mono',monospace;font-size:.7rem;
                       color:#6B7280;text-transform:uppercase;">{day.get("day","")[:3]}</div>
                  <div style="font-weight:700;font-size:.85rem;color:#111827;margin:.3rem 0;">
                       {day.get("focus","")}</div>
                  <div style="font-size:.75rem;color:#6B7280;">{day.get("duration","")}</div>
                  <div style="font-size:.8rem;margin-top:.3rem;">{icon} {intensity}</div>
                </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── Day-by-day detail ──────────────────────────────────────────────────────
    st.markdown("### 💪 Workout Details")
    for day_data in data.get("days", []):
        day_name = day_data.get("day", "Day")
        focus    = day_data.get("focus", "")
        exercises = day_data.get("exercises", [])
        label = f"**{day_name}** — {focus}" + (f"  ·  {len(exercises)} exercises" if exercises else "  ·  Rest Day")
        with st.expander(label, expanded=False):
            warmup = day_data.get("warmup", [])
            if warmup:
                st.markdown("**🔥 Warm-up**")
                for item in warmup:
                    st.markdown(f"- {item}")

            if exercises:
                st.markdown("**🏋️ Main Workout**")
                for ex in exercises:
                    c1, c2, c3, c4 = st.columns([3, 1, 1, 1])
                    with c1: st.markdown(f"**{ex.get('name','')}**")
                    with c2: st.metric("Sets", ex.get("sets", "-"))
                    with c3: st.metric("Reps", ex.get("reps", "-"))
                    with c4: st.metric("Rest", ex.get("rest", "-"))
                    tip = ex.get("tip", "")
                    if tip:
                        st.caption(f"💡 {tip}")
                    st.divider()

            cooldown = day_data.get("cooldown", [])
            if cooldown:
                st.markdown("**🧘 Cool-down**")
                for item in cooldown:
                    st.markdown(f"- {item}")

    st.markdown("---")

    # ── Progression ────────────────────────────────────────────────────────────
    st.markdown("### 📈 4-Week Progression")
    prog = data.get("progression", [])
    if prog:
        cols = st.columns(len(prog))
        for i, p in enumerate(prog):
            with cols[i]:
                st.markdown(f"""
                <div style="background:#EFF6FF;border:1px solid #BFDBFE;border-radius:10px;
                     padding:1rem;height:100%;">
                  <div style="font-weight:700;color:#1D4ED8;margin-bottom:.4rem;">{p.get("week","")}</div>
                  <div style="font-size:.85rem;font-weight:600;color:#111827;margin-bottom:.3rem;">
                       {p.get("focus","")}</div>
                  <div style="font-size:.8rem;color:#6B7280;">{p.get("details","")}</div>
                </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── Safety + Student tips ──────────────────────────────────────────────────
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("### ⚠️ Safety & Modifications")
        for tip in data.get("safety_tips", []):
            st.info(tip)
    with col_b:
        st.markdown("### 💡 Student Tips")
        for tip in data.get("student_tips", []):
            st.success(tip)


def render_diet(raw: str):
    data = _parse_json(raw)
    if not data:
        st.markdown(f'<div class="output-prose">{raw}</div>', unsafe_allow_html=True)
        return

    # ── Macro targets ──────────────────────────────────────────────────────────
    macros = data.get("macros", {})
    if macros:
        st.markdown("### 🎯 Daily Targets")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("🔥 Calories", f"{macros.get('calories','—')} kcal")
        c2.metric("🥩 Protein",  f"{macros.get('protein','—')}g")
        c3.metric("🍚 Carbs",    f"{macros.get('carbs','—')}g")
        c4.metric("🥑 Fats",     f"{macros.get('fats','—')}g")
        if macros.get("rationale"):
            st.caption(macros["rationale"])

    st.markdown("---")

    # ── 7-day meal plan ────────────────────────────────────────────────────────
    st.markdown("### 📅 7-Day Meal Plan")
    for day_data in data.get("days", []):
        day_name = day_data.get("day", "Day")
        total_cal = day_data.get("total_calories", "")
        total_pro = day_data.get("total_protein", "")
        label = f"**{day_name}**  ·  ~{total_cal} kcal  ·  {total_pro}g protein"
        with st.expander(label, expanded=False):
            meals = day_data.get("meals", [])
            meal_icon = {"Breakfast":"🌅","Mid-morning Snack":"🍎","Lunch":"🍽️",
                         "Evening Snack":"🫖","Dinner":"🌙","Snack":"🍎"}
            for meal in meals:
                m_name = meal.get("meal","")
                icon = meal_icon.get(m_name, "🍴")
                c1, c2, c3 = st.columns([3, 1, 1])
                with c1: st.markdown(f"{icon} **{m_name}**" + "  \n" + meal.get('items',''))
                with c2: st.metric("Calories", f"~{meal.get('calories','—')}")
                with c3: st.metric("Protein",  f"{meal.get('protein','—')}g")
                st.divider()

    st.markdown("---")

    # ── Grocery list ───────────────────────────────────────────────────────────
    st.markdown("### 🛒 Weekly Grocery List")
    grocery = data.get("grocery", [])
    if grocery:
        cols = st.columns(min(len(grocery), 3))
        for i, cat in enumerate(grocery):
            with cols[i % 3]:
                st.markdown(f"**{cat.get('category','')}**")
                for item in cat.get("items", []):
                    cost = item.get("cost","")
                    st.markdown(f"- {item.get('name','')} `{cost}`")

    st.markdown("---")

    # ── Bottom row ─────────────────────────────────────────────────────────────
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("### 🍳 Prep Tips")
        for tip in data.get("prep_tips", []):
            st.success(tip)
    with c2:
        st.markdown("### 💊 Supplements")
        for s in data.get("supplements", []):
            st.info(s)
    with c3:
        st.markdown("### ⚡ Performance Foods")
        for pf in data.get("performance_foods", []):
            st.markdown(f"""
            <div style="background:#FFF7ED;border:1px solid #FED7AA;border-radius:8px;
                 padding:.6rem .8rem;margin-bottom:.5rem;">
              <strong style="color:#C2410C;">{pf.get('food','')}</strong>
              <span style="font-size:.8rem;color:#6B7280;"> · {pf.get('timing','')}</span><br>
              <span style="font-size:.82rem;color:#374151;">{pf.get('reason','')}</span>
            </div>""", unsafe_allow_html=True)


def render_wellness(raw: str):
    data = _parse_json(raw)
    if not data:
        st.markdown(f'<div class="output-prose">{raw}</div>', unsafe_allow_html=True)
        return

    # ── Sleep ──────────────────────────────────────────────────────────────────
    sleep = data.get("sleep", {})
    c1, c2 = st.columns([1, 2])
    with c1:
        st.metric("😴 Sleep Target", sleep.get("target_hours", "7-8") + " hrs")
        if sleep.get("bedtime_routine"):
            st.caption(sleep["bedtime_routine"])
    with c2:
        st.markdown("**Sleep Tips**")
        for tip in sleep.get("tips", []):
            st.markdown(f"- {tip}")

    st.markdown("---")

    # ── Stress & hydration ─────────────────────────────────────────────────────
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### 🧘 Stress Techniques")
        for t in data.get("stress", []):
            with st.expander(f"**{t.get('technique','')}** · {t.get('duration','')}"):
                st.write(t.get("how", ""))
    with c2:
        st.markdown("### 💧 Hydration")
        hydration = data.get("hydration", {})
        st.metric("Daily Target", hydration.get("daily_target","2L"))
        st.markdown("**Schedule**")
        for item in hydration.get("schedule", []):
            st.markdown(f"- {item}")
        for tip in hydration.get("tips", []):
            st.info(tip)

    st.markdown("---")

    # ── Tracking & recovery ────────────────────────────────────────────────────
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### 📱 Tracking Tools")
        for t in data.get("tracking", []):
            st.markdown(f"""
            <div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;
                 padding:.7rem 1rem;margin-bottom:.5rem;">
              <strong style="color:#166534;">{t.get('tool','')}</strong> — {t.get('what','')}
              <div style="font-size:.8rem;color:#6B7280;margin-top:.2rem;">{t.get('why','')}</div>
            </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown("### 🔄 Recovery")
        for tip in data.get("recovery", []):
            st.markdown(f"- {tip}")

    st.markdown("---")

    # ── Student hacks ──────────────────────────────────────────────────────────
    st.markdown("### 🎓 Student-Specific Hacks")
    hacks = data.get("student_hacks", [])
    cols = st.columns(min(len(hacks), 3)) if hacks else []
    for i, h in enumerate(hacks):
        with cols[i % 3]:
            st.markdown(f"""
            <div style="background:#FFF7ED;border:1px solid #FED7AA;border-radius:10px;
                 padding:1rem;height:100%;margin-bottom:.5rem;">
              <div style="font-weight:700;color:#C2410C;margin-bottom:.4rem;">
                   💡 {h.get('hack','')}</div>
              <div style="font-size:.85rem;color:#374151;">{h.get('detail','')}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── 30-day checklist ───────────────────────────────────────────────────────
    st.markdown("### 📆 30-Day Checklist")
    for week in data.get("checklist", []):
        with st.expander(f"**{week.get('week','')}**", expanded=False):
            for task in week.get("tasks", []):
                st.checkbox(task, key=f"check_{week.get('week','')}_{task[:20]}")

# ══════════════════════════════════════════════════════════════════════════════
# MAIN TABS
# ══════════════════════════════════════════════════════════════════════════════
tabs = st.tabs([
    "💪 Workout Plan",
    "🍽️ Diet & Meal Plan",
    "🌿 Wellness Tips",
    "⏱️ Quick Plan",
    "📸 Snap & Analyze",
    "💬 Plan Chat",
    "📊 Progress Check-in",
    "🔄 Ingredient Swap",
])
tab_workout, tab_diet, tab_wellness, tab_quick, tab_snap, tab_chat, tab_progress, tab_swap = tabs

# ── Generation state flags ─────────────────────────────────────────────────────
if "gen_pending" not in st.session_state:
    st.session_state["gen_pending"] = []   # queue of plans still to generate

if generate_btn:
    st.session_state["gen_pending"] = ["workout", "diet", "tips"]
    st.session_state["workout"] = ""
    st.session_state["diet"]    = ""
    st.session_state["tips"]    = ""

# Process one pending item per rerun
if st.session_state["gen_pending"]:
    next_plan = st.session_state["gen_pending"][0]
    plan_labels = {"workout": "workout plan", "diet": "7-day meal plan", "tips": "wellness guide"}
    with st.spinner(f"Building your {plan_labels[next_plan]}… ({4 - len(st.session_state['gen_pending'])}/3 done)"):
        if next_plan == "workout":
            raw = one_shot(build_prompt("workout"), max_tokens=4000)
        elif next_plan == "diet":
            raw = one_shot(build_prompt("diet"), max_tokens=4000)
        else:
            raw = one_shot(build_prompt("tips"), max_tokens=3000)
        st.session_state[next_plan] = raw
        st.session_state["gen_pending"].pop(0)
    st.rerun()  # immediately trigger next rerun to process the next item

# ── Tab 1 – Workout ───────────────────────────────────────────────────────────
with tab_workout:
    st.markdown('<div class="sec-head"><div class="bar"></div><h2>Your Weekly Workout Plan</h2></div>', unsafe_allow_html=True)
    st.markdown('<div class="tip">Fill in your profile on the left, then click <strong>⚡ Generate My Full Plan</strong>.</div>', unsafe_allow_html=True)
    if st.session_state["workout"]:
        render_workout(st.session_state["workout"])
    _pdf_download_button("📄 Download Workout Plan (PDF)", build_workout_pdf, "workout",
                          "FitFuel_Workout_Plan.pdf", "dl_pdf_workout")

# ── Tab 2 – Diet ──────────────────────────────────────────────────────────────
with tab_diet:
    st.markdown('<div class="sec-head"><div class="bar"></div><h2>Your Personalised Meal Plan</h2></div>', unsafe_allow_html=True)
    st.markdown('<div class="tip">Tailored to your cuisine, budget, and dietary needs.</div>', unsafe_allow_html=True)
    if st.session_state["diet"]:
        render_diet(st.session_state["diet"])
    _pdf_download_button("📄 Download Meal Plan (PDF)", build_diet_pdf, "diet",
                          "FitFuel_Meal_Plan.pdf", "dl_pdf_diet")

# ── Tab 3 – Wellness ──────────────────────────────────────────────────────────
with tab_wellness:
    st.markdown('<div class="sec-head"><div class="bar"></div><h2>Wellness & Lifestyle Guide</h2></div>', unsafe_allow_html=True)
    st.markdown('<div class="tip">Sleep, recovery, hydration, and student-specific hacks.</div>', unsafe_allow_html=True)
    if st.session_state["tips"]:
        render_wellness(st.session_state["tips"])
    _pdf_download_button("📄 Download Wellness Guide (PDF)", build_wellness_pdf, "tips",
                          "FitFuel_Wellness_Guide.pdf", "dl_pdf_wellness")

# ══════════════════════════════════════════════════════════════════════════════
# ⏱️  FEATURE 1 – QUICK PLAN MODE
# ══════════════════════════════════════════════════════════════════════════════
with tab_quick:
    st.markdown('<div class="sec-head"><div class="bar"></div><h2>⏱️ Quick Plan Mode</h2></div>', unsafe_allow_html=True)
    st.markdown('<div class="tip">Answer 4 questions → get a complete workout + meal plan in under 60 seconds. No sidebar needed.</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="qp-step"><div class="qp-num">1</div><div>Pick your goal — one sentence, no overthinking</div></div>
    <div class="qp-step"><div class="qp-num">2</div><div>Tell us your situation</div></div>
    <div class="qp-step"><div class="qp-num">3</div><div>Set your food limits</div></div>
    <div class="qp-step"><div class="qp-num">4</div><div>Hit Generate — done in ~20 seconds</div></div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        qp_goal = st.selectbox("Your #1 goal right now", [
            "Lose belly fat", "Build muscle", "Get fitter / more energy",
            "Just stay active", "Reduce stress", "Tone up",
        ], key="qp_goal")
        qp_time = st.selectbox("Time you can spare daily", [
            "15–20 min", "20–30 min", "30–45 min", "45–60 min",
        ], key="qp_time")
    with c2:
        qp_diet = st.selectbox("Diet type", [
            "No restriction", "Vegetarian", "Vegan", "Non-vegetarian", "Eggetarian",
        ], key="qp_diet")
        qp_budget = st.selectbox("Weekly food budget", [
            "Under ₹800", "₹800–₹1500", "₹1500–₹2500", "₹2500+",
        ], key="qp_budget")

    qp_extra = st.text_input("Anything to avoid? (optional)", placeholder="e.g. no dairy, bad knees, no gym", key="qp_extra")

    if st.button("⚡ Generate Quick Plan", key="qp_btn"):
        quick_prompt = f"""
You are a fitness coach. A student needs a QUICK practical plan. Be concise and actionable.

Their situation:
- Goal: {qp_goal}
- Available time: {qp_time} per day
- Diet: {qp_diet}
- Weekly food budget: {qp_budget}
- Restrictions/notes: {qp_extra or 'None'}

Generate TWO compact sections:

## ⚡ 5-Day Quick Workout Plan
A simple weekly table (Day | Workout | Duration).
Then list Monday's full workout in detail as the example (warm-up → main → cool-down).
All bodyweight unless they have gym access. Keep it beginner-friendly.

## 🥗 Quick 3-Day Meal Template
A repeating 3-day meal template (Day A / Day B / Day C) with:
- Breakfast, Lunch, Dinner, 1 Snack
- Approx calories per day
- Shopping list for the 3 days (budget-friendly Indian grocery items)

Keep the total response under 600 words. Practical, no fluff.
"""
        with st.spinner("Building your quick plan…"):
            ph = st.empty()
            stream_into(ph, quick_prompt)

# ══════════════════════════════════════════════════════════════════════════════
# 📸  FEATURE 2 – SNAP & ANALYZE
# ══════════════════════════════════════════════════════════════════════════════
with tab_snap:
    st.markdown('<div class="sec-head"><div class="bar"></div><h2>📸 Snap & Analyze</h2></div>', unsafe_allow_html=True)
    st.markdown('<div class="tip">Upload a photo of any meal — FitFuel estimates calories, macros, and tells you how it fits your plan.</div>', unsafe_allow_html=True)

    uploaded = st.file_uploader("Drop a meal photo here", type=["jpg", "jpeg", "png", "webp"], key="meal_photo")

    if uploaded:
        st.image(uploaded, caption="Your meal", use_container_width=False, width=380)

        snap_goal = st.selectbox("What's your current goal?", [
            "Lose weight / reduce fat", "Build muscle / gain strength",
            "Maintain weight", "Improve endurance",
        ], key="snap_goal")

        if st.button("🔍 Analyze This Meal", key="snap_btn"):
            img_bytes = uploaded.read()
            b64 = base64.standard_b64encode(img_bytes).decode("utf-8")
            ext = uploaded.type  # e.g. image/jpeg

            snap_prompt = f"""
Analyze this meal photo carefully.

User's goal: {snap_goal}
User's diet type: {diet_type}
User's daily budget context: {budget}

Provide:

## 🍽️ What I See
List every identifiable food item and estimated portion size.

## 📊 Nutritional Estimate
| Nutrient | Amount |
|---|---|
| Calories | ~ X kcal |
| Protein | ~ X g |
| Carbohydrates | ~ X g |
| Fats | ~ X g |
| Fibre | ~ X g |

(Give a range if uncertain, e.g. 380–420 kcal)

## ✅ Goal Fit Score
Rate 1–10 for the user's goal ({snap_goal}) and explain why in 2 sentences.

## 💡 Smart Swaps
2–3 specific ingredient swaps to make this meal better for their goal, keeping it culturally appropriate.

## ⏰ Best Time to Eat This
Pre-workout / post-workout / breakfast / dinner — and why.

Be specific and practical. If you cannot identify the meal clearly, say so honestly.
"""
            _configure()
            with st.spinner("Analysing your meal..."):
                model = genai.GenerativeModel(
                    model_name="gemini-3.1-flash-lite",
                    system_instruction=SYSTEM,
                )
                image_part = {"mime_type": ext, "data": b64}
                resp = model.generate_content(
                    [image_part, snap_prompt],
                    generation_config=genai.GenerationConfig(max_output_tokens=1200),
                )
            result = resp.text

            st.markdown(f'<div class="snap-result">{result}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="tip">📷 Tip: works best with natural light, single plate, top-down angle.</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# 💬  FEATURE 3 – PLAN CHAT
# ══════════════════════════════════════════════════════════════════════════════
with tab_chat:
    st.markdown('<div class="sec-head"><div class="bar"></div><h2>💬 Plan Chat</h2></div>', unsafe_allow_html=True)
    st.markdown('<div class="tip">Ask anything about your plan. FitFuel knows your full profile and remembers this conversation.</div>', unsafe_allow_html=True)

    plan_context = "\n\n---\n\n".join(filter(None, [
        f"WORKOUT PLAN:\n{st.session_state['workout']}" if st.session_state['workout'] else "",
        f"DIET PLAN:\n{st.session_state['diet']}" if st.session_state['diet'] else "",
        f"WELLNESS GUIDE:\n{st.session_state['tips']}" if st.session_state['tips'] else "",
    ])) or "No plans created yet — but I can still answer general fitness questions."

    chat_system = (
        SYSTEM + "\n\n"
        "You have access to the user's full profile and generated plans below. "
        "Reference them specifically in your answers. Keep replies concise (2–4 paragraphs max). "
        "Be conversational, warm, and practical.\n\n"
        f"USER PROFILE:\n{user_profile_str()}\n\n"
        f"GENERATED PLANS:\n{plan_context}"
    )

    # Render history
    if st.session_state["chat_history"]:
        st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)
        for msg in st.session_state["chat_history"]:
            css_class = "user" if msg["role"] == "user" else "ai"
            st.markdown(f'<div class="bubble {css_class}">{msg["content"]}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="tip">
        Try asking:<br>
        • <em>"Can I swap push-ups for something easier on my wrists?"</em><br>
        • <em>"What should I eat before a 7am workout?"</em><br>
        • <em>"My plan says Day 3 is rest — can I do something light instead?"</em>
        </div>
        """, unsafe_allow_html=True)

    # Input row
    chat_col1, chat_col2 = st.columns([5, 1])
    with chat_col1:
        user_msg = st.text_input("Message FitFuel…", key="chat_input", label_visibility="collapsed",
                                  placeholder="Ask anything about your plan…")
    with chat_col2:
        send_btn = st.button("Send →", key="chat_send")

    if send_btn and user_msg.strip():
        st.session_state["chat_history"].append({"role": "user", "content": user_msg})

        # Build messages for API (last 10 turns max)
        api_messages = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state["chat_history"][-10:]
        ]

        ai_placeholder = st.empty()
        reply = simple_stream(ai_placeholder, api_messages, system=chat_system)
        st.session_state["chat_history"].append({"role": "assistant", "content": reply})
        st.rerun()

    if st.session_state["chat_history"]:
        if st.button("🗑️ Clear chat", key="clear_chat"):
            st.session_state["chat_history"] = []
            st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# 📊  FEATURE 4 – PROGRESS CHECK-IN
# ══════════════════════════════════════════════════════════════════════════════
with tab_progress:
    st.markdown('<div class="sec-head"><div class="bar"></div><h2>📊 Weekly Progress Check-in</h2></div>', unsafe_allow_html=True)
    st.markdown('<div class="tip">Tell FitFuel how your week went &mdash; it will adapt next week plan based on what worked.</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        workouts_done = st.slider("Workouts completed this week", 0, 7, 3, key="prog_workouts")
        energy_level  = st.select_slider("Average energy level", ["Very low", "Low", "Moderate", "High", "Very high"], value="Moderate", key="prog_energy")
        soreness      = st.select_slider("Muscle soreness level", ["None", "Mild", "Moderate", "Intense", "Too intense"], value="Mild", key="prog_soreness")
    with c2:
        diet_adherence = st.slider("Diet adherence (%)", 0, 100, 70, step=5, key="prog_diet")
        sleep_quality  = st.select_slider("Sleep quality", ["Poor", "Fair", "Good", "Excellent"], value="Good", key="prog_sleep")
        current_weight = st.number_input("Current weight (kg) — optional", 0.0, 200.0, 0.0, step=0.5, key="prog_weight")

    prog_wins  = st.text_area("🏆 What went well this week?", placeholder="e.g. Hit all 4 workouts, meal prepped on Sunday…", height=70, key="prog_wins")
    prog_struggles = st.text_area("😓 What was hard or skipped?", placeholder="e.g. Missed leg day, ate out 3 times, no energy on Thursday…", height=70, key="prog_struggles")
    prog_notes = st.text_area("💬 Anything else? (injuries, mood, life events)", placeholder="e.g. Had exams, slept 5hrs, knee was sore…", height=70, key="prog_notes")

    if st.button("📊 Generate Adapted Plan for Next Week", key="prog_btn"):
        weight_note = f"Current weight: {current_weight} kg (started at {weight} kg, change: {current_weight - weight:+.1f} kg)" if current_weight > 0 else "No weight update provided."

        progress_prompt = f"""
{user_profile_str()}

WEEKLY CHECK-IN DATA
====================
Workouts completed : {workouts_done}/7
Energy level       : {energy_level}
Soreness level     : {soreness}
Diet adherence     : {diet_adherence}%
Sleep quality      : {sleep_quality}
{weight_note}

What went well    : {prog_wins or 'Not specified'}
What was hard     : {prog_struggles or 'Not specified'}
Other notes       : {prog_notes or 'None'}

PREVIOUS PLANS
==============
{st.session_state.get('workout', 'No workout plan created yet.')}

TASK
====
Based on the check-in data above, generate an ADAPTED PLAN for next week.

## 📈 Progress Assessment
Analyse this week's data honestly. What's going well? What needs adjustment?
If weight was provided, comment on the trend.

## 🔄 What Changes for Next Week

### Workout Adjustments
- If soreness is intense: reduce volume, add recovery day
- If energy is low: lighter sessions, focus on form
- If workouts were missed: identify why and restructure schedule
List specific changes to exercises, volume, or schedule.

### Diet Adjustments
- If adherence < 70%: simplify meals, identify problem meals
- If energy is low: adjust carb timing or calories
List specific meal or calorie changes.

## 🗓️ Next Week's Workout Schedule
A concise 7-day table with the adjustments applied.

## 🥗 Next Week's Meal Focus
3 specific dietary tweaks to implement.

## 🎯 This Week's Focus Targets
3 measurable mini-goals for next week (e.g. "Hit 4/4 workouts", "Prep lunch 5 days").

Be honest, practical, and encouraging. Acknowledge what's working.
"""
        with st.spinner("Analysing your week and adapting your plan…"):
            ph = st.empty()
            stream_into(ph, progress_prompt)

# ══════════════════════════════════════════════════════════════════════════════
# 🔄  FEATURE 5 – INGREDIENT SWAP
# ══════════════════════════════════════════════════════════════════════════════
with tab_swap:
    st.markdown('<div class="sec-head"><div class="bar"></div><h2>🔄 Ingredient Swap</h2></div>', unsafe_allow_html=True)
    st.markdown("<div class='tip'>Type what is actually in your kitchen &mdash; FitFuel remixes your meal plan around what you have right now.</div>", unsafe_allow_html=True)

    swap_col1, swap_col2 = st.columns([3, 2])

    with swap_col1:
        available_ingredients = st.text_area(
            "What ingredients do you have?",
            placeholder="e.g. rice, dal, onion, garlic, tomatoes, eggs, paneer, banana, oats, peanut butter, curd...",
            height=120,
            key="swap_ingredients",
            label_visibility="collapsed",
        )
        st.caption("List everything — even condiments, spices, and half-empty packets count.")

    with swap_col2:
        st.markdown("**Common pantry items:**")
        pantry_tags = ["Rice", "Dal", "Oats", "Eggs", "Paneer", "Curd", "Banana", "Roti", "Rajma", "Chana", "Peanut butter", "Milk", "Spinach", "Potatoes", "Onion/Tomato"]
        st.markdown(" ".join([f'<span class="ing-tag">{t}</span>' for t in pantry_tags]), unsafe_allow_html=True)

    swap_meal = st.selectbox("Generate plan for…", [
        "Full day (all meals)",
        "Breakfast only",
        "Lunch only",
        "Dinner only",
        "Quick snacks / pre-workout",
    ], key="swap_meal")

    swap_time = st.selectbox("Cooking time available", [
        "5–10 min (no-cook / microwave only)",
        "10–20 min",
        "20–40 min",
        "40+ min",
    ], key="swap_time")

    if st.button("🔄 Remix My Meals", key="swap_btn"):
        if not available_ingredients.strip():
            st.warning("Please list at least a few ingredients first.")
        else:
            swap_prompt = f"""
{user_profile_str()}

AVAILABLE INGREDIENTS
=====================
{available_ingredients}

TASK: {swap_meal}
Cooking time available: {swap_time}
Diet type: {diet_type}
Allergies: {allergies or 'None'}
Goal: {primary_goal}
Budget preference: {budget}

Generate a MEAL PLAN using ONLY the listed ingredients (or ingredients likely available alongside them in a student kitchen — basic spices, oil, water are assumed).

## 🧑‍🍳 Your Ingredient-Based Meal Plan

For each meal in scope ({swap_meal}), provide:
### [Meal Name]
**Recipe:** Step-by-step (max 5 steps, clear and simple)
**Time:** X minutes
**Nutrition:** ~X kcal | Protein: Xg | Carbs: Xg | Fats: Xg
**Why it works for your goal:** 1 sentence

## 💡 Ingredient Stretch Tips
2–3 ways to make these ingredients last longer or go further this week.

## 🛒 One Smart Addition
The single most useful ingredient to buy (under ₹50) that would unlock 3+ more meals from what they already have.

Keep recipes genuinely simple — hostel-kitchen level. No fancy equipment assumed.
"""
            with st.spinner("Remixing your meals from what's in your kitchen…"):
                ph = st.empty()
                stream_into(ph, swap_prompt)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<br><hr style="border-color:#2A2F3A;">
<p style="text-align:center; color:#4B5563; font-size:.8rem; font-family:'Space Mono',monospace;">
  FitFuel · Not a substitute for medical advice
</p>
""", unsafe_allow_html=True)