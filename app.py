import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageOps
import io
import json
import csv
import os
import base64
import random
from datetime import datetime
from questions import QUIZ_DATA

st.set_page_config(page_title="StepCodeKg — Python Платформасы", page_icon="🐍", layout="wide")

DB_FILE = "students_db.json"

def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_db(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

if "page" not in st.session_state:
    st.session_state.page = "home"
if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "active_level" not in st.session_state:
    st.session_state.active_level = None
if "slide_idx" not in st.session_state:
    st.session_state.slide_idx = 0
if "q_index" not in st.session_state:
    st.session_state.q_index = 0
if "temp_answers" not in st.session_state:
    st.session_state.temp_answers = {}
if "last_result" not in st.session_state:
    st.session_state.last_result = None

def set_page_style(page_type):
    themes = {
        "home": "radial-gradient(circle at 20% 25%, #1e3a8a 0%, #090d1e 50%, #1e1b4b 100%)",
        "student_login": "radial-gradient(circle at 80% 20%, #0f766e 0%, #090d1e 55%, #172554 100%)",
        "student_dash": "radial-gradient(circle at 15% 80%, #312e81 0%, #090d1e 55%, #0c4a6e 100%)",
        "test_run": "radial-gradient(circle at 50% 15%, #1d4ed8 0%, #060918 65%, #1e1b4b 100%)",
        "congrats": "radial-gradient(circle at 50% 50%, #4c1d95 0%, #090d1e 60%, #065f46 100%)",
        "mentor": "radial-gradient(circle at 85% 75%, #701a75 0%, #090d1e 55%, #1e3a8a 100%)"
    }
    bg_grad = themes.get(page_type, themes["home"])
    py_icon = "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMjggMTI4Ij48cGF0aCBmaWxsPSIjMzhiZGY4IiBkPSJNNjMuNCAxMC42Yy0yNy4xIDAtMjUuNCAxMS44LTI1LjQgMTEuOGwuMDMgMTIuMmgyNS45djMuN0gyNy43UzEwLjYgMzYuMyAxMC42IDYzLjRzMTUuMSAyNi4xIDE1LjEgMjYuMWg5Vjc2LjlzLS41LTE1LjEgMTQuOS0xNS4xaDI1LjZzMTQuNC4yIDE0LjQtMTMuOVYyNC44UzkxLjcgMTAuNiA2My40IDEwLjZ6TTQ5LjEgMTguOGE0LjYgNC42IDAgMSAxIDAgOS4zIDQuNiA0LjYgMCAwIDEgMC05LjN6Ii8+PHBhdGggZmlsbD0iI2ZmZDQzYiIgZD0iTTY0LjYgMTE3LjRjMjcuMSAwIDI1LjQtMTEuOCAyNS40LTExLjhsLS4wMy0xMi4ySDY0LjF2LTMuN2gzNi4yczE3LjEgMS45IDE3LjEtMjUuMi0xNS4xLTI2LjEtMTUuMS0yNi4xaC05djEyLjZzLjUgMTUuMS0xNC45IDE1LjFINTIuOXMtMTQuNC0uMi0xNC40IDEzLjl2MjMuMXMtMi4yIDE0LjIgMjYuMSAxNC4yem0xNC4zLTguMmE0LjYgNC42IDAgMSAxIDAgOS4zIDQuNiA0LjYgMCAwIDEgMC05LjN6Ii8+PC9zdmc+"


    css = f"""
    <style>
    .stApp {{
        background-color: #090d1e;
        background-image: 
            linear-gradient(rgba(56, 189, 248, 0.08) 1px, transparent 1px),
            linear-gradient(90deg, rgba(56, 189, 248, 0.08) 1px, transparent 1px),
            {bg_grad};
        background-size: 45px 45px, 45px 45px, 100% 100%;
        color: #ffffff;
    }}

    }}
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 22px;
        padding: 20px;
        backdrop-filter: blur(12px);
    }}
    .floating-container {{
        position: fixed;
        top: 0; left: 0; width: 100%; height: 100%;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
    }}
    .float-box {{
        position: absolute;
        width: 75px; height: 75px;
        background: rgba(56, 189, 248, 0.12);
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 18px;
        backdrop-filter: blur(4px);
        display: flex; align-items: center; justify-content: center;
        animation: floatAnim 12s infinite ease-in-out;
    }}
    .float-box img {{ width: 40px; height: 40px; opacity: 0.8; }}
    .box1 {{ top: 12%; left: 8%; animation-delay: 0s; }}
    .box2 {{ top: 68%; left: 12%; animation-delay: 2s; width: 90px; height: 90px; }}
    .box3 {{ top: 20%; right: 10%; animation-delay: 4s; }}
    .box4 {{ top: 72%; right: 14%; animation-delay: 1s; width: 85px; height: 85px; }}
    .box5 {{ top: 45%; left: 48%; animation-delay: 3s; width: 60px; height: 60px; }}
    @keyframes floatAnim {{
        0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
        50% {{ transform: translateY(-28px) rotate(12deg); }}
    }}
    .hero-ai-space {{
        position: relative; width: 220px; height: 220px;
        margin: 10px auto 20px auto; border-radius: 50%;
        background: radial-gradient(circle, rgba(56,189,248,0.35) 0%, rgba(168,85,247,0.18) 55%, rgba(0,0,0,0) 75%);
        display: flex; align-items: center; justify-content: center;
        box-shadow: 0 0 60px rgba(56, 189, 248, 0.45);
        animation: pulseGlow 4s infinite alternate;
    }}
    .hero-ai-space img {{
        width: 125px; height: 125px;
        filter: drop-shadow(0 0 22px rgba(255, 212, 59, 0.85));
        animation: hoverIcon 3.5s infinite ease-in-out;
    }}
    @keyframes pulseGlow {{
        0% {{ box-shadow: 0 0 35px rgba(56, 189, 248, 0.4), inset 0 0 25px rgba(168, 85, 247, 0.4); }}
        100% {{ box-shadow: 0 0 80px rgba(255, 212, 59, 0.6), inset 0 0 40px rgba(56, 189, 248, 0.6); }}
    }}
    @keyframes hoverIcon {{
        0%, 100% {{ transform: translateY(-6px) scale(1); }}
        50% {{ transform: translateY(8px) scale(1.06); }}
    }}
    .main-title {{
        text-align: center; font-size: 46px; font-weight: 800;
        background: linear-gradient(90deg, #38bdf8, #ffd43b, #a855f7);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
    }}
    .sub-title {{ text-align: center; font-size: 20px; color: #cbd5e1; margin-bottom: 24px; }}
    .top-badge {{ text-align: center; font-size: 14px; letter-spacing: 2px; color: #38bdf8; font-weight: 700; margin-bottom: 10px; }}
    .stButton > button {{
        border-radius: 14px; font-weight: 600; padding: 12px 24px;
        border: 1px solid rgba(56, 189, 248, 0.5);
        background: linear-gradient(135deg, #2563eb 0%, #3b82f6 100%);
        color: white; transition: all 0.25s ease; width: 100%;
    }}
    .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(59, 130, 246, 0.55);
        border-color: #ffd43b;
    }}
        div[role="radiogroup"] label {{
        background: rgba(15, 23, 42, 0.85) !important;
        border: 1px solid rgba(56, 189, 248, 0.45) !important;
        border-radius: 12px !important;
        padding: 12px 16px !important;
        margin-bottom: 10px !important;
        transition: all 0.2s ease !important;
    }}
    div[role="radiogroup"] label:hover {{
        border-color: #ffd43b !important;
        background: rgba(30, 41, 59, 0.95) !important;
    }}
    div[role="radiogroup"] label p,
    div[role="radiogroup"] label span,
    div[role="radiogroup"] label div,
    .stRadio > label p {{
        color: #ffffff !important;
        font-size: 17px !important;
        font-weight: 500 !important;
    }}
        /* Форманын жазууларын жана баскычтарын даана көрсөтүү */
    .stTextInput label p, .stSelectbox label p, .stFileUploader label p {{
        color: #ffffff !important;
        font-weight: 600 !important;
        font-size: 16px !important;
    }}
    [data-testid="stFormSubmitButton"] button {{
        background: linear-gradient(135deg, #2563eb 0%, #3b82f6 100%) !important;
        color: #ffffff !important;
        border: 1px solid #38bdf8 !important;
        font-weight: 700 !important;
        width: 100% !important;
    }}
    [data-testid="stFormSubmitButton"] button p {{
        color: #ffffff !important;
    }}
        /* Excel жана Сертификат жүктөө баскычтарын кочкул жашыл, ак жазуулуу кылуу */
    [data-testid="stDownloadButton"] button {{
        background: linear-gradient(135deg, #15803d 0%, #16a34a 100%) !important;
        color: #ffffff !important;
        border: 2px solid #86efac !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        padding: 10px 20px !important;
        width: 100% !important;
    }}
    [data-testid="stDownloadButton"] button p,
    [data-testid="stDownloadButton"] button span {{
        color: #ffffff !important;
        font-size: 16px !important;
    }}
    [data-testid="stDownloadButton"] button:hover {{
        background: #22c55e !important;
        border-color: #ffffff !important;
    }}

    
    </style>
    <div class="floating-container">
        <div class="float-box box1"><img src="{py_icon}"></div>
        <div class="float-box box2"><img src="{py_icon}"></div>
        <div class="float-box box3"><img src="{py_icon}"></div>
        <div class="float-box box4"><img src="{py_icon}"></div>
        <div class="float-box box5"><img src="{py_icon}"></div>
    </div>
    """
    st.markdown(css, unsafe_allow_html=True)

def create_certificate(name, scores_dict, avatar_b64, class_info="", cert_num="001"):
    width, height = 1200, 800
    cert = Image.new("RGB", (width, height), "#f8fafc")
    draw = ImageDraw.Draw(cert)

    # Сол жактагы караңгы кибер-панель
    left_w = 420
    draw.rectangle([0, 0, left_w, height], fill="#060c24")
    draw.rectangle([left_w, 0, left_w + 8, height], fill="#ffd43b")
    draw.rectangle([18, 18, width - 18, height - 18], outline="#38bdf8", width=4)

    def get_font(size, bold=False):
        font_paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
            "arialbd.ttf" if bold else "arial.ttf"
        ]
        for fp in font_paths:
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                continue
        return ImageFont.load_default()

    f_title = get_font(48, bold=True)
    f_sub = get_font(22, bold=True)
    f_name = get_font(30, bold=True)
    f_body = get_font(20, bold=False)
    f_small = get_font(17, bold=False)
    f_badge = get_font(22, bold=True)

    # Сол панель: Аталышы жана Аватарка
    draw.text((left_w // 2, 55), "STEPCODE.KG", fill="#38bdf8", font=f_sub, anchor="mm")
    draw.text((left_w // 2, 85), f"СЕРТИФИКАТ № SC-{cert_num}", fill="#ffd43b", font=f_small, anchor="mm")

    avatar_y = 120
    if avatar_b64:
        try:
            avatar_bytes = base64.b64decode(avatar_b64)
            avatar = Image.open(io.BytesIO(avatar_bytes)).convert("RGBA")
            avatar = ImageOps.fit(avatar, (175, 175), centering=(0.5, 0.5))
            mask = Image.new("L", (175, 175), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, 175, 175), fill=255)
            cert.paste(avatar, (left_w // 2 - 87, avatar_y), mask)
        except Exception:
            pass
    else:
        draw.ellipse((left_w // 2 - 87, avatar_y, left_w // 2 + 87, avatar_y + 175), fill="#1e293b")

    draw.ellipse((left_w // 2 - 90, avatar_y - 3, left_w // 2 + 90, avatar_y + 178), outline="#ffd43b", width=5)

    # Окуучунун аты-жөнү жана классы
    name_lines = name.upper().split()
    y_cursor = 330
    for part in name_lines[:3]:
        draw.text((left_w // 2, y_cursor), part, fill="#ffffff", font=f_name, anchor="mm")
        y_cursor += 35

    if class_info:
        draw.text((left_w // 2, y_cursor + 6), class_info.upper(), fill="#38bdf8", font=f_small, anchor="mm")

    # Жалпы упай кутучасы
    total_score = sum(scores_dict.values())
    max_score = len(QUIZ_DATA) * 30
    percent = round((total_score / max_score) * 100, 1)
    grade_num, _, _ = get_grade(total_score, max_score)

    draw.rounded_rectangle([45, 455, left_w - 45, 545], radius=16, fill="#111c44", outline="#38bdf8", width=2)
    draw.text((left_w // 2, 480), "ЖАЛПЫ ЖЫЙЫНТЫК", fill="#94a3b8", font=f_small, anchor="mm")
    draw.text((left_w // 2, 515), f"{total_score} / {max_score} ({percent}%) — Баа: {grade_num}", fill="#ffd43b", font=f_badge, anchor="mm")

    # 4-сүрөттөгүдөй Хрусталь Python Сыйлык-Статуэткасы (Подиумда)
    cx, cy = left_w // 2, 650
    # Подиум
    draw.ellipse((cx - 75, cy + 55, cx + 75, cy + 85), fill="#0284c7", outline="#38bdf8", width=3)
    draw.rectangle((cx - 75, cy + 70, cx + 75, cy + 105), fill="#0f172a")
    # Хрусталь алты бурчтук
    hex_pts = [(cx, cy - 60), (cx + 55, cy - 28), (cx + 55, cy + 28), (cx, cy + 60), (cx - 55, cy + 28), (cx - 55, cy - 28)]
    draw.polygon(hex_pts, fill="#0c4a6e", outline="#7dd3fc", width=4)
    # Ичиндеги көк-сары Python белгиси
    draw.rounded_rectangle([cx - 24, cy - 26, cx + 10, cy + 4], radius=10, fill="#38bdf8")
    draw.rounded_rectangle([cx - 10, cy - 4, cx + 24, cy + 26], radius=10, fill="#ffd43b")
    draw.ellipse((cx - 16, cy - 20, cx - 10, cy - 14), fill="#060c24")
    draw.ellipse((cx + 10, cy + 14, cx + 16, cy + 20), fill="#060c24")

    # Оң панель: Сертификат тексти жана Деңгээлдер
    right_center = left_w + (width - left_w) // 2
    draw.text((right_center, 85), "СЕРТИФИКАТ", fill="#0f172a", font=f_title, anchor="mm")
    draw.line([(left_w + 120, 125), (width - 120, 125)], fill="#38bdf8", width=4)

    draw.text((right_center, 170), "Бул расмий сертификат жогорудагы окуучунун", fill="#475569", font=f_body, anchor="mm")
    draw.text((right_center, 202), "«Python программалоо тили» курсун ийгиликтүү", fill="#0f172a", font=f_sub, anchor="mm")
    draw.text((right_center, 234), "аяктагандыгын тастыктайт.", fill="#475569", font=f_body, anchor="mm")

    draw.text((left_w + 60, 295), "Бөлүмдөр боюнча жетишкендиктер:", fill="#0f172a", font=f_sub)
    bar_y = 340
    for lvl in QUIZ_DATA.keys():
        parts = lvl.split(":")
        short_lvl = parts + ": " + parts.strip()[:26] if len(parts) > 1 else lvl[:30]
        sc = scores_dict.get(lvl, 0)
        lvl_pct = int((sc / 30) * 100)
        bar_color = "#16a34a" if lvl_pct > 80 else ("#2563eb" if lvl_pct > 55 else "#d97706")

        draw.text((left_w + 60, bar_y), f"{short_lvl}", fill="#334155", font=f_small)
        draw.text((width - 60, bar_y), f"{sc}/30 ({lvl_pct}%)", fill=bar_color, font=f_small, anchor="ra")

        bar_x1, bar_x2 = left_w + 60, width - 60
        draw.rounded_rectangle([bar_x1, bar_y + 24, bar_x2, bar_y + 38], radius=7, fill="#e2e8f0")
        fill_w = int((bar_x2 - bar_x1) * (lvl_pct / 100))
        if fill_w > 0:
            draw.rounded_rectangle([bar_x1, bar_y + 24, bar_x1 + fill_w, bar_y + 38], radius=7, fill=bar_color)

        bar_y += 72

    today = datetime.now().strftime("%d.%m.%Y")
    draw.line([(left_w + 60, 690), (width - 60, 690)], fill="#cbd5e1", width=2)
    draw.text((left_w + 60, 725), f"Берилген күнү: {today}", fill="#475569", font=f_small)
    draw.text((width - 60, 725), "Ментор: StepCodeKg AI 🐍", fill="#2563eb", font=f_sub, anchor="ra")

    buf = io.BytesIO()
    cert.save(buf, format="PNG")
    return buf.getvalue()

def create_certificate(name, scores_dict, avatar_b64, class_info=""):
    width, height = 1200, 800
    cert = Image.new("RGB", (width, height), "#f8fafc")
    draw = ImageDraw.Draw(cert)

    left_w = 400
    draw.rectangle([0, 0, left_w, height], fill="#0f172a")
    draw.rectangle([left_w, 0, left_w + 8, height], fill="#ffd43b")
    draw.rectangle([18, 18, width - 18, height - 18], outline="#38bdf8", width=4)

    def get_font(size, bold=False):
        font_names = ["DejaVuSans-Bold.ttf", "arialbd.ttf"] if bold else ["DejaVuSans.ttf", "arial.ttf"]
        for fn in font_names:
            try:
                return ImageFont.truetype(fn, size)
            except Exception:
                continue
        return ImageFont.load_default()


    f_title = get_font(48, bold=True)
    f_sub = get_font(22, bold=True)
    f_name = get_font(32, bold=True)
    f_body = get_font(20, bold=False)
    f_small = get_font(17, bold=False)
    f_badge = get_font(24, bold=True)

    # Сол панель: Аталышы жана Аватарка
    draw.text((left_w // 2, 65), "STEPCODE.KG", fill="#38bdf8", font=f_sub, anchor="mm")
    draw.text((left_w // 2, 95), "PYTHON ACADEMY", fill="#94a3b8", font=f_small, anchor="mm")

    avatar_y = 140
    if avatar_b64:
        try:
            avatar_bytes = base64.b64decode(avatar_b64)
            avatar = Image.open(io.BytesIO(avatar_bytes)).convert("RGBA")
            avatar = ImageOps.fit(avatar, (190, 190), centering=(0.5, 0.5))
            mask = Image.new("L", (190, 190), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, 190, 190), fill=255)
            cert.paste(avatar, (left_w // 2 - 95, avatar_y), mask)
        except Exception:
            pass
    else:
        draw.ellipse((left_w // 2 - 95, avatar_y, left_w // 2 + 95, avatar_y + 190), fill="#1e293b")
        draw.text((left_w // 2, avatar_y + 95), "🐍", fill="#ffd43b", font=f_title, anchor="mm")

    draw.ellipse((left_w // 2 - 98, avatar_y - 3, left_w // 2 + 98, avatar_y + 193), outline="#ffd43b", width=5)

    # Окуучунун аты-жөнү жана классы
    name_lines = name.upper().split()
    y_cursor = 365
    for part in name_lines[:3]:
        draw.text((left_w // 2, y_cursor), part, fill="#ffffff", font=f_name, anchor="mm")
        y_cursor += 38

    if class_info:
        draw.text((left_w // 2, y_cursor + 8), class_info.upper(), fill="#38bdf8", font=f_small, anchor="mm")

    # Жалпы упай жана Алтын Медаль
    total_score = sum(scores_dict.values())
    max_score = len(QUIZ_DATA) * 30
    percent = round((total_score / max_score) * 100, 1)

    draw.rounded_rectangle([45, 515, left_w - 45, 615], radius=18, fill="#1e293b", outline="#38bdf8", width=2)
    draw.text((left_w // 2, 545), "ЖАЛПЫ ЖЫЙЫНТЫК", fill="#94a3b8", font=f_small, anchor="mm")
    draw.text((left_w // 2, 582), f"{total_score} / {max_score} ({percent}%)", fill="#ffd43b", font=f_badge, anchor="mm")

    draw.ellipse((left_w // 2 - 48, 645, left_w // 2 + 48, 741), fill="#ffd43b", outline="#ffffff", width=3)
    draw.text((left_w // 2, 693), "PRO", fill="#0f172a", font=f_badge, anchor="mm")

    # Оң панель: Сертификат тексти жана Деңгээлдердин баасы
    right_center = left_w + (width - left_w) // 2
    draw.text((right_center, 85), "СЕРТИФИКАТ", fill="#0f172a", font=f_title, anchor="mm")
    draw.line([(left_w + 120, 125), (width - 120, 125)], fill="#38bdf8", width=4)

    draw.text((right_center, 170), "Бул расмий сертификат жогорудагы окуучунун", fill="#475569", font=f_body, anchor="mm")
    draw.text((right_center, 202), "«Python программалоо тили» курсун ийгиликтүү", fill="#0f172a", font=f_sub, anchor="mm")
    draw.text((right_center, 234), "аяктагандыгын тастыктайт.", fill="#475569", font=f_body, anchor="mm")

    draw.text((left_w + 60, 295), "Бөлүмдөр боюнча жетишкендиктер:", fill="#0f172a", font=f_sub)
    bar_y = 340
    for lvl in QUIZ_DATA.keys():
        parts = lvl.split(":")
        short_lvl = parts[0] + ": " + parts[1].strip()[:26] if len(parts) > 1 else lvl[:30]

        sc = scores_dict.get(lvl, 0)
        lvl_pct = int((sc / 30) * 100)
        bar_color = "#16a34a" if lvl_pct >= 85 else ("#2563eb" if lvl_pct >= 70 else "#d97706")

        draw.text((left_w + 60, bar_y), f"{short_lvl}", fill="#334155", font=f_small)
        draw.text((width - 60, bar_y), f"{sc}/30 ({lvl_pct}%)", fill=bar_color, font=f_small, anchor="ra")

        bar_x1, bar_x2 = left_w + 60, width - 60
        draw.rounded_rectangle([bar_x1, bar_y + 24, bar_x2, bar_y + 38], radius=7, fill="#e2e8f0")
        fill_w = int((bar_x2 - bar_x1) * (lvl_pct / 100))
        if fill_w > 0:
            draw.rounded_rectangle([bar_x1, bar_y + 24, bar_x1 + fill_w, bar_y + 38], radius=7, fill=bar_color)

        bar_y += 72

    today = datetime.now().strftime("%d.%m.%Y")
    draw.line([(left_w + 60, 690), (width - 60, 690)], fill="#cbd5e1", width=2)
    draw.text((left_w + 60, 725), f"Берилген күнү: {today}", fill="#475569", font=f_small)
    draw.text((width - 60, 725), "Ментор: StepCodeKg AI 🐍", fill="#2563eb", font=f_sub, anchor="ra")

    buf = io.BytesIO()
    cert.save(buf, format="PNG")
    return buf.getvalue()
def get_grade(score, total=30):
    percent = (score / total) * 100
    if percent > 80:
        return "5", "Азаматсың! (Эң жакшы)", "#22c55e"
    elif percent > 55:
        return "4", "Жакшы!", "#38bdf8"
    elif percent > 35:
        return "3", "Канааттандырарлык", "#eab308"
    else:
        return "2", "Кайра даярдан!", "#ef4444"


def render_graphical_evaluation(scores_dict):
    st.subheader("📊 Жыйынтык жана Баалоо")
    total_sc = sum(scores_dict.values())
    max_sc = len(QUIZ_DATA) * 30
    pct = round((total_sc / max_sc) * 100, 1) if max_sc > 0 else 0
    grade_num, grade_text, grade_color = get_grade(total_sc, max_sc)

    dash_len = int((pct / 100) * 251)
    gauge_html = f"""
    <div style="background: rgba(255,255,255,0.95); color: #1e293b; border-radius: 20px; padding: 24px; text-align: center; box-shadow: 0 8px 25px rgba(0,0,0,0.25);">
        <div style="background: #22c55e; color: white; font-weight: bold; padding: 8px 16px; border-radius: 10px; font-size: 18px; margin-bottom: 15px;">
            ⭐ Жыйынтык (Результат)
        </div>
        <svg viewBox="0 0 200 115" style="width: 240px; margin: 0 auto; display: block;">
            <path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="#e2e8f0" stroke-width="18" stroke-linecap="round"/>
            <path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="{grade_color}" stroke-width="18" stroke-linecap="round" stroke-dasharray="{dash_len} 251"/>
            <text x="100" y="88" text-anchor="middle" font-size="28" font-weight="800" fill="{grade_color}">{pct}%</text>
            <text x="20" y="113" text-anchor="middle" font-size="11" fill="#64748b">0</text>
            <text x="180" y="113" text-anchor="middle" font-size="11" fill="#64748b">100</text>
        </svg>
        <div style="margin-top: 10px; font-size: 20px; font-weight: 700; display: flex; align-items: center; justify-content: center; gap: 12px;">
            <span>Бааңыз: {grade_text}</span>
            <span style="display: inline-flex; align-items: center; justify-content: center; width: 44px; height: 44px; border-radius: 50%; border: 4px solid {grade_color}; color: {grade_color}; font-size: 24px; font-weight: 900;">{grade_num}</span>
        </div>
        <div style="margin-top: 14px; font-size: 16px; color: #475569;">
            Топтогон упай: <b>{total_sc} / {max_sc}</b>
        </div>
    </div>
    """
    st.markdown(gauge_html, unsafe_allow_html=True)

# ================= 1. БАШКЫ БЕТ (StepCodeKg) =================
if st.session_state.page == "home":
    set_page_style("home")
    py_icon = "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMjggMTI4Ij48cGF0aCBmaWxsPSIjMzhiZGY4IiBkPSJNNjMuNCAxMC42Yy0yNy4xIDAtMjUuNCAxMS44LTI1LjQgMTEuOGwuMDMgMTIuMmgyNS45djMuN0gyNy43UzEwLjYgMzYuMyAxMC42IDYzLjRzMTUuMSAyNi4xIDE1LjEgMjYuMWg5Vjc2LjlzLS41LTE1LjEgMTQuOS0xNS4xaDI1LjZzMTQuNC4yIDE0LjQtMTMuOVYyNC44UzkxLjcgMTAuNiA2My40IDEwLjZ6TTQ5LjEgMTguOGE0LjYgNC42IDAgMSAxIDAgOS4zIDQuNiA0LjYgMCAwIDEgMC05LjN6Ii8+PHBhdGggZmlsbD0iI2ZmZDQzYiIgZD0iTTY0LjYgMTE3LjRjMjcuMSAwIDI1LjQtMTEuOCAyNS40LTExLjhsLS4wMy0xMi4ySDY0LjF2LTMuN2gzNi4yczE3LjEgMS45IDE3LjEtMjUuMi0xNS4xLTI2LjEtMTUuMS0yNi4xaC05djEyLjZzLjUgMTUuMS0xNC45IDE1LjFINTIuOXMtMTQuNC0uMi0xNC40IDEzLjl2MjMuMXMtMi4yIDE0LjIgMjYuMSAxNC4yem0xNC4zLTguMmE0LjYgNC42IDAgMSAxIDAgOS4zIDQuNiA0LjYgMCAwIDEgMC05LjN6Ii8+PC9zdmc+"

    hero_html = (
        '<div class="top-badge">⚡ ЗАМАНБАП ИНФОРМАТИКА ЖАНА AI МЕЙКИНДИГИ ⚡</div>'
        f'<div class="hero-ai-space"><img src="{py_icon}"></div>'
        '<div class="main-title">Кош келиңиз StepCodeKg\'ге!</div>'
        '<div class="sub-title">Python программалоо тилин оңой жана кызыктуу үйрөнүңүз</div>'
    )
    st.markdown(hero_html, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.container(border=True):
            c1, c2 = st.columns(2)
            with c1:
                if st.button("👨‍🎓 Окуучунун кабинетине кирүү"):
                    st.session_state.page = "student_login"
                    st.rerun()
            st.write("")
            if st.button("📚 Python окуу (Окуу куралы)"):
                st.session_state.slide_idx = 0
                st.session_state.page = "presentation"
                st.rerun()

            with c2:
                if st.button("👨‍🏫 Ментордун кабинетине кирүү"):
                    st.session_state.page = "mentor_login"
                    st.rerun()

# ================= 2. ОКУУЧУНУН КАТТАЛУУ / КИРҮҮ БАРАКЧАСЫ =================
elif st.session_state.page == "student_login":
    set_page_style("student_login")
    if st.button("⬅️ Башкы бетке кайтуу"):
        st.session_state.page = "home"
        st.rerun()

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.container(border=True):
            st.subheader("👨‍🎓 Окуучунун кабинетине кирүү")
            st.write("Аты-жөнүңүздү жазып, классыңызды тандап, сүрөтүңүздү жүктөңүз.")

            with st.form("student_reg"):
                s_name = st.text_input("Аты-жөнүңүз:", placeholder="Мисалы: Асанов Элдос")
                c_cls1, c_cls2 = st.columns(2)
                with c_cls1:
                    s_grade = st.selectbox("Классыңыз:", ["7-класс", "8-класс", "9-класс", "10-класс", "11-класс", "Студент / Башка"])
                with c_cls2:
                    s_letter = st.selectbox("Класс тамгасы:", ["А", "Б", "В", "Жок"])
                s_avatar = st.file_uploader("Сүрөтүңүз (Аватарка):", type=["png", "jpg", "jpeg"])
                submit_s = st.form_submit_button("Кабинетке кирүү 🚀")

                if submit_s:
                    if not s_name.strip():
                        st.error("Сураныч, аты-жөнүңүздү жазыңыз!")
                    else:
                        db = load_db()
                        name_clean = s_name.strip()
                        full_class = s_grade if s_letter == "Жок" else f"{s_grade.split('-')[0]}-«{s_letter}» класс"

                        avatar_b64 = None
                        if s_avatar:
                            avatar_b64 = base64.b64encode(s_avatar.getvalue()).decode("utf-8")
                        elif name_clean in db and db[name_clean].get("avatar"):
                            avatar_b64 = db[name_clean]["avatar"]

                        if name_clean not in db:
                            db[name_clean] = {
                                "class_info": full_class,
                                "avatar": avatar_b64,
                                "scores": {},
                                "cert_approved": False
                            }
                        else:
                            db[name_clean]["class_info"] = full_class
                            if avatar_b64:
                                db[name_clean]["avatar"] = avatar_b64
                        save_db(db)

                        st.session_state.current_user = name_clean
                        st.session_state.page = "student_dash"
                        st.rerun()


# ================= 3. ОКУУЧУНУН КАБИНЕТИ =================
elif st.session_state.page == "student_dash":
    set_page_style("student_dash")
    db = load_db()
    user_name = st.session_state.current_user
    user_data = db.get(user_name, {"avatar": None, "scores": {}, "cert_approved": False})

    top_c1, top_c2 = st.columns([4, 1])
    with top_c1:
        st.title(f"Салам, {user_name}! 👋")
    with top_c2:
        if st.button("🚪 Чыгуу"):
            st.session_state.page = "home"
            st.session_state.current_user = None
            st.rerun()

    col_left, col_right = st.columns([1, 2])
    with col_left:
        with st.container(border=True):
            if user_data.get("avatar"):
                st.image(base64.b64decode(user_data["avatar"]), width=150)
            else:
                st.markdown("# 🐍")
            st.subheader(user_name)            
            st.info(f"🏫 {user_data.get('class_info', 'Класс көрсөтүлгөн эмес')}")

            total_sc = sum(user_data["scores"].values())
            st.metric("Жалпы упай", f"{total_sc} / 120")

    with col_right:
        with st.container(border=True):
            render_graphical_evaluation(user_data["scores"])

    
    with st.container(border=True):
        st.subheader("📖 Окуу куралы жана Презентация")
        st.write("Тест тапшырардан мурун бардык темаларды слайддар аркылуу кайталап чыгыңыз.")
        if st.button("📚 Презентацияны ачуу"):
            st.session_state.slide_idx = 0
            st.session_state.page = "presentation"
            st.rerun()


        st.subheader("🎯 Деңгээлди тандап тестти баштаңыз (Ар биринде 30 суроо)")
        st.caption("Эскертүү: Вариантты белгилегенде автоматтык түрдө кийинки суроо ачылат.")
        lvl_cols = st.columns(2)
        for idx, lvl_name in enumerate(QUIZ_DATA.keys()):
            with lvl_cols[idx % 2]:
                done_mark = "✅" if lvl_name in user_data["scores"] else "▶️"
                if st.button(f"{done_mark} {lvl_name}", key=f"start_{idx}"):
                    st.session_state.active_level = lvl_name
                    st.session_state.q_index = 0
                    st.session_state.temp_answers = {}
                    st.session_state.page = "test_run"
                    st.rerun()

    if len(user_data["scores"]) > 0:
        with st.container(border=True):
            st.subheader("🎓 Сиздин Сертификат")
            if user_data.get("cert_approved") or len(user_data["scores"]) == len(QUIZ_DATA):
                cert_bytes = create_certificate(user_name, user_data["scores"], user_data.get("avatar"), user_data.get("class_info", ""))

                st.image(cert_bytes, width=600)
                st.download_button(
                    "📥 Сертификатты жүктөп алуу (PNG)",
                    data=cert_bytes,
                    file_name=f"StepCodeKg_Certificate_{user_name}.png",
                    mime="image/png"
                )
            else:
                st.info("Бардык 4 деңгээлди тапшырып бүткөндө же Ментор бекиткенде сертификатыңыз ушул жерден ачылат.")
# ================= 4. АВТОМАТТЫК ТЕСТ БАРАКЧАСЫ (1 СУРООДОН) =================
elif st.session_state.page == "test_run":
    set_page_style("test_run")
    lvl = st.session_state.active_level
    questions = QUIZ_DATA[lvl]
    q_idx = st.session_state.q_index
    total_q = len(questions)

    if st.button("❌ Тестти токтотуу жана кабинетке кайтуу"):
        st.session_state.page = "student_dash"
        st.rerun()

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.container(border=True):
            st.subheader(lvl)
            st.progress(q_idx / total_q, text=f"Суроо: {q_idx + 1} / {total_q}")
            current_q = questions[q_idx]
            st.markdown(f"### {q_idx + 1}. {current_q['q']}")

            def on_answer_select():
                chosen = st.session_state[f"radio_{lvl}_{q_idx}"]
                if chosen is not None:
                    st.session_state.temp_answers[q_idx] = chosen
                    if q_idx + 1 < total_q:
                        st.session_state.q_index += 1
                    else:
                        score = sum(1 for i, item in enumerate(questions) if st.session_state.temp_answers.get(i) == item["ans"])
                        db = load_db()
                        uname = st.session_state.current_user
                        db[uname]["scores"][lvl] = score
                        save_db(db)
                        st.session_state.last_result = {"level": lvl, "score": score, "total": total_q}
                        st.session_state.page = "congrats"

            st.radio(
                "Туура вариантты басыңыз (автоматтык түрдө кийинки суроо ачылат):",
                current_q["options"],
                index=None,
                key=f"radio_{lvl}_{q_idx}",
                on_change=on_answer_select
            )

# ================= 5. КУТТУКТОО БАРАКЧАСЫ =================
elif st.session_state.page == "congrats":
    set_page_style("congrats")
    st.balloons()
    db = load_db()
    uname = st.session_state.current_user
    udata = db[uname]
    res = st.session_state.last_result

    col1, col2, col3 = st.columns(3)
    with col2:
        with st.container(border=True):
            if udata.get("avatar"):
                st.image(base64.b64decode(udata["avatar"]), width=160)
            st.markdown(f"## 🎉 Ийгиликтүү тапшырдың, азаматсың, {uname}!")
            st.markdown(f"**Бөлүм:** {res['level']}")
            st.markdown(f"### Жыйынтык: {res['score']} / {res['total']} упай — {get_grade(res['score'])}")
            st.divider()
            render_graphical_evaluation(udata["scores"])
            st.write("")
            if st.button("🏠 Кабинетке кайтуу жана кийинки деңгээлди тапшыруу"):
                st.session_state.page = "student_dash"
                st.rerun()

# ================= 6. МЕНТОРДУН КИРҮҮ БАРАКЧАСЫ =================
elif st.session_state.page == "mentor_login":
    set_page_style("mentor")
    if st.button("⬅️ Башкы бетке кайтуу"):
        st.session_state.page = "home"
        st.rerun()

    col1, col2, col3 = st.columns(3)
    with col2:
        with st.container(border=True):
            st.subheader("👨‍🏫 Ментордун кабинетине кирүү")
            pwd = st.text_input("Cыр сөзүн жазыңыз ", type="password")
            if st.button("Кирүү 🔐"):
                if pwd == st.secrets["MENTOR_PASSWORD"]:

                    st.session_state.page = "mentor_dash"
                    st.rerun()
                else:
                    st.error("Сыр сөз туура эмес!")


# ================= 7. МЕНТОРДУН КАБИНЕТИ =================
elif st.session_state.page == "mentor_dash":
    set_page_style("mentor")
    c1, c2 = st.columns(2)
    with c1:
        st.title("👨‍🏫 Ментордун башкаруу панели")
    with c2:
        if st.button("🚪 Чыгуу"):
            st.session_state.page = "home"
            st.rerun()

    db = load_db()
    if not db:
        st.warning("Азырынча бир да окуучу тест тапшыра элек.")
    else:
        with st.container(border=True):
            st.subheader("📋 Окуучулардын тизмеси жана жыйынтыктары")
                        # Excel (CSV) файл даярдоо
            csv_buf = io.StringIO()
            writer = csv.writer(csv_buf, delimiter=";")
            levels_list = list(QUIZ_DATA.keys())
            headers = ["№", "Аты-жөнү", "Классы"] + [lvl.split(":") for lvl in levels_list] + ["Жалпы упай", "Пайыз (%)", "Жыйынтык баа"]
            writer.writerow(headers)

            max_possible = len(levels_list) * 30
            for i, (st_name, st_info) in enumerate(db.items(), start=1):
                st_scores = st_info.get("scores", {})
                row_scores = [st_scores.get(lvl, 0) for lvl in levels_list]
                tot = sum(row_scores)
                pct_val = round((tot / max_possible) * 100, 1) if max_possible > 0 else 0
                grade_val = get_grade(tot, max_possible)
                writer.writerow([i, st_name, st_info.get("class_info", "-")] + row_scores + [tot, f"{pct_val}%", grade_val])

            csv_bytes = csv_buf.getvalue().encode("utf-8-sig")
            st.download_button(
                label="📊 Бардык жыйынтыктарды Excel (CSV) түрүндө жүктөп алуу",
                data=csv_bytes,
                file_name=f"StepCodeKg_Жыйынтыктар_{datetime.now().strftime('%d_%m_%Y')}.csv",
                mime="text/csv"
            )
            st.divider()

            for student_name, info in db.items():
                with st.expander(f"👤 {student_name} — Жалпы упай: {sum(info['scores'].values())} / 120"):
                    sc_col1, sc_col2 = st.columns(2)
                    with sc_col1:
                        if info.get("avatar"):
                            st.image(base64.b64decode(info["avatar"]), width=120, caption=student_name)
                        else:
                            st.info("Аватаркасы жок")
                    with sc_col2:
                        render_graphical_evaluation(info["scores"])

                    b_col1, b_col2 = st.columns(2)
                    with b_col1:
                        if st.button(f"✅ Сертификат берүүгө уруксат ({student_name})", key=f"app_{student_name}"):
                            db[student_name]["cert_approved"] = True
                            save_db(db)
                            st.success(f"{student_name} үчүн сертификат ачылды!")
                    with b_col2:
                        cert_img = create_certificate(student_name, info["scores"], info.get("avatar"), info.get("class_info", ""))

                        
                        st.download_button(
                            label=f"📥 Сертификатты жүктөө ({student_name})",
                            data=cert_img,
                            file_name=f"Certificate_{student_name}.png",
                            mime="image/png",
                            key=f"dl_{student_name}"
                        )
# ================= 8. PYTHON ПРЕЗЕНТАЦИЯСЫ (ОКУУ КУРАЛЫ) =================
elif st.session_state.page == "presentation":
    # Жумшак, көзгө жагымдуу каныккан көгүш стил
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #0c4a6e 0%, #0369a1 45%, #0284c7 100%) !important;
        color: #f0f9ff !important;
    }
    .slide-card {
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(186, 230, 253, 0.45);
        border-radius: 26px;
        padding: 36px;
        backdrop-filter: blur(16px);
        box-shadow: 0 15px 40px rgba(7, 89, 133, 0.45);
        min-height: 360px;
    }
    .slide-badge {
        display: inline-block;
        background: #38bdf8;
        color: #082f49;
        font-weight: 800;
        padding: 6px 16px;
        border-radius: 20px;
        font-size: 14px;
        margin-bottom: 14px;
    }
    .slide-title {
        font-size: 32px;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 16px;
    }
    .slide-text {
        font-size: 19px;
        line-height: 1.65;
        color: #e0f2fe;
        margin-bottom: 18px;
    }
        /* Презентациядагы баскычтарды кочкул көк жана ак жазуулуу кылуу */
    .stButton > button {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%) !important;
        color: #ffffff !important;
        border: 2px solid #7dd3fc !important;
        border-radius: 14px !important;
        font-weight: 700 !important;
        padding: 12px 24px !important;
        width: 100% !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3) !important;
    }
    .stButton > button p, .stButton > button span {
        color: #ffffff !important;
        font-size: 16px !important;
    }
    .stButton > button:hover {
        background: #ffd43b !important;
        border-color: #ffffff !important;
    }
    .stButton > button:hover p, .stButton > button:hover span {
        color: #0f172a !important;
    }

    </style>
    """, unsafe_allow_html=True)

    
    SLIDES = [
        # --- 1-БӨЛҮМ: PYTHON НЕГИЗДЕРІ (6 слайд) ---
        {
            "part": "1-БӨЛҮМ: PYTHON НЕГИЗДЕРІ",
            "title": "1. Python программалоо тилине киришүү",
            "text": "• <b>Python</b> — 1990-жылдары голландиялык программист <b>Гвидо ван Россум</b> тарабынан иштелип чыккан.<br>• Ал англис тилине жакын, окууга жеңил жана түшүнүктүү тил.<br>• <b>Кроссплатформалуу:</b> Windows, Linux, MacOS системаларында бирдей иштейт.",
            "code": "# Бул комментарий (программа аны окубайт)\nprint('Салам, StepCodeKg!')"
        },
        {
            "part": "1-БӨЛҮМ: PYTHON НЕГИЗДЕРІ",
            "title": "2. IDLE чөйрөсү жана файлдар",
            "text": "• Расмий сайты: <b>www.python.org</b> | Файлдардын кеңейтилиши: <b>.py</b><br>• Интерактивдүү режимде <b>&gt;&gt;&gt;</b> белгиси командаларды киргизүү чакыруусун билдирет.<br>• Файлда жазылган программаны иштетүү үчүн <b>F5</b> баскычы басылат.",
            "code": "# IDLE чөйрөсүндө иштетүү (F5)\nprint('Python орнотулду!')"
        },
        {
            "part": "1-БӨЛҮМ: PYTHON НЕГИЗДЕРІ",
            "title": "3. print() оператору жана атайын белгилер",
            "text": "• <b>print()</b> — экранга текст же сандарды чыгаруучу негизги функция.<br>• <b>\\n</b> — жаңы сапка (кийинки катар) өткөрүү белгиси.<br>• <b>\\t</b> — табуляция (чоң бош орун) калтыруу белгиси.",
            "code": "print('Биринчи сап\\nЭкинчи сап')\nprint('Аты:\\tАсан')"
        },
        {
            "part": "1-БӨЛҮМ: PYTHON НЕГИЗДЕРІ",
            "title": "4. Арифметикалык амалдар",
            "text": "• <b>+</b> (кошуу), <b>-</b> (кемитүү), <b>*</b> (көбөйтүү), <b>/</b> (бөлүү — ар дайым бөлчөк берет).<br>• <b>**</b> — даражага көтөрүү | <b>//</b> — бөлүүнүн бүтүн бөлүгү | <b>%</b> — бөлүүнүн калдыгы.",
            "code": "print(5 ** 2)   # 25 (даража)\nprint(9 // 2)   # 4 (бүтүн бөлүк)\nprint(9 % 5)    # 4 (калдык)"
        },
        {
            "part": "1-БӨЛҮМ: PYTHON НЕГИЗДЕРІ",
            "title": "5. Амалдардын аткарылуу тартиби",
            "text": "• Математикадагыдай эле эң биринчи <b>кашаанын ичи ()</b>, анан даража (**), андан кийин көбөйтүү/бөлүү (*, /, //, %), эң аягында кошуу/кемитүү (+, -) аткарылат.<br>• Квадраттык тамыр чыгаруу үчүн <b>x ** 0.5</b> жазылат.",
            "code": "print(2 * (10 - 4))  # 12\nprint(25 ** 0.5)     # 5.0 (квадраттык тамыр)"
        },
        {
            "part": "1-БӨЛҮМ: PYTHON НЕГИЗДЕРІ",
            "title": "6. Саптарды кошуу жана көбөйтүү",
            "text": "• Эки текстти <b>+</b> белгиси менен бириктирүү <b>конкатенация</b> деп аталат.<br>• Текстти бүтүн санга көбөйтсө (<b>*</b>), ал ошончо жолу кайталанат.<br>• Текстке санды түз кошууга болбойт (<b>TypeError</b> катасы чыгат).",
            "code": "print('Салам' + 'дүйнө')  # Саламдүйнө\nprint('Китеп' * 3)        # КитепКитепКитеп"
        },

        # --- 2-БӨЛҮМ: ӨЗГӨРМӨЛӨР ЖАНА ТИПТЕР (6 слайд) ---
        {
            "part": "2-БӨЛҮМ: ӨЗГӨРМӨЛӨР ЖАНА ТИПТЕР",
            "title": "7. Өзгөрмөлөр жана ат коюу эрежелери",
            "text": "• <b>Өзгөрмө</b> — компьютердин эсинде маани сактоочу аталыш. Ыйгаруу белгиси: <b>=</b><br>• Атын латын тамгасынан же <b>_</b> белгисинен баштоо керек.<br>• <b>Сандан баштоого</b> жана бош орун калтырууга <b>БОЛБОЙТ</b> (мисалы: 23san — ката).",
            "code": "my_answer = 100\nuser2 = 'Айгүл'\nprint(my_answer, user2)"
        },
        {
            "part": "2-БӨЛҮМ: ӨЗГӨРМӨЛӨР ЖАНА ТИПТЕР",
            "title": "8. Негизги маалымат типтери",
            "text": "• <b>int</b> — бүтүн сандар (5, -12, 100)<br>• <b>float</b> — бөлчөк (чыныгы) сандар (3.14, 0.5)<br>• <b>str</b> — тексттик (саптык) маалыматтар ('Мектеп')<br>• <b>bool</b> — логикалык тип (True, False). Тибин билүү: <b>type()</b>",
            "code": "a = 3.5\nprint(type(a))  # <class 'float'>"
        },
        {
            "part": "2-БӨЛҮМ: ӨЗГӨРМӨЛӨР ЖАНА ТИПТЕР",
            "title": "9. Типтерди өзгөртүү жана тегеректөө",
            "text": "• <b>int(3.8)</b> — бөлчөк бөлүгүн алып таштап, 3 санын берет.<br>• <b>round(3.8)</b> — математикалык эреже менен тегеректеп, 4 санын берет.<br>• Бүтүн сан менен бөлчөк санды кошкондо жыйынтык <b>float</b> болот.",
            "code": "print(int(3.8))    # 3\nprint(round(3.8))  # 4\nprint(5 + 2.0)     # 7.0"
        },
        {
            "part": "2-БӨЛҮМ: ӨЗГӨРМӨЛӨР ЖАНА ТИПТЕР",
            "title": "10. Маалымат киргизүү: input()",
            "text": "• <b>input()</b> — колдонуучудан клавиатура аркылуу маалымат сурайт.<br>• Ал киргизилген маалыматты демейки абалда <b>str (текст)</b> түрүндө кабыл алат.<br>• Сан катары эсептөө үчүн <b>int(input())</b> же <b>float(input())</b> колдонулат.",
            "code": "jash = int(input('Жашыңыз канчада? '))\nprint('Кийинки жылы:', jash + 1)"
        },
        {
            "part": "2-БӨЛҮМ: ӨЗГӨРМӨЛӨР ЖАНА ТИПТЕР",
            "title": "11. Саптын узундугу жана индекстери",
            "text": "• <b>len(s)</b> — сапта канча символ (тамга, бош орун) бар экенин аныктайт.<br>• Ар бир символдун өз номери (индекси) бар. Эсептөө <b>0</b> дөн башталат.<br>• <b>[-1]</b> — саптын эң акыркы символун берет.",
            "code": "avto = 'Мерседес'\nprint(len(avto))  # 8\nprint(avto)    # М\nprint(avto[-1])   # с"
        },
        {
            "part": "2-БӨЛҮМ: ӨЗГӨРМӨЛӨР ЖАНА ТИПТЕР",
            "title": "12. Саптар (String) менен иштөө методдору",
            "text": "• <b>.upper()</b> — бардык тамгаларды ЧОҢ тамгага айлантат.<br>• <b>.lower()</b> — бардык тамгаларды кичине тамгага айлантат.<br>• <b>.title()</b> — ар бир сөздүн биринчи тамгасын баш тамга кылат.",
            "code": "soz = 'салам кыргызстан'\nprint(soz.upper())  # САЛАМ КЫРГЫЗСТАН\nprint(soz.title())  # Салам Кыргызстан"
        },

        # --- 3-БӨЛҮМ: ШАРТТУУ ОПЕРАТОРЛОР (6 слайд) ---
        {
            "part": "3-БӨЛҮМ: ШАРТТУУ ОПЕРАТОРЛОР",
            "title": "13. Салыштыруу операторлору",
            "text": "• Эки маанини салыштырганда <b>True</b> же <b>False</b> жыйынтыгы чыгат.<br>• <b>==</b> (барабарбы?), <b>!=</b> (барабар эмеспи?)<br>• <b>&gt;</b> (чоң), <b>&lt;</b> (кичине), <b>&gt;=</b> (чоң же барабар), <b>&lt;=</b> (кичине же барабар).",
            "code": "print(10 > 5)   # True\nprint(7 == 8)   # False\nprint(5 != 3)   # True"
        },
        {
            "part": "3-БӨЛҮМ: ШАРТТУУ ОПЕРАТОРЛОР",
            "title": "14. Шарттуу оператор: if жана абзац кемтиги",
            "text": "• <b>if</b> — эгерде шарт туура болсо, анын ичиндеги буйруктарды аткарат.<br>• Шарттын аягына сөзсүз <b>: (кош чекит)</b> коюлат.<br>• Ички коддор <b>4 бош орун (пробел)</b> же <b>1 Tab</b> (абзац кемтиги) менен жазылат.",
            "code": "temperatura = 30\nif temperatura > 25:\n    print('Бүгүн күн ысык!')"
        },
        {
            "part": "3-БӨЛҮМ: ШАРТТУУ ОПЕРАТОРЛОР",
            "title": "15. Толук тармактануу: if жана else",
            "text": "• Эгер <b>if</b> шарты жалган (False) болсо, анда <b>else</b> (антпесе) блогу иштейт.<br>• <b>else</b> сөзүнөн кийин шарт жазылбайт, дароо кош чекит (<b>:</b>) коюлат.",
            "code": "san = 7\nif san % 2 == 0:\n    print('Жуп сан')\nelse:\n    print('Так сан')"
        },
        {
            "part": "3-БӨЛҮМ: ШАРТТУУ ОПЕРАТОРЛОР",
            "title": "16. Көп баскычтуу шарт: elif",
            "text": "• Бир нече шартты удаалаш текшерүү үчүн <b>elif</b> (антпесе, эгерде) колдонулат.<br>• <b>elif</b> операторун каалаганча колдонсо болот, бирок ал сөзсүз <b>if</b>'тен кийин келет.",
            "code": "ball = 78\nif ball >= 85:\n    print('Баа: 5')\nelif ball >= 70:\n    print('Баа: 4')\nelse:\n    print('Баа: 3')"
        },
        {
            "part": "3-БӨЛҮМ: ШАРТТУУ ОПЕРАТОРЛОР",
            "title": "17. Логикалык операторлор: and, or, not",
            "text": "• <b>and (ЖАНА)</b> — эки шарт тең туура болгондо гана True берет.<br>• <b>or (ЖЕ)</b> — шарттардын бирөөсү эле туура болсо True берет.<br>• <b>not (ЭМЕС)</b> — шартты тескерисине өзгөртөт.",
            "code": "login = 'admin'\nparol = '1234'\nif login == 'admin' and parol == '1234':\n    print('Кош келиңиз!')"
        },
        {
            "part": "3-БӨЛҮМ: ШАРТТУУ ОПЕРАТОРЛОР",
            "title": "18. Камтылган (ички) шарттар",
            "text": "• Бир <b>if</b> блогунун ичине экинчи <b>if</b> шартын жазууга болот.<br>• Бул эки баскычтуу текшерүү жүргүзүү үчүн ыңгайлуу.",
            "code": "jash = 18\npasport = True\nif jash >= 16:\n    if pasport:\n        print('Уруксат берилди')"
        },

        # --- 4-БӨЛҮМ: ЦИКЛДЕР ЖАНА СТРУКТУРАЛАР (6 слайд) ---
        {
            "part": "4-БӨЛҮМ: ЦИКЛДЕР ЖАНА СТРУКТУРАЛАР",
            "title": "19. for цикли жана range() функциясы",
            "text": "• <b>Цикл</b> — белгилүү бир аракеттердин кайталанып аткарылышы (ар бир кадамы — <b>итерация</b>).<br>• <b>range(5)</b> — 0, 1, 2, 3, 4 сандарын түзөт.<br>• <b>range(1, 10, 2)</b> — 1ден 9га чейин 2 кадам менен санайт.",
            "code": "for i in range(1, 6):\n    print(i, 'квадраты =', i ** 2)"
        },
        {
            "part": "4-БӨЛҮМ: ЦИКЛДЕР ЖАНА СТРУКТУРАЛАР",
            "title": "20. while цикли, break жана continue",
            "text": "• <b>while</b> — шарт чын (True) болуп турган учурда тынымсыз иштейт.<br>• <b>break</b> — циклди мөөнөтүнөн мурда токтотуп чыгып кетет.<br>• <b>continue</b> — учурдагы кадамды өткөрүп, кийинкисине секирет.",
            "code": "x = 1\nwhile x <= 5:\n    if x == 3:\n        break\n    print(x)\n    x += 1"
        },
        {
            "part": "4-БӨЛҮМ: ЦИКЛДЕР ЖАНА СТРУКТУРАЛАР",
            "title": "21. Тизмелер (List) жана анын методдору",
            "text": "• <b>Тизме [ ]</b> — бир өзгөрмөдө көп маанилерди сактайт. Индекс <b>0</b> дөн башталат.<br>• <b>.append()</b> — аягына кошот | <b>.insert()</b> — каалаган ордуна кошот.<br>• <b>.remove()</b> — мааниси боюнча өчүрөт | <b>.pop()</b> — акыркысын өчүрөт | <b>.sort()</b> — иреттейт.",
        "code": "san = [5, 2, 9]\nsan.append(1)\nsan.sort()\nprint(san)  #"
},
                {
            "part": "4-БӨЛҮМ: ЦИКЛДЕР ЖАНА СТРУКТУРАЛАР",
            "title": "22. Кортеж (Tuple) жана Сөздүк (Dict)",
            "text": "• Кортеж ( ) — элементтерин өзгөртүүгө болбой турган тизме.\n• Сөздүк { } — 'ачкыч : маани' түгөйүнөн турат.\n• .keys() — ачкычтарды алат | .values() — маанилерди алат.",
            "code": "student = {'аты': 'Алия', 'баа': 5}\nprint(student['аты'])\nprint(list(student.keys()))"
        },
        {
            "part": "4-БӨЛҮМ: ЦИКЛДЕР ЖАНА СТРУКТУРАЛАР",
            "title": "23. Функциялар: def, return жана lambda",
            "text": "• def — кайра-кайра колдонула турган өз функциябызды түзүүчү кызматчы сөз.\n• return — функциянын эсептеген жыйынтыгын кайтарат.\n• lambda — аты жок (анонимдик) кыска бир саптуу функция.",
            "code": "def kvadrat(n):\n    return n * n\n\nprint(kvadrat(6))  # 36"
        },
        {
            "part": "4-БӨЛҮМ: ЦИКЛДЕР ЖАНА СТРУКТУРАЛАР",
            "title": "24. Графикалык модулдар: Turtle жана Tkinter",
            "text": "• turtle — экранда ташбаканын изи менен геометриялык фигураларды, оюуларды тартуучу модуль.\n• tkinter — терезе, баскыч (Button), жазуу (Label) сыяктуу графикалык интерфейс (GUI) түзүүчү китепкана.",
            "code": "import turtle\nt = turtle.Turtle()\nt.forward(100)\nt.right(90)"
        }
    ]


    # Жогорку багыттоо панели
    top_p1, top_p2 = st.columns([3, 1]) 
    with top_p1:
        st.title("📚 Python Окуу Презентациясы")
    with top_p2:
        back_label = "⬅️ Кабинетке кайтуу" if st.session_state.current_user else "⬅️ Башкы бетке"
        if st.button(back_label):
            st.session_state.page = "student_dash" if st.session_state.current_user else "home"
            st.rerun()

    idx = st.session_state.slide_idx
    total_s = len(SLIDES)
    cur = SLIDES[idx]

    st.progress((idx + 1) / total_s, text=f"Слайд {idx + 1} / {total_s}")

    # Слайддын негизги карточкасы
    st.markdown(f"""
    <div class="slide-card">
        <div class="slide-badge">{cur['part']}</div>
        <div class="slide-title">{cur['title']}</div>
        <div class="slide-text">{cur['text']}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**💻 Код мисалы:**")
    st.code(cur["code"], language="python")

    # Артка жана Кийинки баскычтары
    nav1, nav2, nav3 = st.columns([1, 2, 1])
    with nav1:
        if idx > 0:
            if st.button("⬅️ Артка"):
                st.session_state.slide_idx -= 1
                st.rerun()
    with nav2:
        if idx == total_s - 1:
            if st.button("🎯 Тест тапшырууга өтүү"):
                st.session_state.page = "student_dash" if st.session_state.current_user else "student_login"
                st.rerun()
    with nav3:
        if idx < total_s - 1:
            if st.button("Кийинки ➡️"):
                st.session_state.slide_idx += 1
                st.rerun()
