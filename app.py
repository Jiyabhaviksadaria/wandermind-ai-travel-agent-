import streamlit as st
import os, re, requests
from dotenv import load_dotenv
from agent import get_travel_agent

load_dotenv()

st.set_page_config(
    page_title="WanderMind AI",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session State ─────────────────────────────────────────────────────────────
for k, v in {
    "saved_trips": [], "result": None, "sections": {},
    "last_query": {}, "dest_fill": "Goa", "packing_checks": {},
    "dark_mode": True,
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Parsers ───────────────────────────────────────────────────────────────────
def parse_sections(text):
    s = {}
    for m in re.finditer(r'\[([A-Z_]+)\](.*?)\[/\1\]', text, re.DOTALL):
        s[m.group(1)] = m.group(2).strip()
    if not s:
        s["OVERVIEW"] = text
    return s

def parse_flights(text):
    flights = []
    for line in text.strip().splitlines():
        line = line.strip().lstrip("- ")
        if not line:
            continue
        f = {}
        for part in line.split("|"):
            if ":" in part:
                k, v = part.split(":", 1)
                f[k.strip()] = v.strip()
        if f:
            flights.append(f)
    return flights

def parse_hotels(text):
    hotels = []
    for line in text.strip().splitlines():
        line = line.strip().lstrip("- ")
        if not line:
            continue
        h = {}
        for part in line.split("|"):
            if ":" in part:
                k, v = part.split(":", 1)
                h[k.strip()] = v.strip()
        if h:
            hotels.append(h)
    return hotels

def parse_budget(text):
    budget = {}
    for line in text.strip().splitlines():
        m = re.search(r'(.+?):\s*[₹$]?\s*([\d,]+)', line)
        if m:
            label = m.group(1).strip()
            val = int(m.group(2).replace(",", ""))
            if label.lower() not in ("total", "grand total") and val > 0:
                budget[label] = val
    return budget

def parse_packing(text):
    cats = {}
    for line in text.strip().splitlines():
        line = line.strip()
        if ":" in line and not line.startswith("-"):
            k, v = line.split(":", 1)
            cats[k.strip()] = [i.strip() for i in v.split(",") if i.strip()]
    return cats

def parse_days(text):
    days = []
    for block in re.split(r'(?=Day \d+)', text.strip()):
        block = block.strip()
        if not block.lower().startswith("day"):
            continue
        lines = block.splitlines()
        tip = ""
        acts = []
        for l in lines[1:]:
            l = l.strip()
            if l.lower().startswith("tip:"):
                tip = l[4:].strip()
            elif l.startswith(("-", "•", "*")):
                acts.append(l.lstrip("-•* ").strip())
            elif l:
                acts.append(l)
        days.append({"title": lines[0].strip(), "activities": acts, "tip": tip})
    return days

def parse_tips(text):
    tips = []
    for line in text.strip().splitlines():
        line = re.sub(r"^\d+\.\s*|-\s*", "", line).strip()
        if line:
            tips.append(line)
    return tips[:5]

def get_rate(currency):
    try:
        r = requests.get("https://api.exchangerate-api.com/v4/latest/INR", timeout=4)
        return r.json().get("rates", {}).get(currency, 1.0)
    except:
        return 1.0

def stars(n):
    try:
        n = int(str(n).split(".")[0])
    except:
        n = 3
    return "⭐" * min(n, 5)


# ── CSS Injection ─────────────────────────────────────────────────────────────
def inject_css():
    dm = st.session_state.dark_mode
    bg   = "#080d1a"      if dm else "#f0f4ff"
    card = "rgba(255,255,255,0.07)" if dm else "rgba(255,255,255,0.92)"
    card2= "rgba(255,255,255,0.04)" if dm else "rgba(240,248,255,0.95)"
    bord = "rgba(255,255,255,0.12)" if dm else "rgba(0,100,200,0.14)"
    txt  = "#e8f0ff"      if dm else "#0d2d4a"
    dim  = "rgba(232,240,255,0.55)" if dm else "#6b8aaa"
    sb   = "rgba(8,13,26,0.96)"     if dm else "rgba(240,244,255,0.98)"

    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&family=Sora:wght@400;600;700;800&display=swap');
*{{box-sizing:border-box;}}
html,body,[class*="css"]{{font-family:'Poppins',sans-serif!important;background:{bg}!important;color:{txt}!important;}}
.stApp{{background:{bg}!important;}}
#MainMenu,footer,header{{visibility:hidden;}}
.block-container{{padding:0!important;max-width:100%!important;}}
[data-testid="stSidebar"]{{background:{sb}!important;border-right:1px solid {bord}!important;}}
[data-testid="stSidebar"] *{{color:{txt}!important;}}
.stTabs [data-baseweb="tab-list"]{{background:{card}!important;border-radius:16px!important;padding:6px!important;border:1px solid {bord}!important;backdrop-filter:blur(20px)!important;gap:4px!important;}}
.stTabs [data-baseweb="tab"]{{background:transparent!important;color:{dim}!important;border-radius:12px!important;font-weight:600!important;font-size:13px!important;padding:8px 16px!important;border:none!important;transition:all .25s!important;}}
.stTabs [aria-selected="true"]{{background:linear-gradient(135deg,#00d4ff,#7b2ff7)!important;color:white!important;box-shadow:0 4px 20px rgba(0,212,255,.3)!important;}}
.stTabs [data-baseweb="tab-panel"]{{padding:20px 0 0!important;}}
.streamlit-expanderHeader{{background:{card}!important;border-radius:14px!important;border:1px solid {bord}!important;color:{txt}!important;font-weight:600!important;backdrop-filter:blur(20px)!important;padding:14px 20px!important;}}
.streamlit-expanderContent{{background:{card2}!important;border:1px solid {bord}!important;border-top:none!important;border-radius:0 0 14px 14px!important;padding:16px 20px!important;color:{txt}!important;}}
div[data-testid="stButton"]>button{{background:linear-gradient(135deg,#00d4ff,#7b2ff7)!important;color:white!important;border:none!important;border-radius:14px!important;padding:14px 28px!important;font-size:15px!important;font-weight:700!important;font-family:'Poppins',sans-serif!important;box-shadow:0 8px 30px rgba(0,212,255,.25)!important;transition:all .3s!important;width:100%!important;height:auto!important;}}
div[data-testid="stButton"]>button:hover{{box-shadow:0 12px 40px rgba(0,212,255,.45)!important;transform:translateY(-2px)!important;}}
.stTextInput>div>div>input,.stNumberInput>div>div>input{{background:{card2}!important;border:1px solid {bord}!important;border-radius:12px!important;color:{txt}!important;}}
.stTextInput>div>div>input:focus{{border-color:#00d4ff!important;box-shadow:0 0 0 3px rgba(0,212,255,.15)!important;}}
.stSelectbox>div>div{{background:{card2}!important;border:1px solid {bord}!important;border-radius:12px!important;color:{txt}!important;}}
[data-testid="stDownloadButton"] button{{background:transparent!important;border:1px solid #00d4ff!important;color:#00d4ff!important;border-radius:10px!important;font-weight:600!important;width:auto!important;}}
.stCheckbox label{{color:{txt}!important;font-size:14px!important;}}
[data-testid="stMetric"]{{background:{card}!important;border:1px solid {bord}!important;border-radius:16px!important;padding:16px!important;backdrop-filter:blur(20px)!important;}}
[data-testid="stMetricLabel"]{{color:{dim}!important;}}
[data-testid="stMetricValue"]{{color:{txt}!important;font-weight:800!important;}}
.stAlert{{border-radius:14px!important;}}
::-webkit-scrollbar{{width:5px;height:5px;}}
::-webkit-scrollbar-thumb{{background:#00d4ff40;border-radius:10px;}}

.wm-hero{{min-height:460px;display:flex;align-items:center;background:linear-gradient(135deg,rgba(0,20,60,.92) 0%,rgba(0,100,180,.75) 50%,rgba(123,47,247,.5) 100%),url('https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=1800&q=80') center/cover;padding:60px 60px 80px;border-radius:0 0 50px 50px;position:relative;overflow:hidden;box-shadow:0 20px 80px rgba(0,212,255,.12);}}
.wm-badge{{display:inline-flex;align-items:center;gap:8px;background:rgba(0,212,255,.15);backdrop-filter:blur(10px);border:1px solid rgba(0,212,255,.3);color:#00d4ff;padding:8px 18px;border-radius:50px;font-size:13px;font-weight:600;margin-bottom:20px;}}
.wm-dot{{width:8px;height:8px;border-radius:50%;background:#ff6b35;display:inline-block;animation:blink 1.4s ease-in-out infinite;}}
@keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:.2}}}}
.wm-h1{{font-family:'Sora',sans-serif;font-size:clamp(34px,5vw,64px);font-weight:800;color:#fff;line-height:1.1;text-shadow:0 4px 24px rgba(0,0,0,.4);margin-bottom:18px;}}
.wm-accent{{color:#00d4ff;}}
.wm-sub{{color:rgba(255,255,255,.82);font-size:17px;max-width:520px;line-height:1.65;margin-bottom:32px;}}
.wm-stats{{display:flex;gap:16px;flex-wrap:wrap;}}
.wm-pill{{background:rgba(255,255,255,.12);backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,.2);color:#fff;padding:12px 20px;border-radius:18px;display:flex;flex-direction:column;align-items:center;min-width:88px;}}
.wm-num{{font-size:20px;font-weight:800;line-height:1;}}
.wm-lbl{{font-size:10px;opacity:.7;letter-spacing:.5px;text-transform:uppercase;margin-top:4px;}}
.wm-imgs{{position:absolute;right:50px;top:30px;display:flex;flex-direction:column;gap:14px;}}
.wm-img{{width:150px;height:150px;border-radius:50%;object-fit:cover;border:4px solid rgba(255,255,255,.7);box-shadow:0 10px 40px rgba(0,0,0,.4);}}
.wm-img-sm{{width:118px;height:118px;margin-left:38px;}}
.wm-card{{background:{card};border-radius:26px;box-shadow:0 16px 60px rgba(0,212,255,.08);padding:32px 36px 26px;border:1px solid {bord};max-width:1060px;margin:-32px auto 0;position:relative;z-index:10;backdrop-filter:blur(20px);}}
.wm-card h2{{font-family:'Sora',sans-serif;font-size:21px;font-weight:800;color:{txt};margin-bottom:4px;}}
.wm-card-sub{{color:{dim};font-size:13px;margin-bottom:22px;}}
.glass-card{{background:{card};border:1px solid {bord};border-radius:20px;padding:22px;backdrop-filter:blur(20px);margin-bottom:14px;transition:transform .3s,box-shadow .3s;}}
.glass-card:hover{{transform:translateY(-4px);box-shadow:0 14px 40px rgba(0,212,255,.1);}}
.badge{{display:inline-block;padding:4px 12px;border-radius:50px;font-size:11px;font-weight:700;letter-spacing:.4px;text-transform:uppercase;}}
.badge-blue{{background:rgba(0,212,255,.15);color:#00d4ff;border:1px solid rgba(0,212,255,.3);}}
.badge-orange{{background:rgba(255,107,53,.15);color:#ff6b35;border:1px solid rgba(255,107,53,.3);}}
.badge-green{{background:rgba(0,230,118,.15);color:#00e676;border:1px solid rgba(0,230,118,.3);}}
.badge-purple{{background:rgba(123,47,247,.2);color:#b388ff;border:1px solid rgba(123,47,247,.3);}}
.dest-card{{border-radius:18px;overflow:hidden;position:relative;height:130px;cursor:pointer;box-shadow:0 8px 30px rgba(0,0,0,.35);transition:transform .3s;flex:0 0 160px;}}
.dest-card:hover{{transform:scale(1.04);}}
.dest-card img{{width:100%;height:100%;object-fit:cover;}}
.dest-overlay{{position:absolute;inset:0;background:linear-gradient(180deg,transparent 30%,rgba(0,0,0,.75) 100%);display:flex;align-items:flex-end;padding:12px;}}
.dest-name{{color:#fff;font-weight:700;font-size:14px;}}
.feat-row{{display:flex;gap:14px;padding:0 24px 48px;max-width:1100px;margin:36px auto 0;flex-wrap:wrap;}}
.feat-box{{flex:1;min-width:160px;background:{card};border-radius:18px;padding:24px 18px;text-align:center;box-shadow:0 6px 24px rgba(0,0,0,.15);border:1px solid {bord};backdrop-filter:blur(16px);transition:transform .3s;}}
.feat-box:hover{{transform:translateY(-5px);}}
.feat-icon{{font-size:32px;margin-bottom:10px;display:block;}}
.feat-name{{font-weight:700;font-size:13px;color:{txt};margin-bottom:5px;}}
.feat-desc{{font-size:11px;color:{dim};line-height:1.5;}}
.section-wrap{{max-width:1060px;margin:0 auto;padding:0 24px;}}
.result-hdr{{display:flex;align-items:center;gap:12px;background:linear-gradient(135deg,#00d4ff,#7b2ff7);color:#fff;border-radius:18px;padding:18px 24px;margin-bottom:18px;font-family:'Sora',sans-serif;font-size:18px;font-weight:700;}}
.tip-card{{background:linear-gradient(135deg,rgba(0,212,255,.1),rgba(123,47,247,.1));border:1px solid rgba(0,212,255,.2);border-radius:16px;padding:16px 20px;margin-bottom:10px;display:flex;gap:12px;align-items:flex-start;}}
.tip-num{{width:28px;height:28px;border-radius:50%;background:linear-gradient(135deg,#00d4ff,#7b2ff7);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:13px;flex-shrink:0;margin-top:2px;}}
.pack-item{{display:inline-flex;align-items:center;gap:6px;background:{card};border:1px solid {bord};border-radius:8px;padding:5px 12px;margin:4px;font-size:13px;color:{txt};}}
.map-frame{{border-radius:16px;overflow:hidden;border:1px solid {bord};}}
.vis-card{{background:linear-gradient(135deg,rgba(123,47,247,.12),rgba(0,212,255,.08));border:1px solid rgba(123,47,247,.25);border-radius:18px;padding:22px;}}
.act-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;padding:0 24px 56px;max-width:1100px;margin:0 auto;}}
.act-card{{border-radius:20px;overflow:hidden;position:relative;height:240px;box-shadow:0 8px 30px rgba(0,0,0,.3);}}
.act-card img{{width:100%;height:100%;object-fit:cover;transition:transform .5s;}}
.act-card:hover img{{transform:scale(1.08);}}
.act-over{{position:absolute;inset:0;background:linear-gradient(180deg,transparent 35%,rgba(0,0,0,.82) 100%);display:flex;flex-direction:column;justify-content:flex-end;padding:18px;}}
.act-tag{{display:inline-block;background:rgba(255,107,53,.85);color:#fff;font-size:10px;font-weight:700;padding:3px 10px;border-radius:50px;margin-bottom:7px;text-transform:uppercase;}}
.act-name{{color:#fff;font-size:16px;font-weight:700;}}
.sb-trip{{background:{card};border:1px solid {bord};border-radius:14px;padding:14px;margin-bottom:10px;cursor:pointer;transition:border-color .25s;}}
.sb-trip:hover{{border-color:#00d4ff;}}
</style>""", unsafe_allow_html=True)


# ── MAIN APP ──────────────────────────────────────────────────────────────────
inject_css()

DESTINATIONS = [
    {"name":"Goa","img":"https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=400&q=80"},
    {"name":"Manali","img":"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=400&q=80"},
    {"name":"Jaipur","img":"https://images.unsplash.com/photo-1477587458883-47145ed94245?auto=format&fit=crop&w=400&q=80"},
    {"name":"Kerala","img":"https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=400&q=80"},
    {"name":"Bali","img":"https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=400&q=80"},
    {"name":"Bangkok","img":"https://images.unsplash.com/photo-1508009603885-50cf7c579365?auto=format&fit=crop&w=400&q=80"},
    {"name":"Dubai","img":"https://images.unsplash.com/photo-1512453979798-5ea266f8880c?auto=format&fit=crop&w=400&q=80"},
]

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    dm_new = st.toggle("🌙 Dark Mode", value=st.session_state.dark_mode)
    if dm_new != st.session_state.dark_mode:
        st.session_state.dark_mode = dm_new
        st.rerun()

    st.markdown("---")
    st.markdown("### 💱 Currency Converter")
    amount = st.number_input("Amount (₹ INR)", value=10000, step=500)
    currency = st.selectbox("Convert to", ["USD","EUR","GBP","AED","SGD","THB","JPY"])
    if st.button("Convert", key="conv_btn"):
        rate = get_rate(currency)
        st.success(f"₹{amount:,} = **{round(amount*rate,2):,} {currency}**")

    st.markdown("---")
    st.markdown("### 📁 Saved Trips")
    if st.session_state.saved_trips:
        for trip in st.session_state.saved_trips:
            st.markdown(f"""<div class="sb-trip">
                <b>✈️ {trip['origin']} → {trip['dest']}</b><br>
                <small style="opacity:.6">{trip['days']}d · {trip['budget']} · {trip['date']}</small>
            </div>""", unsafe_allow_html=True)
        if st.button("🗑️ Clear Saved"):
            st.session_state.saved_trips = []
            st.rerun()
    else:
        st.caption("No saved trips yet.")

# ── HERO ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="wm-hero">
    <div class="wm-imgs">
        <img class="wm-img" src="https://images.unsplash.com/photo-1506905925346-21bda4d32df4?auto=format&fit=crop&w=400&q=80">
        <img class="wm-img wm-img-sm" src="https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?auto=format&fit=crop&w=350&q=80">
    </div>
    <div>
        <div class="wm-badge"><span class="wm-dot"></span>🌊 AI-Powered Travel Intelligence</div>
        <h1 class="wm-h1">Plan Your Next<br><span class="wm-accent">Epic Adventure</span></h1>
        <p class="wm-sub">WanderMind AI autonomously searches flights, hotels, attractions
        and live weather to craft your perfect itinerary in seconds.</p>
        <div class="wm-stats">
            <div class="wm-pill"><span class="wm-num">300+</span><span class="wm-lbl">Destinations</span></div>
            <div class="wm-pill"><span class="wm-num">25K+</span><span class="wm-lbl">Travelers</span></div>
            <div class="wm-pill"><span class="wm-num">4.9⭐</span><span class="wm-lbl">Rating</span></div>
        </div>
    </div>
</div>""", unsafe_allow_html=True)

# ── PLANNER CARD ──────────────────────────────────────────────────────────────
st.markdown('<div class="wm-card"><h2>🗺️ Build Your Itinerary</h2><p class="wm-card-sub">Click a destination or type your own, then hit Generate.</p>', unsafe_allow_html=True)

dest_html = '<div style="display:flex;gap:12px;overflow-x:auto;padding-bottom:12px;margin-bottom:20px;">'
for d in DESTINATIONS:
    dest_html += f'<div class="dest-card"><img src="{d["img"]}"><div class="dest-overlay"><span class="dest-name">{d["name"]}</span></div></div>'
dest_html += "</div>"
st.markdown(dest_html, unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns([2, 2, 1, 1])
with c1:
    origin = st.text_input("✈️ Departing From", value="Delhi")
with c2:
    destination = st.text_input("📍 Going To", value="Goa")
with c3:
    duration = st.selectbox("🗓️ Days", [3, 5, 7, 10, 14])
with c4:
    budget_pref = st.selectbox("💰 Budget", ["Budget","Mid-Range","Luxury"])

st.markdown("<br>", unsafe_allow_html=True)
plan_btn = st.button("🚀  Generate My AI Itinerary")
st.markdown("</div>", unsafe_allow_html=True)

# ── LANDING (no result yet) ───────────────────────────────────────────────────
if not plan_btn and st.session_state.result is None:
    st.markdown("""
    <div class="feat-row">
        <div class="feat-box"><span class="feat-icon">🤖</span><div class="feat-name">Agentic AI</div><div class="feat-desc">LangGraph ReAct agent that calls tools autonomously to build your plan.</div></div>
        <div class="feat-box"><span class="feat-icon">🛫</span><div class="feat-name">Flight Cards</div><div class="feat-desc">Best price badge, airline, stops, and duration at a glance.</div></div>
        <div class="feat-box"><span class="feat-icon">🏨</span><div class="feat-name">Hotel Cards</div><div class="feat-desc">Star-rated hotel recommendations filtered to your budget.</div></div>
        <div class="feat-box"><span class="feat-icon">📊</span><div class="feat-name">Budget Chart</div><div class="feat-desc">Interactive pie chart breaking down your full trip spend.</div></div>
        <div class="feat-box"><span class="feat-icon">🎒</span><div class="feat-name">Packing List</div><div class="feat-desc">AI packing checklist by category with interactive checkboxes.</div></div>
        <div class="feat-box"><span class="feat-icon">🗺️</span><div class="feat-name">Live Map</div><div class="feat-desc">Embedded Google Map of your destination.</div></div>
    </div>
    <div class="act-grid">
        <div class="act-card"><img src="https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=700&q=80"><div class="act-over"><span class="act-tag">Relaxation</span><span class="act-name">Beach Escapes</span></div></div>
        <div class="act-card"><img src="https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=700&q=80"><div class="act-over"><span class="act-tag">Adventure</span><span class="act-name">Mountain Treks</span></div></div>
        <div class="act-card"><img src="https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?auto=format&fit=crop&w=700&q=80"><div class="act-over"><span class="act-tag">Culture</span><span class="act-name">Heritage Tours</span></div></div>
        <div class="act-card"><img src="https://images.unsplash.com/photo-1514282401047-d79a71a590e8?auto=format&fit=crop&w=700&q=80"><div class="act-over"><span class="act-tag">Luxury</span><span class="act-name">Island Resorts</span></div></div>
    </div>""", unsafe_allow_html=True)

# ── STRUCTURED PROMPT ─────────────────────────────────────────────────────────
PROMPT = """Plan a {days}-day {budget} trip from {origin} to {dest}.
Reply ONLY using these exact section tags:

[OVERVIEW]
2-3 sentence trip summary.
[/OVERVIEW]

[FLIGHTS]
- Airline: IndiGo | Route: {origin} to {dest} | Duration: 2h 30m | Price: ₹4,500 | Stops: Direct | Type: Economy
- Airline: Air India | Route: {origin} to {dest} | Duration: 3h 10m | Price: ₹3,800 | Stops: 1 Stop | Type: Economy
[/FLIGHTS]

[HOTELS]
- Name: Grand Resort | Stars: 4 | Type: Resort | Location: Beach Road | Price: ₹4,500/night | Total: ₹{t1}
- Name: Budget Inn | Stars: 3 | Type: Hotel | Location: City Centre | Price: ₹2,200/night | Total: ₹{t2}
[/HOTELS]

[ITINERARY]
Day 1: Arrival & City Tour
- Visit landmark 1
- Explore market
- Sunset at viewpoint
Tip: Insider tip for day 1

Day 2: Adventure Day
- Activity 1
- Activity 2
Tip: Tip for day 2
[/ITINERARY]

[BUDGET]
Flights: ₹4,500
Hotels: ₹13,500
Food: ₹3,000
Activities: ₹2,000
Transport: ₹1,500
Miscellaneous: ₹1,000
[/BUDGET]

[PACKING]
Clothing: T-shirts, Shorts, Light jacket, Sandals
Essentials: Sunscreen, Sunglasses, Insect repellent, First-aid kit
Tech: Phone charger, Power bank, Camera
Documents: ID card, Hotel booking, Flight ticket, Travel insurance
[/PACKING]

[TIPS]
1. Best season: tip about ideal time to visit
2. Local food: must-try dish and where to get it
3. Transport: how to get around cheaply
4. Safety: key safety or cultural tip
5. Savings: money-saving trick specific to {dest}
[/TIPS]

[VISA]
Visa and entry requirements for Indian citizens visiting {dest}. Include visa type, documents needed, and processing time if applicable.
[/VISA]"""

# ── AI EXECUTION ──────────────────────────────────────────────────────────────
if plan_btn:
    st.session_state.last_query = {"origin":origin,"dest":destination,"days":duration,"budget":budget_pref}
    query = PROMPT.format(days=duration, budget=budget_pref.lower(), origin=origin, dest=destination,
                          t1=f"{4500*duration:,}", t2=f"{2200*duration:,}")
    with st.spinner(f"✨ Crafting your {duration}-day adventure to {destination}…"):
        try:
            if not os.getenv("GROQ_API_KEY") and not os.getenv("GEMINI_API_KEY"):
                st.error("⚠️ No API key found. Add GROQ_API_KEY to .env")
                st.stop()
            agent = get_travel_agent()
            resp = agent.invoke({"messages": [("user", query)]})
            raw = resp["messages"][-1].content
            st.session_state.result = raw
            st.session_state.sections = parse_sections(raw)
            import datetime
            st.session_state.saved_trips.append({
                "origin":origin,"dest":destination,"days":duration,
                "budget":budget_pref,"date":datetime.datetime.now().strftime("%d %b %Y"),"raw":raw
            })
            st.rerun()
        except Exception as e:
            st.error(f"❌ Error: {e}")
            st.stop()

# ── RESULTS TABS ──────────────────────────────────────────────────────────────
if st.session_state.result:
    secs = st.session_state.sections
    q    = st.session_state.last_query

    st.markdown(f'<div class="section-wrap"><div class="result-hdr">🌍 {q.get("days","?")}–Day · {q.get("origin","?")} → {q.get("dest","?")} · {q.get("budget","?")}</div></div>', unsafe_allow_html=True)

    tabs = st.tabs(["🗺️ Overview","✈️ Flights","🏨 Hotels","📅 Itinerary","💰 Budget","🎒 Packing","💡 Tips","🛂 Visa","🗺️ Map"])

    # Overview
    with tabs[0]:
        c1,c2,c3 = st.columns(3)
        c1.metric("🗓️ Duration", f"{q.get('days','?')} Days")
        c2.metric("💰 Budget", q.get("budget","?"))
        c3.metric("📍 Destination", q.get("dest","?"))
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f'<div class="glass-card"><p style="font-size:16px;line-height:1.8">{secs.get("OVERVIEW","No overview available.")}</p></div>', unsafe_allow_html=True)
        col1, col2 = st.columns([1,3])
        with col1:
            st.download_button("📥 Download .txt", data=st.session_state.result,
                file_name=f"{q.get('origin','trip')}_to_{q.get('dest','dest')}_{q.get('days','?')}d.txt", mime="text/plain")
        with col2:
            if st.button("🗑️ Clear & Start Over"):
                st.session_state.result = None
                st.session_state.sections = {}
                st.rerun()

    # Flights
    with tabs[1]:
        flights = parse_flights(secs.get("FLIGHTS",""))
        if flights:
            prices = []
            for f in flights:
                p = re.sub(r'[^\d]','', f.get("Price","0"))
                prices.append(int(p) if p else 99999)
            best_idx = prices.index(min(prices))
            for i, f in enumerate(flights):
                badge = '<span class="badge badge-green" style="margin-left:8px">💚 Best Price</span>' if i==best_idx else ""
                st.markdown(f"""<div class="glass-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px">
                        <div>
                            <span style="font-size:18px;font-weight:800">✈️ {f.get('Airline','—')}</span>{badge}
                            <div style="margin-top:8px;display:flex;gap:10px;flex-wrap:wrap">
                                <span class="badge badge-blue">🗺️ {f.get('Route','—')}</span>
                                <span class="badge badge-orange">⏱️ {f.get('Duration','—')}</span>
                                <span class="badge badge-purple">🔁 {f.get('Stops','—')}</span>
                                <span class="badge badge-blue">🎫 {f.get('Type','Economy')}</span>
                            </div>
                        </div>
                        <div style="text-align:right">
                            <div style="font-size:26px;font-weight:900;color:#00d4ff">{f.get('Price','—')}</div>
                            <div style="font-size:11px;opacity:.6">per person</div>
                        </div>
                    </div>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("Flight data not parsed. Check Overview for raw output.")

    # Hotels
    with tabs[2]:
        hotels = parse_hotels(secs.get("HOTELS",""))
        if hotels:
            for h in hotels:
                st.markdown(f"""<div class="glass-card">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:12px">
                        <div>
                            <div style="font-size:18px;font-weight:800">{stars(h.get('Stars',3))} {h.get('Name','—')}</div>
                            <div style="margin-top:8px;display:flex;gap:10px;flex-wrap:wrap">
                                <span class="badge badge-purple">🏨 {h.get('Type','Hotel')}</span>
                                <span class="badge badge-blue">📍 {h.get('Location','—')}</span>
                            </div>
                        </div>
                        <div style="text-align:right">
                            <div style="font-size:22px;font-weight:900;color:#00d4ff">{h.get('Price','—')}</div>
                            <div style="font-size:12px;opacity:.6">Total: <b>{h.get('Total','—')}</b></div>
                        </div>
                    </div>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("Hotel data not parsed. Check Overview for raw output.")

    # Itinerary
    with tabs[3]:
        days_parsed = parse_days(secs.get("ITINERARY",""))
        if days_parsed:
            for idx, day in enumerate(days_parsed):
                with st.expander(f"📅 {day['title']}", expanded=(idx==0)):
                    for act in day["activities"]:
                        st.markdown(f"- {act}")
                    if day["tip"]:
                        st.markdown(f'<div class="tip-card" style="margin-top:12px"><div class="tip-num">💡</div><div><b>Insider Tip:</b> {day["tip"]}</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(secs.get("ITINERARY","No itinerary found."))

    # Budget
    with tabs[4]:
        budget_dict = parse_budget(secs.get("BUDGET",""))
        if budget_dict:
            total = sum(budget_dict.values())
            cols = st.columns(len(budget_dict))
            for col,(lbl,val) in zip(cols,budget_dict.items()):
                col.metric(lbl, f"₹{val:,}")
            st.markdown(f"<h3 style='text-align:center;margin:20px 0'>Total: <span style='color:#00d4ff'>₹{total:,}</span></h3>", unsafe_allow_html=True)
            try:
                import plotly.express as px
                fig = px.pie(names=list(budget_dict.keys()), values=list(budget_dict.values()), hole=0.45,
                             color_discrete_sequence=["#00d4ff","#7b2ff7","#ff6b35","#00e676","#ffd740","#ff4081"])
                fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                  font=dict(color="#e8f0ff",family="Poppins"), legend=dict(bgcolor="rgba(0,0,0,0)"), margin=dict(t=20,b=20))
                fig.update_traces(textfont_color="#fff", textfont_size=13)
                st.plotly_chart(fig, use_container_width=True)
            except ImportError:
                st.info("Run `pip install plotly` for pie chart")
        else:
            st.markdown(secs.get("BUDGET","No budget data."))

    # Packing
    with tabs[5]:
        pack = parse_packing(secs.get("PACKING",""))
        icons = {"Clothing":"👕","Essentials":"🧴","Tech":"📱","Documents":"📄"}
        if pack:
            for cat, items in pack.items():
                st.markdown(f"#### {icons.get(cat,'📦')} {cat}")
                cols = st.columns(3)
                for j, item in enumerate(items):
                    key = f"pack_{cat}_{j}"
                    if key not in st.session_state.packing_checks:
                        st.session_state.packing_checks[key] = False
                    st.session_state.packing_checks[key] = cols[j%3].checkbox(item, key=key)
                st.markdown("---")
        else:
            st.markdown(secs.get("PACKING","No packing list found."))

    # Tips
    with tabs[6]:
        tips = parse_tips(secs.get("TIPS",""))
        if tips:
            for i, tip in enumerate(tips, 1):
                parts = tip.split(":",1)
                title = parts[0].strip() if len(parts)>1 else f"Tip {i}"
                body  = parts[1].strip() if len(parts)>1 else tip
                st.markdown(f'<div class="tip-card"><div class="tip-num">{i}</div><div><b>{title}</b><br><span style="opacity:.8;font-size:14px">{body}</span></div></div>', unsafe_allow_html=True)
        else:
            st.markdown(secs.get("TIPS","No tips found."))

    # Visa
    with tabs[7]:
        visa = secs.get("VISA","")
        if visa:
            st.markdown(f'<div class="vis-card"><h4>🛂 Visa & Entry Requirements</h4><p style="line-height:1.8;margin-top:12px">{visa}</p></div>', unsafe_allow_html=True)
        else:
            st.info("Visa info not available.")

    # Map
    with tabs[8]:
        dest_q = q.get("dest","India").replace(" ","+")
        st.markdown(f'<div class="map-frame"><iframe width="100%" height="500" src="https://maps.google.com/maps?q={dest_q}&output=embed" frameborder="0" style="border:0;border-radius:16px" allowfullscreen></iframe></div>', unsafe_allow_html=True)
