"""
CareerPilot_AI - web app (Streamlit)

Run:  python -m streamlit run careerpilot_web.py
Developer page:  http://localhost:8501/?dev=1

HOW THIS FILE IS ORGANISED (study it in this order)
  1. Setup            imports, page settings
  2. Data             job roles, tips, quotes, pictures, credits (plain lists)
  3. Helpers          small tools used by many pages
  4. Pages            one function per page
  5. Router           decides which page to show + Back/Next buttons
"""

# ======================================================================
# 1. SETUP
# ======================================================================
import base64
import html
import json
import os
import random
import re
import time

import streamlit as st
import streamlit.components.v1 as components

from careerpilot_ai import (
    GENERAL_QUESTIONS,
    INTERVIEW_QUESTIONS,
    JOB_ROLES,
    LEARNING_PLAN,
    SYNONYMS,
    compare_with_role,
    normalize,
    parse_skills,
    pretty,
    readiness_status,
)

# This must be the first Streamlit command.
st.set_page_config(
    page_title="CareerPilot_AI",
    page_icon="images/logo.png",
    layout="wide",
)

# session_state is the app's memory. profile = None means "show the form".
if "profile" not in st.session_state:
    st.session_state["profile"] = None


# ======================================================================
# 2. DATA  (plain lists and text; change these to change the content)
# ======================================================================
EXPERIENCE_OPTIONS = ["Fresher", "1-2 years", "3-5 years", "5+ years"]

ROLE_EMOJI = {
    "Data Analyst": "📊",
    "Data Scientist": "🔬",
    "GenAI Engineer": "🤖",
    "Python Developer": "🐍",
    "Machine Learning Engineer": "⚙️",
}


# ---- Quotes shown under the page headers
ROADMAP_QUOTES = [
    "Small steps every week lead to big careers. 🚀",
    "You don't need to know everything today. Just start. 🌱",
    "A clear plan turns a dream into a job. 🎯",
]
EVALUATION_QUOTES = [
    "Testing is how good work becomes great work. 🔍",
    "A score is not a judgement. It's your next step. 📈",
    "Measure, improve, repeat. 🔁",
]
PROGRESS_QUOTES = [
    "Look how far you've come. Keep going! 🌟",
    "Every skill you learn is a win. 🏆",
    "Progress, not perfection. 🌱",
]

# ---- Small drawn pictures (SVG code, no image files needed)
MOUNTAIN = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-90 -90 185 155">
<circle cx="52" cy="-48" r="18" fill="#EF9F27"/>
<path d="M-80 55L-15 -45L50 55Z" fill="#1D9E75"/>
<path d="M-5 55L45 -10L85 55Z" fill="#0F6E56"/>
<path d="M-15 -45L-31 -20L-20 -26L-12 -18L1 -21Z" fill="#E1F5EE"/>
<rect x="-17" y="-80" width="4" height="36" fill="#888780"/>
<path d="M-13 -80L16 -70L-13 -60Z" fill="#E24B4A"/>
</svg>"""

TROPHY = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-70 -65 140 135">
<path d="M-35 -45C-75 -45 -62 5 -25 0M35 -45C75 -45 62 5 25 0" fill="none" stroke="#BA7517" stroke-width="8"/>
<path d="M-38 -55H38V-20C38 35 -38 35 -38 -20Z" fill="#EF9F27"/>
<rect x="-7" y="18" width="14" height="24" fill="#BA7517"/>
<rect x="-32" y="42" width="64" height="16" rx="4" fill="#854F0B"/>
<path d="M0 -40L6 -26L21 -25L9 -15L13 0L0 -8L-13 0L-9 -15L-21 -25L-6 -26Z" fill="#FAEEDA"/>
</svg>"""

FAIRY = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-85 -70 175 205">
<ellipse cx="-42" cy="35" rx="35" ry="22" fill="#9FE1CB"/><ellipse cx="42" cy="35" rx="35" ry="22" fill="#9FE1CB"/>
<path d="M-14 95V125M14 95V125" stroke="#D9A47A" stroke-width="9" stroke-linecap="round"/>
<path d="M-36 100L-17 30H17L36 100Z" fill="#7F77DD"/>
<circle cx="0" cy="-5" r="43" fill="#854F0B"/><circle cx="0" cy="3" r="34" fill="#F1C9A5"/>
<circle cx="-12" cy="2" r="5" fill="#2C2C2A"/><circle cx="12" cy="2" r="5" fill="#2C2C2A"/>
<path d="M-11 17Q0 28 11 17" fill="none" stroke="#993556" stroke-width="3"/>
<path d="M-26 -34L-18 -58L-8 -40L0 -64L8 -40L18 -58L26 -34Z" fill="#EF9F27"/>
<path d="M28 55L62 5" stroke="#888780" stroke-width="4"/>
<path d="M62 -14L67 -1L81 0L70 8L74 22L62 14L50 22L54 8L43 0L57 -1Z" fill="#EF9F27"/>
</svg>"""

# ---- More drawn pictures for the page headers
BRIEFCASE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 130">
<rect x="20" y="40" width="120" height="80" rx="10" fill="#378ADD"/>
<path d="M55 40V28Q55 20 63 20H97Q105 20 105 28V40" fill="none" stroke="#185FA5" stroke-width="8"/>
<rect x="20" y="70" width="120" height="8" fill="#185FA5"/>
<rect x="72" y="64" width="16" height="20" rx="3" fill="#EF9F27"/>
</svg>"""

BULB = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 150">
<path d="M60 10C30 10 15 32 15 55C15 75 30 85 36 100H84C90 85 105 75 105 55C105 32 90 10 60 10Z" fill="#FAC775"/>
<rect x="38" y="104" width="44" height="10" rx="4" fill="#BA7517"/>
<rect x="44" y="118" width="32" height="10" rx="4" fill="#854F0B"/>
<path d="M45 60L60 75L75 55" fill="none" stroke="#BA7517" stroke-width="5" stroke-linecap="round"/>
</svg>"""

LOOP = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 140 140">
<path d="M110 70A40 40 0 1 1 98 42" fill="none" stroke="#1D9E75" stroke-width="14" stroke-linecap="round"/>
<path d="M82 28L118 34L100 66Z" fill="#1D9E75"/>
</svg>"""

ROCKET = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-50 -80 100 160">
<path d="M0 -70C28 -45 28 5 18 40H-18C-28 5 -28 -45 0 -70Z" fill="#7F77DD"/>
<circle cx="0" cy="-20" r="12" fill="#E6F1FB" stroke="#2C2C6A" stroke-width="4"/>
<path d="M-20 10L-42 48L-17 40ZM20 10L42 48L17 40Z" fill="#D85A30"/>
<path d="M-12 42L0 70L12 42Z" fill="#EF9F27"/>
</svg>"""

STAR = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -60 120 120">
<path d="M0 -50L14 -16L50 -14L22 8L32 44L0 24L-32 44L-22 8L-50 -14L-14 -16Z" fill="#EF9F27"/>
<circle cx="-10" cy="-4" r="3" fill="#2C2C2A"/><circle cx="10" cy="-4" r="3" fill="#2C2C2A"/>
<path d="M-10 8Q0 18 10 8" fill="none" stroke="#2C2C2A" stroke-width="3" stroke-linecap="round"/>
</svg>"""

JOBS_QUOTES = [
    "Your next job is only one click away. 💼",
    "Apply today, because chances do not wait. 🌍",
    "The right company is looking for you. 🔎",
]
TIPS_QUOTES = [
    "Good preparation makes you calm and confident. 💡",
    "Practise today, shine tomorrow. 🌟",
    "Every question is a chance to show your best. 🎤",
]
RETRY_QUOTES = [
    "Not the end. Just a new beginning. 🌱",
    "Every 'No' brings you closer to the right 'Yes'. 💪",
    "Fail, learn, improve, succeed. 🔁",
]
CAREER_QUOTES = [
    "Your career journey is just beginning. 🚀",
    "Learn something new every day at work. 📚",
    "Small habits build a big career. 🏆",
]
MOTIVATION_HEADER_QUOTES = [
    "Learn from the best, then do your best. ⭐",
    "Believe in yourself. You can do it! 💫",
    "Dream big, work hard, stay humble. 🌈",
]

PLAY = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 120">
<rect x="10" y="15" width="140" height="90" rx="22" fill="#E24B4A"/>
<path d="M65 38L65 82L105 60Z" fill="#ffffff"/>
</svg>"""

WATCH_QUOTES = [
    "Watch, learn and win your next interview. 🎬",
    "One good talk can change your whole day. 💡",
    "Learn from people who walked the path before you. 🌟",
]

# (title, what you will learn, YouTube link)
VIDEOS = [
    ("Interview talk by Shilpa Kulshrestha",
     "Interview tips from a career coach (TEDx).",
     "https://www.youtube.com/watch?v=0K3twQm6uEM"),
    ("Steve Jobs: Stanford speech (2005)",
     "A famous graduation speech: love what you do and stay hungry.",
     "https://www.youtube.com/watch?v=UF8uR6Z6KLc"),
]

# What each page shows at the top:
# (picture, quotes, name colour, quote colour, photo on the right or None)
PAGE_HEADERS = {
    "Roadmap": (MOUNTAIN, ROADMAP_QUOTES, "#7F77DD", "#EF9F27", "images/banner_roadmap.jpg"),
    "Jobs": (BRIEFCASE, JOBS_QUOTES, "#378ADD", "#EF9F27", "images/jobs_worldwide.jpg"),
    "Interview Tips": (BULB, TIPS_QUOTES, "#EF9F27", "#4da3ff", "images/interview.png"),
    "Try Again": (LOOP, RETRY_QUOTES, "#E24B4A", "#1D9E75", None),
    "Career Tips": (ROCKET, CAREER_QUOTES, "#1D9E75", "#7F77DD", "images/career.jpg"),
    "Motivation": (STAR, MOTIVATION_HEADER_QUOTES, "#D4537E", "#EF9F27", "images/banner_motivation.jpg"),
    "Watch and Win": (PLAY, WATCH_QUOTES, "#E24B4A", "#378ADD", None),
    "My Progress": (FAIRY, PROGRESS_QUOTES, "#D4537E", "#7F77DD", "images/banner_progress.jpg"),
}

# ---- Tips pages
TIPS = [
    "🔍 Read about the company before the interview.",
    "📄 Read the job description and match your skills to it.",
    "🗣️ Practise a one-minute self-introduction.",
    "💻 Revise the basics of Python and SQL.",
    "🚀 Be ready to explain your projects step by step.",
    "🧩 Practise a few coding problems every day.",
    "👔 Wear neat and simple formal clothes.",
    "⏰ Reach or join 10 minutes early.",
    "📶 Check your internet, camera and mic for online interviews.",
    "👀 Keep good eye contact.",
    "🙂 Smile and sit straight.",
    "👂 Listen to the full question before answering.",
    "🤝 If you don't know something, say so honestly.",
    "❓ Prepare one or two questions to ask them.",
    "🙏 Thank the interviewer at the end.",
]

RETRY_TIPS = [
    "🧘 Take a deep breath. One rejection does not decide your future.",
    "📝 Write down every question you remember right after the interview.",
    "🔍 Mark the questions you could not answer well.",
    "📚 Study those topics again and write short notes.",
    "🗣️ Practise answering aloud, in front of a mirror or on a recording.",
    "👥 Do mock interviews with a friend or teacher.",
    "💬 Ask the company politely for feedback by email.",
    "🧩 Solve a few coding or SQL problems every day.",
    "🚀 Improve or add one project to your GitHub.",
    "📄 Update your resume with new skills and projects.",
    "🎯 Apply to more companies, not only one.",
    "🤝 Talk to seniors or people working in your field.",
    "🧠 Use the STAR method: Situation, Task, Action, Result.",
    "💪 Stay confident and keep a daily study routine.",
    "🌟 Many successful people failed first. Try again, stronger.",
]

CAREER_TIPS = [
    "🎉 Celebrate first, then get ready. You earned this!",
    "📄 Read your offer letter carefully: salary, role, location and notice period.",
    "🤝 Be polite and reply quickly to the HR team.",
    "📚 Start learning the company's tools before day one.",
    "🌱 In the first month, listen, learn and ask questions.",
    "📝 Keep a notebook of what you learn each day.",
    "👥 Build friendly relationships with your team and your manager.",
    "⏰ Be on time and meet your deadlines.",
    "🙋 Ask for feedback regularly, and use it.",
    "🧠 Learn one new skill every quarter (SQL, cloud, AI tools).",
    "🚀 Add every new project and achievement to your resume and GitHub.",
    "🔗 Keep your LinkedIn profile updated.",
    "💰 Save a part of your salary from the very first month.",
    "⚖️ Take care of your health and keep work-life balance.",
    "🎯 Set a 1-year and a 3-year career goal and review it often.",
]

# ---- Motivation page: (emoji, quote, person, my tip)
MOTIVATION_TIPS = [
    ("🌱", "The learn-it-all does better than the know-it-all.", "Satya Nadella", "Show that you love learning."),
    ("❤️", "The only way to do great work is to love what you do.", "Steve Jobs", "Say why you chose this career."),
    ("💪", "Wear your failure as a badge of honor.", "Sundar Pichai", "Learn from rejection and try again."),
    ("🚀", "The best way to predict the future is to invent it.", "Alan Kay", "Build projects to create chances."),
    ("💻", "Talk is cheap. Show me the code.", "Linus Torvalds", "Show your GitHub and explain it."),
    ("🧩", "Make it work, make it right, make it fast.", "Kent Beck", "Solve simply first, then improve."),
    ("📝", "Good programmers write code that humans can understand.", "Martin Fowler", "Use clear names in your code."),
    ("✅", "Done is better than perfect.", "Sheryl Sandberg", "Finish your project and share it."),
    ("🔁", "Success is a lousy teacher.", "Bill Gates", "Keep practising after success."),
    ("⚡", "AI is the new electricity.", "Andrew Ng", "Explain how AI solves real problems."),
]

# (person, photographer, licence). Check each licence on Wikimedia Commons.
PHOTO_CREDITS = [
    ("Satya Nadella", "Richard Morgenstein", "CC BY-SA 4.0"),
    ("Steve Jobs", "Bernard Gotfryd", "Public domain"),
    ("Sundar Pichai", "Lukasz Kobus (European Commission)", "CC BY 4.0"),
    ("Alan Kay", "Ryan Johnson", "CC BY-SA 4.0"),
    ("Linus Torvalds", "Notsoimp2012", "CC BY-SA 4.0"),
    ("Kent Beck", "Improve It", "CC BY-SA 2.0"),
    ("Martin Fowler", "Webysther Nunes", "CC BY-SA 4.0"),
    ("Sheryl Sandberg", "Michael Wuertenberg", "CC BY-SA 2.0"),
    ("Bill Gates", "Lukasz Kobus", "CC BY 4.0"),
    ("Andrew Ng", "Steve Jennings", "CC BY 2.0"),
]

# ---- Jobs page: words to look for in each job title/tag
JOB_KEYWORDS = {
    "Data Analyst": ["data analyst", "analytics", "business intelligence", "bi analyst"],
    "Data Scientist": ["data scientist", "data science"],
    "GenAI Engineer": ["genai", "generative ai", "llm", "ai engineer", "prompt"],
    "Python Developer": ["python"],
    "Machine Learning Engineer": ["machine learning", "ml engineer", "mlops"],
    "Java Developer": ["java developer", "java engineer", "spring boot"],
}


# ======================================================================
# 3. HELPERS  (small tools used by many pages)
# ======================================================================
def get_pages():
    """The list of pages in the sidebar. The Evaluation page shows only with ?dev=1."""
    pages = ["Home", "Roadmap", "Motivation", "Watch and Win", "Interview Tips",
              "Try Again", "Career Tips", "Jobs", "AI Coach", "My Progress"]
    if st.query_params.get("dev") == "1":
        pages.insert(2, "Evaluation")
    return pages


def go_to(page_name):
    """Used by the Back/Next buttons."""
    st.session_state["page"] = page_name
    st.session_state["scroll_top"] = True


def remember(key, default):
    """Keep a widget's value when the user moves to another page and back."""
    saved = st.session_state.setdefault("progress", {})
    if key not in st.session_state:
        st.session_state[key] = saved.get(key, default)
    return saved


def find_picture(path):
    """Look for a picture in the app folder and in the images folder."""
    base = os.path.dirname(os.path.abspath(__file__))
    name = os.path.basename(path)
    for p in [path, os.path.join(base, path), os.path.join(base, "images", name), os.path.join(base, name)]:
        if os.path.exists(p):
            return p
    return None


def show_photo(path):
    """Show a picture (not too big), or a hint if the file is missing."""
    found = find_picture(path)
    if found:
        _, middle, _ = st.columns([1, 8, 1])
        middle.image(found, width="stretch")
    else:
        st.info(f"Add your picture here: {path}")

HEADING_COLORS = ["#FF8C00"]
heading_count = [0]  # starts again from 0 every time the page runs


def heading(text, level=3, container=st):
    """A heading in the next colour of the list. level 1 = biggest, 4 = smallest."""
    color = HEADING_COLORS[heading_count[0] % len(HEADING_COLORS)]
    heading_count[0] += 1
    container.markdown(
        f'<h{level} style="color:{color}; margin:0.6em 0 0.3em 0">{html.escape(text)}</h{level}>',
        unsafe_allow_html=True,
    )


def show_banner(path, ratio=(1, 2, 1)):
    """Show a banner picture in the middle of the page (skipped if the file is missing)."""
    if os.path.exists(path):
        _, middle, _ = st.columns(list(ratio))
        middle.image(path, width="stretch")


def intro_with_picture(path, title, text):
    """A small picture on the left, a coloured title and an explanation on the right."""
    pic, words = st.columns([1, 2])
    found = find_picture(path)
    if found:
        pic.image(found, width="stretch")
    heading(title, 3, words)
    words.markdown(text)


def scroll_to_top():
    components.html(
        f"""
        <script>
        // {time.time()}
        function goTop() {{
            const win = window.parent;
            const doc = win.document;
            win.scrollTo(0, 0);
            doc.querySelectorAll(
                'section.main, [data-testid="stMain"], [data-testid="stAppViewContainer"], .main'
            ).forEach(el => {{ el.scrollTop = 0; }});
            doc.documentElement.scrollTop = 0;
            doc.body.scrollTop = 0;
        }}
        [0, 100, 300, 600, 1000, 1500].forEach(t => setTimeout(goTop, t));
        </script>
        """,
        height=0,
    )


def moving_letters(text, hue_start=0, hue_step=22):
    """Turn text into letters that bounce in a wave and change colour like a rainbow."""
    parts = []
    for i, ch in enumerate(text):
        if ch == " ":
            parts.append('<span class="sp"></span>')
        else:
            parts.append(
                f'<span class="ch" style="color:hsl({(hue_start + i * hue_step) % 360},90%,55%);'
                f'animation-delay:{i * 0.07:.2f}s,0s">{html.escape(ch)}</span>'
            )
    return "".join(parts)


def page_header(name, picture, quotes, name_color, quote_color, photo=None):
    """Top of a page: small picture + 'Welcome <name>!' + quote on the left, a photo on the right."""
    key = "quote_" + quotes[0]
    if key not in st.session_state:
        st.session_state[key] = random.choice(quotes)

    image = base64.b64encode(picture.encode()).decode()
    words = f"""
        <style>
        @keyframes bounce {{
            0%, 100% {{ transform: translateY(0); }}
            50% {{ transform: translateY(-6px); }}
        }}
        </style>
        <div style="text-align:left; margin-bottom:32px">
            <img src="data:image/svg+xml;base64,{image}" style="height:90px; animation:bounce 2s infinite">
            <h2 style="color:#FF8C00; margin:4px 0 2px 0; padding:0">Welcome {html.escape(name)}! 👋</h2>
            <p style="font-size:18px; color:#cbd5e1; margin:0"><i>{st.session_state[key]}</i></p>
        </div>
        """

    found = find_picture(photo) if photo else None
    if found:
        left, right = st.columns([5, 2], vertical_alignment="center")
        left.markdown(words, unsafe_allow_html=True)
        right.image(found, width="stretch")
    else:
        st.markdown(words, unsafe_allow_html=True)



@st.cache_resource(show_spinner="Loading knowledge base...")
def get_retriever(api_key):
    """Load the notes (knowledge.txt) once and reuse them."""
    from genai_features import SmartRetriever, load_knowledge
    return SmartRetriever(load_knowledge(), api_key=api_key)


@st.cache_data(ttl=21600, show_spinner="Loading latest jobs...")
def fetch_jobs():
    """Download remote jobs from Remote OK. Cached for 6 hours."""
    import requests

    response = requests.get(
        "https://remoteok.com/api",
        headers={"User-Agent": "CareerPilot-AI portfolio project"},
        timeout=20,
    )
    response.raise_for_status()
    return [job for job in response.json() if isinstance(job, dict) and job.get("position")]


# ======================================================================
# 4. PAGES  (one function per page)
# ======================================================================

# ---------------- First screen: welcome + profile form ----------------
def show_hero():
    with open("images/logo.png", "rb") as file:
        logo = base64.b64encode(file.read()).decode()

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: linear-gradient(160deg, #0e1a14 0%, #111827 55%, #1b1233 100%);
        }}
        @keyframes float {{
            0%, 100% {{ transform: translateY(0); }}
            50% {{ transform: translateY(-12px); }}
        }}
        .hero {{
            display: flex; align-items: center; justify-content: space-between;
            gap: 40px; flex-wrap: wrap; padding: 20px 20px 10px 20px;
        }}
        .hero-text {{ flex: 1; min-width: 320px; text-align: left; }}
        .hero-text h1 {{
            font-size: 58px; font-weight: 800; margin: 0 0 10px 0; line-height: 1.1;
            background: linear-gradient(90deg, #b66cff, #2ecc71);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }}
        .hero-text p {{ font-size: 22px; color: #cbd5e1; margin-bottom: 24px; }}
        .hero-logo {{ flex: 0 0 auto; }}
        .hero-logo img {{
            width: 380px; max-width: 100%; border-radius: 30px;
            box-shadow: 0 0 55px rgba(46, 204, 113, 0.35);
            animation: float 3s ease-in-out infinite;
        }}
        .cards {{ display: flex; gap: 16px; flex-wrap: wrap; }}
        .card {{
            width: 220px; padding: 18px; border-radius: 14px;
            background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.12);
        }}
        .card b {{ font-size: 18px; color: #ffffff; }}
        .card span {{ display: block; margin-top: 6px; font-size: 15px; color: #cbd5e1; }}
        .form-title {{ font-size: 40px; font-weight: 800; margin: 30px 0 10px 0; color: #4DABF7; }}
        div[data-testid="stForm"] {{ padding: 30px; border-radius: 16px; }}
        div[data-testid="stForm"] label p {{ font-size: 18px; }}
        </style>

        <div class="hero">
            <div class="hero-text">
                <h1>Your career takes flight ✈️</h1>
                <p>Find your skill gaps, get an AI roadmap, and practise for interviews.</p>
                <div class="cards">
                    <div class="card"><b>🎯 Skill match</b><span>See what you have and what is missing</span></div>
                    <div class="card"><b>🗺️ AI roadmap</b><span>A week-by-week plan with sources</span></div>
                    <div class="card"><b>💼 Interview prep</b><span>Tips and motivation from tech leaders</span></div>
                </div>
            </div>
            <div class="hero-logo">
                <img src="data:image/png;base64,{logo}">
            </div>
        </div>
        <div class="form-title">👇 Tell us about yourself</div>
        """,
        unsafe_allow_html=True,
    )


SKILL_LABELS = {
    "sql": "SQL", "llm": "LLM", "rag": "RAG", "apis": "APIs", "oops": "OOPs",
    "mlops": "MLOps", "power bi": "Power BI", "git": "Git",
}


def skill_label(skill):
    return SKILL_LABELS.get(skill, skill.title())


def show_skill_roadmap(profile):
    role = profile["role"]
    needed = JOB_ROLES[role]
    known = [s for s in needed if s in profile["skills"]]
    missing = [s for s in needed if s not in profile["skills"]]

    st.progress(len(known) / len(needed),
                text=f"You have {len(known)} of {len(needed)} skills for {role}")

    heading("✅ Skills you already have")
    if known:
        for s in known:
            st.success(f"{skill_label(s)} - done")
    else:
        st.info("You have not selected any skills yet.")

    heading("🔲 Skills to learn next")
    if missing:
        for s in missing:
            with st.expander(f"{skill_label(s)} - learning steps", expanded=True):
                for i, step in enumerate(LEARNING_PLAN.get(s, []), start=1):
                    st.markdown(f"{i}. {step}")
    else:
        st.success("🎉 You have all the skills for this role. Start applying for jobs!")


def show_score_cards(profile):
    needed = JOB_ROLES[profile["role"]]
    known = [s for s in needed if s in profile["skills"]]
    percent = round(100 * len(known) / len(needed))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Career match", f"{percent}%")
    c2.metric("Skills you have", f"{len(known)} of {len(needed)}")
    c3.metric("Skills to learn", len(needed) - len(known))
    c4.metric("Target role", profile["role"])

def show_ai_coach():
    from genai_features import LLMClient

    profile = st.session_state["profile"]
    needed = JOB_ROLES[profile["role"]]
    missing = [skill_label(s) for s in needed if s not in profile["skills"]]
    known = [skill_label(s) for s in profile["skills"]]

    heading("AI Career Coach 🤖")
    st.caption("Ask about skills, projects, resume, interviews or jobs. Example: What should I learn first?")

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        st.error("GEMINI_API_KEY not found. Close and reopen VS Code, then run again.")
        return

    system = (
        "You are a friendly, practical career coach for freshers in IT. "
        f"The user is {profile['name']}, experience: {profile['experience']}, "
        f"qualification: {profile['qualification']}, location: {profile['location']}. "
        f"Target role: {profile['role']}. Skills they have: {', '.join(known) or 'none'}. "
        f"Skills they still need: {', '.join(missing) or 'none'}. "
        "Give short, clear answers with simple steps. Be honest and encouraging."
    )

    if "coach_chat" not in st.session_state:
        st.session_state["coach_chat"] = []

    chat_box = st.container()
    with chat_box:
        for msg in st.session_state["coach_chat"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["text"])

    with st.container():
        question = st.chat_input("Ask your career coach...", key="coach_input")

    if question:
        st.session_state["coach_chat"].append({"role": "user", "text": question})
        recent = st.session_state["coach_chat"][-6:]
        prompt = "\n".join(
            f"{'User' if m['role'] == 'user' else 'Coach'}: {m['text']}" for m in recent
        ) + "\nCoach:"

        with chat_box:
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                with st.spinner("Coach is thinking..."):
                    try:
                        reply = LLMClient("Gemini", api_key).ask(prompt, system=system, max_tokens=700)
                    except Exception as error:
                        reply = f"AI error: {error}"
                st.markdown(reply)
        st.session_state["coach_chat"].append({"role": "assistant", "text": reply})

    if st.session_state["coach_chat"]:
        if st.button("Clear chat", key="coach_clear"):
            st.session_state["coach_chat"] = []
            st.rerun()



def show_form():
    show_hero()

    with st.container(border=True):
        name = st.text_input("Name", key="f_name")
        qualification = st.text_input("Qualification", placeholder="B.Tech, B.Sc, MCA ...", key="f_qual")
        experience = st.selectbox("Experience", EXPERIENCE_OPTIONS, key="f_exp")
        location = st.text_input("Preferred job location", key="f_loc")

        role = st.selectbox("Target job role", list(JOB_ROLES), index=None,
                            placeholder="Choose a job role", key="f_role")

        if role:
            chosen_skills = st.multiselect(
                f"Skills needed for {role} (select only the skills you already have)",
                JOB_ROLES[role],
                format_func=skill_label,
                key=f"skills_{role}",
            )
        else:
            st.info("👆 Choose your target job role to see its skills.")
            chosen_skills = []

        submitted = st.button("Submit", type="primary")

    if submitted:
        if not name.strip():
            st.error("Please enter your name.")
        elif not role:
            st.error("Please choose your target job role.")
        elif not chosen_skills:
            st.error("Please select at least one skill.")
        else:
            st.session_state["profile"] = {
                "name": name.strip(),
                "qualification": qualification.strip(),
                "experience": experience,
                "location": location.strip(),
                "skills": chosen_skills,
                "role": role,
            }
            st.session_state["scroll_top"] = True
            st.rerun()

# ---------------- Sidebar + Home page ----------------
def show_dashboard(profile):
    skills = profile["skills"]


    st.markdown(
        """
        <style>
        .block-container { padding-top: 3.5rem !important; }
        [data-testid="stSidebarUserContent"] { padding-top: 0.5rem !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        show_photo("images/logo.png")
        heading("Your profile", 2)
        st.write(f"**Name:** {profile['name']}")
        if profile["qualification"]:
            st.write(f"**Qualification:** {profile['qualification']}")
        st.write(f"**Experience:** {profile['experience']}")
        if profile["location"]:
            st.write(f"**Location:** {profile['location']}")
        st.write("**Skills:** " + ", ".join(pretty(s) for s in skills))
        if "role_choice" not in st.session_state:
            st.session_state["role_choice"] = profile["role"]
        profile["role"] = st.selectbox(
            "Target job role",
            list(JOB_ROLES),
            index=None,
            placeholder="Choose a job role",
            key="role_choice",
        )
        if st.button("Edit profile / start over"):
            st.session_state["profile"] = None
            st.session_state.pop("role_choice", None)
            st.rerun()

    # The sidebar page list comes from get_pages(), the same list the router uses.
    pages = get_pages()
    if st.session_state.get("page") not in pages:
        st.session_state["page"] = "Home"
    page = st.sidebar.radio("Page", pages, key="page")

    role = profile["role"]
    if not role:
        st.info("👈 Please choose a target job role.")
        st.stop()

    if page != "Home":
        return  # the other pages are drawn by the router at the bottom

    title_col, pic_col = st.columns([4, 3], vertical_alignment="center")
    with title_col:
        heading(f"Welcome {profile['name']}! 👋", 1, title_col)
        if profile["experience"] == "Fresher":
            st.write("You are a fresher. Let's prepare you for your first IT job!")
        else:
            st.write("You have work experience. Let's improve your career opportunities!")
    
    with pic_col:
        if os.path.exists("images/banner_home.jpg"):
            st.image("images/banner_home.jpg", width="stretch")


    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["Skill match", "Recommended roles", "Learning plan", "Resume check", "Mock interview"]
    )

    # ---- Tab 1: skill match
    with tab1:
        available, missing, percent = compare_with_role(skills, role)
        col1, col2 = st.columns([1, 2])
        col1.metric("Career match score", f"{percent}%")
        col1.progress(int(percent))
        col1.write(readiness_status(percent))
        with col2:
            for skill in JOB_ROLES[role]:
                if skill in skills:
                    st.success(f"{pretty(skill)} - Available")
                else:
                    st.error(f"{pretty(skill)} - Missing")

    # ---- Tab 2: recommended roles
    with tab2:
        results = []
        for job, required in JOB_ROLES.items():
            matched = [s for s in required if s in skills]
            if len(matched) >= 2:
                results.append((round(len(matched) / len(required) * 100), job, matched))
        if not results:
            st.info("No role matches yet. Learn Python and SQL first!")
        for percent, job, matched in sorted(results, reverse=True):
            st.write(f"**{job}** - {percent}% match")
            st.progress(percent)
            st.caption("Matching skills: " + ", ".join(pretty(s) for s in matched))

    # ---- Tab 3: learning plan
    with tab3:
        show_skill_roadmap(profile)

    # ---- Tab 4: resume check
    with tab4:
        uploaded = st.file_uploader("Upload your resume (.txt)", type=["txt"])
        pasted = st.text_area("...or paste your resume text", height=150)
        text = (uploaded.read().decode("utf-8", errors="ignore") if uploaded else pasted).lower()
        if st.button("Analyze resume"):
            if not text.strip():
                st.warning("Upload or paste your resume first.")
            else:
                terms = set(LEARNING_PLAN) | set(SYNONYMS)
                found = sorted({normalize(t) for t in terms
                                if re.search(r"\b" + re.escape(t) + r"\b", text)})
                st.write("**Skills found:**", ", ".join(pretty(s) for s in found) or "(none)")
                missing_resume = [s for s in JOB_ROLES[role] if s not in found]
                if missing_resume:
                    st.warning(f"Missing for {role}: " + ", ".join(pretty(s) for s in missing_resume))
                else:
                    st.success("Your resume covers all the required skills!")

    # ---- Tab 5: mock interview (AI scores the answers)
    with tab5:
        questions = INTERVIEW_QUESTIONS.get(role, GENERAL_QUESTIONS)
        answers = []
        for i, (question, _) in enumerate(questions):
            answers.append(st.text_area(f"Q{i + 1}. {question}", key=f"ans_{role}_{i}"))
        if st.button("Get my score"):
            from genai_features import LLMClient, evaluate_answer_ai

            api_key = os.environ.get("GEMINI_API_KEY")
            if not api_key:
                st.error("GEMINI_API_KEY not found. Close and reopen VS Code, then run again.")
                st.stop()
            ai_client = LLMClient("Gemini", api_key)

            total = 0
            with st.spinner("AI is reading your answers..."):
                for (question, keywords), answer in zip(questions, answers):
                    if not answer.strip():
                        score, feedback = 0.0, "No answer written."
                    else:
                        try:
                            score, feedback = evaluate_answer_ai(ai_client, question, answer, keywords)
                        except Exception as error:
                            score, feedback = 0.0, f"AI error: {error}"
                    total += score
                    st.write(f"**{question}** - {score}/10")
                    st.caption(feedback)
            st.metric("Final interview score", f"{round(total / len(questions), 1)}/10")


# ---------------- Roadmap page ----------------
def show_skills(profile):
    role = profile["role"]
    have = profile["skills"]

    heading(f"My skills for {role}")
    done = 0
    for skill in JOB_ROLES[role]:
        if skill in have:
            st.checkbox(pretty(skill), value=True, disabled=True, key=f"have_{role}_{skill}")
            done += 1
        else:
            key = f"learned_{role}_{skill}"
            saved = remember(key, False)
            saved[key] = st.checkbox(pretty(skill), key=key)
            if saved[key]:
                done += 1

    percent = int(done / len(JOB_ROLES[role]) * 100)
    st.metric("Job readiness", f"{percent}%")
    st.progress(percent)


def show_ai_roadmap(profile):
    """RAG: find notes in knowledge.txt, then Gemini writes the roadmap from them."""
    from genai_features import LLMClient, build_roadmap

    st.divider()
    heading("AI roadmap with sources (RAG)")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        st.error("GEMINI_API_KEY not found. Close and reopen VS Code, then run again.")
        return

    weeks = st.slider("Number of weeks", 4, 12, 8, key="rag_weeks")

    if st.button("Generate my AI roadmap", key="rag_button"):
        retriever = get_retriever(api_key)
        client = LLMClient("Gemini", api_key)
        with st.spinner("AI is building your roadmap..."):
            try:
                text, docs = build_roadmap(
                    client, retriever, profile["role"], profile["skills"], weeks=weeks
                )
            except Exception as error:
                st.error(f"AI error: {error}")
                return
        st.session_state["rag_result"] = (text, docs, retriever.backend)

    result = st.session_state.get("rag_result")
    if result:
        text, docs, backend = result
        st.markdown(text)
        with st.expander(f"Sources used ({backend})"):
            if docs:
                for doc in docs:
                    st.write("- " + doc)
            else:
                st.write("No matching notes were found.")


# ---------------- Jobs page ----------------
LOCAL_SEARCH = {
    "Data Analyst": "data analyst",
    "Data Scientist": "data scientist",
    "GenAI Engineer": "generative ai engineer",
    "Python Developer": "python developer",
    "Machine Learning Engineer": "machine learning engineer",
}

# country -> its Indeed website, its Adzuna code (None = not supported) and popular cities
COUNTRY_INFO = {
    "India": {"indeed": "in.indeed.com", "adzuna": "in",
              "cities": ["Bangalore", "Chennai", "Hyderabad", "Mumbai", "Pune", "Delhi",
                         "Kolkata", "Coimbatore", "Madurai"]},
    "United Arab Emirates": {"indeed": "ae.indeed.com", "adzuna": None,
                             "cities": ["Dubai", "Abu Dhabi", "Sharjah"]},
    "United Kingdom": {"indeed": "uk.indeed.com", "adzuna": "gb",
                       "cities": ["London", "Manchester", "Birmingham", "Edinburgh"]},
    "United States": {"indeed": "www.indeed.com", "adzuna": "us",
                      "cities": ["New York", "San Francisco", "Seattle", "Austin", "Chicago"]},
    "Canada": {"indeed": "ca.indeed.com", "adzuna": "ca",
               "cities": ["Toronto", "Vancouver", "Montreal", "Calgary"]},
    "Australia": {"indeed": "au.indeed.com", "adzuna": "au",
                  "cities": ["Sydney", "Melbourne", "Brisbane", "Perth"]},
    "Germany": {"indeed": "de.indeed.com", "adzuna": "de",
                "cities": ["Berlin", "Munich", "Hamburg", "Frankfurt"]},
    "Singapore": {"indeed": "sg.indeed.com", "adzuna": "sg", "cities": ["Singapore"]},
    "Netherlands": {"indeed": "nl.indeed.com", "adzuna": "nl",
                    "cities": ["Amsterdam", "Rotterdam", "Utrecht"]},
    "Ireland": {"indeed": "ie.indeed.com", "adzuna": None,
                "cities": ["Dublin", "Cork", "Galway"]},
}

# Every country (the first ten above are shown first, then the rest A to Z)
ALL_COUNTRIES = [
    "Afghanistan", "Albania", "Algeria", "Andorra", "Angola", "Argentina", "Armenia", "Australia",
    "Austria", "Azerbaijan", "Bahamas", "Bahrain", "Bangladesh", "Barbados", "Belarus", "Belgium",
    "Belize", "Benin", "Bhutan", "Bolivia", "Bosnia and Herzegovina", "Botswana", "Brazil", "Brunei",
    "Bulgaria", "Burkina Faso", "Burundi", "Cambodia", "Cameroon", "Canada", "Cape Verde",
    "Central African Republic", "Chad", "Chile", "China", "Colombia", "Comoros", "Congo", "Costa Rica",
    "Croatia", "Cuba", "Cyprus", "Czech Republic", "Denmark", "Djibouti", "Dominican Republic",
    "Ecuador", "Egypt", "El Salvador", "Estonia", "Eswatini", "Ethiopia", "Fiji", "Finland", "France",
    "Gabon", "Gambia", "Georgia", "Germany", "Ghana", "Greece", "Guatemala", "Guinea", "Guyana",
    "Haiti", "Honduras", "Hong Kong", "Hungary", "Iceland", "India", "Indonesia", "Iran", "Iraq",
    "Ireland", "Israel", "Italy", "Ivory Coast", "Jamaica", "Japan", "Jordan", "Kazakhstan", "Kenya",
    "Kosovo", "Kuwait", "Kyrgyzstan", "Laos", "Latvia", "Lebanon", "Lesotho", "Liberia", "Libya",
    "Liechtenstein", "Lithuania", "Luxembourg", "Madagascar", "Malawi", "Malaysia", "Maldives", "Mali",
    "Malta", "Mauritania", "Mauritius", "Mexico", "Moldova", "Monaco", "Mongolia", "Montenegro",
    "Morocco", "Mozambique", "Myanmar", "Namibia", "Nepal", "Netherlands", "New Zealand", "Nicaragua",
    "Niger", "Nigeria", "North Macedonia", "Norway", "Oman", "Pakistan", "Palestine", "Panama",
    "Papua New Guinea", "Paraguay", "Peru", "Philippines", "Poland", "Portugal", "Qatar", "Romania",
    "Russia", "Rwanda", "Saudi Arabia", "Senegal", "Serbia", "Seychelles", "Sierra Leone", "Singapore",
    "Slovakia", "Slovenia", "Somalia", "South Africa", "South Korea", "South Sudan", "Spain",
    "Sri Lanka", "Sudan", "Suriname", "Sweden", "Switzerland", "Syria", "Taiwan", "Tajikistan",
    "Tanzania", "Thailand", "Togo", "Trinidad and Tobago", "Tunisia", "Turkey", "Turkmenistan",
    "Uganda", "Ukraine", "United Arab Emirates", "United Kingdom", "United States", "Uruguay",
    "Uzbekistan", "Venezuela", "Vietnam", "Yemen", "Zambia", "Zimbabwe",
]
COUNTRY_LIST = list(COUNTRY_INFO) + [c for c in ALL_COUNTRIES if c not in COUNTRY_INFO]

# Extra Indeed websites and Adzuna codes for more countries (other countries still get LinkedIn + Google Jobs)
INDEED_SITES = {
    "France": "fr.indeed.com", "Spain": "es.indeed.com", "Italy": "it.indeed.com",
    "Japan": "jp.indeed.com", "Brazil": "br.indeed.com", "Mexico": "mx.indeed.com",
    "South Africa": "za.indeed.com", "New Zealand": "nz.indeed.com", "Switzerland": "ch.indeed.com",
    "Sweden": "se.indeed.com", "Belgium": "be.indeed.com", "Poland": "pl.indeed.com",
    "Saudi Arabia": "sa.indeed.com", "Qatar": "qa.indeed.com", "Malaysia": "malaysia.indeed.com",
    "Philippines": "ph.indeed.com", "Denmark": "dk.indeed.com", "Norway": "no.indeed.com",
    "Austria": "at.indeed.com", "Portugal": "pt.indeed.com", "Hong Kong": "hk.indeed.com",
    "Pakistan": "pk.indeed.com", "Kuwait": "kw.indeed.com", "Bahrain": "bh.indeed.com",
    "Oman": "om.indeed.com",
}
ADZUNA_CODES = {
    "France": "fr", "Italy": "it", "Spain": "es", "Poland": "pl", "Brazil": "br", "Mexico": "mx",
    "South Africa": "za", "New Zealand": "nz", "Austria": "at", "Belgium": "be", "Switzerland": "ch",
}


def country_info(country):
    """Indeed website, Adzuna code and popular cities for any country (missing = None / empty)."""
    info = COUNTRY_INFO.get(country, {})
    return {
        "indeed": info.get("indeed") or INDEED_SITES.get(country),
        "adzuna": info.get("adzuna") or ADZUNA_CODES.get(country),
        "cities": info.get("cities", []),
    }


def guess_country(location):
    """Pick the country from the profile location. Understands small spelling mistakes."""
    import difflib

    text = (location or "").strip().lower()
    if not text:
        return 0
    for i, name in enumerate(COUNTRY_LIST):
        cities = [c.lower() for c in country_info(name)["cities"]]
        if text == name.lower() or text in cities:
            return i
    close = difflib.get_close_matches(text, [n.lower() for n in COUNTRY_LIST], n=1, cutoff=0.75)
    return [n.lower() for n in COUNTRY_LIST].index(close[0]) if close else 0


# Words in a job title that usually mean "not for freshers"
SENIOR_WORDS = ["senior", "sr.", "sr ", "lead", "principal", "manager", "head",
                "director", "staff", "architect"]

STATUS_OPTIONS = ["Not tracked", "⭐ Saved", "📨 Applied", "🎤 Interview", "❌ Rejected", "🎉 Offer"]


def match_job(job_text, user_skills):
    """Find the skills mentioned in a job ad. Returns (match %, skills you have, skills to learn)."""
    text = job_text.lower()
    terms = set(LEARNING_PLAN) | set(SYNONYMS)
    found = {normalize(t) for t in terms if re.search(r"\b" + re.escape(t) + r"\b", text)}
    have = sorted(found & set(user_skills))
    missing = sorted(found - set(user_skills))
    percent = round(len(have) / len(found) * 100) if found else None
    return percent, have, missing


def match_badge(percent):
    """Colour badge for the skill match: green 70+, orange 40-69, red below 40."""
    if percent is None:
        return "⚪ n/a"
    icon = "🟢" if percent >= 70 else "🟠" if percent >= 40 else "🔴"
    return f"{icon} {percent}%"


@st.cache_data(ttl=3600, show_spinner="Searching jobs...")
def fetch_local_jobs(app_id, app_key, country, what, where):
    """On-site jobs from Adzuna (limited free test calls). Cached for 1 hour."""
    import requests

    params = {"app_id": app_id, "app_key": app_key, "what": what,
              "results_per_page": 30, "content-type": "application/json"}
    if where:
        params["where"] = where
    response = requests.get(
        f"https://api.adzuna.com/v1/api/jobs/{country}/search/1", params=params, timeout=20
    )
    response.raise_for_status()

    jobs = []
    for item in response.json().get("results", []):
        place = item.get("location") or {}
        salary = ""
        if item.get("salary_min"):
            salary = f"{item['salary_min']:,.0f} - {item.get('salary_max') or item['salary_min']:,.0f} per year"
        jobs.append({
            "id": str(item.get("id", item.get("title", ""))),
            "title": item.get("title", ""),
            "company": (item.get("company") or {}).get("display_name", ""),
            "place": place.get("display_name") or ", ".join(place.get("area", [])),
            "date": str(item.get("created", ""))[:10],
            "salary": salary,
            "url": item.get("redirect_url", "https://www.adzuna.com"),
            "text": item.get("description", "") or "",
        })
    return jobs


def remote_job_list(role):
    """Remote OK jobs for one role, in the same shape as local jobs."""
    words = JOB_KEYWORDS[role]
    jobs = []
    for job in fetch_jobs():
        text = (job["position"] + " " + " ".join(job.get("tags") or [])).lower()
        if any(word in text for word in words):
            salary = ""
            if job.get("salary_min"):
                salary = f"${job['salary_min']:,} - ${job.get('salary_max', 0):,} per year"
            jobs.append({
                "id": str(job.get("id", job["position"])),
                "title": job["position"],
                "company": job.get("company", ""),
                "place": job.get("location") or "Worldwide",
                "date": str(job.get("date", ""))[:10],
                "salary": salary,
                "url": job.get("url", "https://remoteok.com"),
                "text": text + " " + re.sub(r"<[^>]+>", " ", job.get("description") or ""),
            })
    return jobs


def prepare_jobs(jobs, user_skills, fresher, min_match, sort_by):
    """Apply the filters and sorting. Returns rows of (match %, have, missing, job)."""
    rows = []
    for job in jobs:
        title = job["title"].lower()
        if fresher and any(word in title for word in SENIOR_WORDS):
            continue
        percent, have, missing = match_job(job["title"] + " " + job["text"], user_skills)
        if min_match and (percent is None or percent < min_match):
            continue
        rows.append((percent, have, missing, job))

    if sort_by == "Newest first":
        rows.sort(key=lambda row: row[3]["date"], reverse=True)
    else:
        rows.sort(key=lambda row: -1 if row[0] is None else row[0], reverse=True)
    return rows


def show_more(shown_key):
    st.session_state[shown_key] = st.session_state.get(shown_key, 5) + 5


def show_job_cards(rows, prefix):
    """Compact job cards: 5 at a time, colour badge, Apply button and a tracking status."""
    st.write(f"**{len(rows)} jobs found**")
    if not rows:
        st.info("No jobs match your filters. Try lowering the minimum skill match, "
                "or switch off 'Fresher-friendly only'.")
        return

    shown_key = f"shown_{prefix}"
    limit = st.session_state.get(shown_key, 5)
    apps = st.session_state.setdefault("applications", {})

    for percent, have, missing, job in rows[:limit]:
        with st.container(border=True):
            left, right = st.columns([4, 1])
            heading(job["title"], 4, left)
            left.caption(f"🏢 {job['company']}  •  📍 {job['place']}  •  📅 {job['date']}")
            right.metric("Skill match", match_badge(percent))

            apply_col, status_col = st.columns(2)
            apply_col.link_button("Apply now ➡", job["url"], width="stretch")

            key = f"status_{prefix}_{job['id']}"
            saved = remember(key, STATUS_OPTIONS[0])
            saved[key] = status_col.selectbox(
                "Track this job", STATUS_OPTIONS, key=key, label_visibility="collapsed"
            )
            if saved[key] == STATUS_OPTIONS[0]:
                apps.pop(key, None)
            else:
                apps[key] = {"title": job["title"], "company": job["company"],
                             "status": saved[key], "url": job["url"]}

            with st.expander("More details"):
                if job["salary"]:
                    st.write(f"💰 {job['salary']}")
                if percent is None:
                    st.caption("No specific skills listed in this ad.")
                else:
                    if have:
                        st.write("✅ You have: " + ", ".join(pretty(s) for s in have))
                    if missing:
                        st.write("📚 Learn before applying: " + ", ".join(pretty(s) for s in missing))
                st.caption("Job link (copy it):")
                st.code(job["url"], language=None)

    if limit < len(rows):
        st.button(f"Show 5 more ({len(rows) - limit} left)", key=f"more_{prefix}",
                  on_click=show_more, args=(shown_key,))


def show_job_portals(search, country, city, visa):
    """Buttons that open real job searches on popular sites (free, no limit)."""
    from urllib.parse import quote_plus

    info = country_info(country)
    query = search + (" visa sponsorship" if visa else "")
    place = f"{city}, {country}" if city else country
    q = quote_plus(query)

    links = []
    if country == "India":
        naukri = "https://www.naukri.com/" + search.replace(" ", "-") + "-jobs"
        if city:
            naukri += "-in-" + city.lower().replace(" ", "-")
        links.append(("Naukri", naukri))
    if info["indeed"]:
        links.append((f"Indeed {country}", f"https://{info['indeed']}/jobs?q={q}&l={quote_plus(city or country)}"))
    links.append(("LinkedIn Jobs", f"https://www.linkedin.com/jobs/search/?keywords={q}&location={quote_plus(place)}"))
    links.append(("Google Jobs",
                  f"https://www.google.com/search?q={quote_plus(query + ' jobs in ' + place)}&ibp=htl;jobs"))

    st.write(f"🔎 Search real jobs in **{place}** on these sites (opens a new tab):")
    for col, (name, url) in zip(st.columns(len(links)), links):
        col.link_button(f"{name} ➡", url, width="stretch")


def remove_application(key):
    """Callback for the Remove button in 'My applications'."""
    st.session_state.get("applications", {}).pop(key, None)
    st.session_state.setdefault("progress", {})[key] = STATUS_OPTIONS[0]
    st.session_state[key] = STATUS_OPTIONS[0]


def show_applications():
    apps = st.session_state.get("applications", {})
    if not apps:
        st.info("Nothing here yet. In the Online or Offline tab, use 'Track this job' "
                "to mark a job as Saved, Applied, Interview, Rejected or Offer.")
        return

    for col, status in zip(st.columns(len(STATUS_OPTIONS) - 1), STATUS_OPTIONS[1:]):
        count = sum(1 for a in apps.values() if a["status"] == status)
        col.metric(status, count)

    st.divider()
    for key, app in list(apps.items()):
        c1, c2, c3, c4 = st.columns([4, 2, 1, 1])
        c1.write(f"**{app['title']}**  \n{app['company']}")
        c2.write(app["status"])
        c3.link_button("Open", app["url"], width="stretch")
        c4.button("Remove", key=f"rm_{key}", on_click=remove_application, args=(key,),
                  width="stretch")


def show_jobs(profile):
    heading("Job vacancies 💼")
    st.info("**How to use:** 1) pick your role, country and city  "
            "2) open the Online or Offline tab  3) click **Apply now**  "
            "4) track your jobs in the last tab.")

    wanted = (profile["location"] or "").strip().lower()

    # ---- Step 1: role, country, city
    roles = list(JOB_KEYWORDS)
    role_start = roles.index(profile["role"]) if profile["role"] in roles else 0
    countries = COUNTRY_LIST
    country_start = guess_country(profile["location"])

    c1, c2, c3 = st.columns(3)
    role = c1.selectbox("1️⃣ Job role", roles, index=role_start, key="job_role_pick")
    country = c2.selectbox("2️⃣ Country (type to search)", countries, index=country_start,
                           key="job_country")

    cities = ["Anywhere"] + country_info(country)["cities"] + ["Other (type it)"]
    city_start = next((i for i, c in enumerate(cities) if c.lower() == wanted), 0)
    pick = c3.selectbox("3️⃣ City", cities, index=city_start, key=f"job_city_{country}")
    if pick == "Other (type it)":
        city = st.text_input("Type your city", key=f"job_city_text_{country}").strip()
    else:
        city = "" if pick == "Anywhere" else pick

    # ---- Step 2: filters
    f1, f2, f3, f4 = st.columns(4)
    fresher = f1.toggle("🎓 Fresher-friendly only", value=profile["experience"] == "Fresher",
                        key="job_fresher")
    visa = f2.toggle("✈️ Visa sponsorship (abroad)", value=False, key="job_visa")
    min_match = f3.slider("Minimum skill match %", 0, 100, 0, step=10, key="job_min")
    sort_by = f4.selectbox("Sort by", ["Best skill match", "Newest first"], key="job_sort")

    online, offline, mine = st.tabs(
        ["🌍 Online (remote) jobs", "🏢 Offline (on-site) jobs", "📋 My applications"]
    )

    # ---- Online: work from home / anywhere
    with online:
        intro_with_picture(
            "images/jobs_online.jpg",
            "🌍 Online (remote) jobs",
            "- Work **from home** or from anywhere with internet\n"
            "- Apply to companies in other countries\n"
            "- Check the 📍 place: some jobs accept only certain countries\n"
            "- Time zones may be different, so meetings can be at night in India",
        )
        try:
            raw = remote_job_list(role)
            rows = prepare_jobs(raw, profile["skills"], fresher, min_match, sort_by)
            st.caption(f"Downloaded {len(fetch_jobs())} jobs · {len(raw)} match the role words · "
                       f"{len(rows)} left after your filters")
            show_job_cards(rows, "remote")
        except Exception as error:
            st.error(f"Could not load remote jobs right now: {error}")
        st.caption("Remote jobs from [Remote OK](https://remoteok.com). Refreshed every 6 hours.")

    # ---- Offline: office jobs in the chosen country and city
    with offline:
        intro_with_picture(
            "images/jobs_offline.jpg",
            "🏢 Offline (on-site) jobs",
            "- Work **in an office** in the city you choose\n"
            "- Pick your country and city above, then use the search buttons\n"
            "- Abroad? Switch on **Visa sponsorship** to find companies that help with a work permit\n"
            "- Always check the job on the company's own page before applying",
        )
        show_job_portals(LOCAL_SEARCH[role], country, city, visa)
        if country != "India":
            st.caption("Working abroad usually needs a work permit or visa. "
                       "Switch on 'Visa sponsorship' above to search for companies that help with it.")

        app_id = os.environ.get("ADZUNA_APP_ID")
        app_key = os.environ.get("ADZUNA_APP_KEY")
        code = country_info(country)["adzuna"]
        if app_id and app_key and code:
            st.divider()
            st.write("📋 Or search here with skill match (uses 1 of your limited Adzuna test calls):")
            if st.button("Search jobs here", key="adzuna_go"):
                try:
                    jobs = fetch_local_jobs(app_id, app_key, code, LOCAL_SEARCH[role], city)
                    st.session_state["local_jobs"] = (role, country, city, jobs)
                except Exception as error:
                    st.error(f"Could not load jobs right now: {error}")
            saved_search = st.session_state.get("local_jobs")
            if saved_search and saved_search[:3] == (role, country, city):
                rows = prepare_jobs(saved_search[3], profile["skills"], fresher, min_match, sort_by)
                show_job_cards(rows, "local")
                st.caption("Jobs by [Adzuna](https://www.adzuna.com).")

    # ---- My applications
    with mine:
        show_applications()


# ---------------- Tips pages (tips on the left, picture on the right) ----------------
def show_tip_list(title, tips):
    heading(title)
    left, right = st.columns(2)
    half = (len(tips) + 1) // 2
    for column, chunk in ((left, tips[:half]), (right, tips[half:])):
        with column:
            for tip in chunk:
                st.markdown(f'<p style="font-size:17px">{tip}</p>', unsafe_allow_html=True)


def show_tips():
    show_tip_list("Interview tips 💼", TIPS)


def show_retry():
    heading("Failed an interview? How to crack it next time 🔁")
    left, right = st.columns([1, 1])
    with left:
        for tip in RETRY_TIPS:
            st.markdown(f'<p style="font-size:21px">{tip}</p>', unsafe_allow_html=True)
    with right:
        show_photo("retry.png")


def show_career_tips():
    heading("Passed the interview? Build your career 🏆")
    left, right = st.columns([1, 1])
    with left:
        for tip in CAREER_TIPS:
            st.markdown(f'<p style="font-size:21px">{tip}</p>', unsafe_allow_html=True)
    with right:
        show_photo("career.png")
    


# ---------------- Motivation page ----------------
def show_motivation():
    from PIL import Image, ImageOps

    heading("Motivation for your interview 🌟")
    for emoji, quote, person, tip in MOTIVATION_TIPS:
        photo = "images/people/" + person.split()[0].lower() + ".jpg"
        left, right = st.columns([1, 5])
        if os.path.exists(photo):
            image = Image.open(photo).convert("RGB")
            left.image(ImageOps.fit(image, (320, 320), centering=(0.5, 0.2)), width=160)
        else:
            left.markdown("## 👤")
        right.markdown(
            f"""
            <div style="height:160px; display:flex; flex-direction:column; justify-content:center;
                        padding:0 24px; border-radius:10px; background:rgba(28,131,225,0.15);">
                <div style="font-size:22px; font-weight:700;">{emoji} {tip}</div>
                <div style="font-size:19px; font-style:italic; color:#4da3ff; margin-top:10px;">
                    “{quote}” — {person}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    credits = "; ".join(f"{p} by {name} ({lic})" for p, name, lic in PHOTO_CREDITS)
    st.caption(f"Photos (cropped) via Wikimedia Commons: {credits}.")
    st.caption("Licences: https://creativecommons.org/licenses/")


# ---------------- Watch and Win page: YouTube videos ----------------
def show_videos():
    heading("Watch and learn 🎥")
    for column, (title, about, link) in zip(st.columns(len(VIDEOS)), VIDEOS):
        with column:
            heading(title, 4)
            st.caption(about)
            st.video(link)


# ---------------- My Progress page: rate the website ----------------
def show_progress(profile):
    heading("Rate our website")
    saved = remember("rating", 3)
    saved["rating"] = st.slider("Stars", 1, 5, key="rating")
    st.write("⭐" * saved["rating"])

    remember("comment", "")
    saved["comment"] = st.text_area("Your comment", key="comment")

    if st.button("Submit feedback"):
        entry = {"name": profile["name"], "role": profile["role"],
                 "stars": saved["rating"], "comment": saved["comment"]}
        with open("feedback.txt", "a", encoding="utf-8") as file:
            file.write(json.dumps(entry) + "\n")
        st.success("Thank you for your feedback!")


# ---------------- Evaluation page (developer only: ?dev=1) ----------------
def show_evaluation(profile):
    from genai_features import LLMClient, evaluate_retrieval, judge_roadmap

    st.divider()
    heading("Developer evaluation: testing the AI")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        st.error("GEMINI_API_KEY not found.")
        return

    # Test 1: does the search find the right note?
    if st.button("Run retrieval test", key="eval_retrieval_button"):
        retriever = get_retriever(api_key)
        with st.spinner("Testing retrieval..."):
            rows, percent = evaluate_retrieval(retriever)
        st.session_state["eval_retrieval"] = (rows, percent)

    retrieval = st.session_state.get("eval_retrieval")
    if retrieval:
        rows, percent = retrieval
        st.metric("Retrieval accuracy", f"{percent}%")
        for row in rows:
            icon = "✅" if row["Found"] == "Yes" else "❌"
            st.write(f"{icon} **{row['Role']}**: expected note `{row['Expected note']}`")

    # Test 2: AI judge scores the roadmap
    if st.button("Score my roadmap", key="eval_judge_button"):
        result = st.session_state.get("rag_result")
        if not result:
            st.warning("Generate your AI roadmap first, then click this button.")
        else:
            text, docs, backend = result
            client = LLMClient("Gemini", api_key)
            with st.spinner("AI is judging your roadmap..."):
                try:
                    score, feedback = judge_roadmap(client, profile["role"], text, docs)
                except Exception as error:
                    st.error(f"AI error: {error}")
                    return
            st.session_state["eval_judge"] = (score, feedback)

    judged = st.session_state.get("eval_judge")
    if judged:
        score, feedback = judged
        st.metric("Roadmap score", f"{score}/10")
        st.write(feedback)


# ======================================================================
# 5. ROUTER  (runs every time; decides what to show)
# ======================================================================
if st.session_state["profile"] is None:
    show_form()
else:
    profile = st.session_state["profile"]
    show_dashboard(profile)  # sidebar + Home page

    pages = get_pages()
    page = st.session_state["page"]
    if page not in pages:
        page = "Home"
    index = pages.index(page)

    if page in PAGE_HEADERS:
        page_header(profile["name"], *PAGE_HEADERS[page])

    if page == "Roadmap":
        show_skills(profile)
        show_ai_roadmap(profile)
    elif page == "Jobs":
        show_jobs(profile)
    elif page == "Evaluation":
        page_header("Developer", TROPHY, EVALUATION_QUOTES, "#1D9E75", "#378ADD")
        show_evaluation(profile)
    elif page == "Interview Tips":
        show_tips()
    elif page == "Try Again":
        show_retry()
    elif page == "Career Tips":
        show_career_tips()
    elif page == "AI Coach":
        show_ai_coach()
    elif page == "Motivation":
        show_motivation()
    elif page == "Watch and Win":
        show_videos()
    elif page == "My Progress":
        show_progress(profile)

    # Back / Next buttons, built from the page list
    st.markdown("<br><br>", unsafe_allow_html=True)
    _, left, right, _ = st.columns([1, 1, 1, 1])
    if index > 0:
        left.button("⬅ Back", on_click=go_to, args=(pages[index - 1],), width="stretch")
    if index < len(pages) - 1:
        right.button("Next ➡", on_click=go_to, args=(pages[index + 1],), width="stretch")

if st.session_state.pop("scroll_top", False):
    scroll_to_top()

st.divider()
st.markdown(
    "<p style='text-align:center; color:#94a3b8; font-size:14px;'>"
    "CareerPilot_AI · Your career takes flight · Built with Python and Streamlit</p>",
    unsafe_allow_html=True,
)    