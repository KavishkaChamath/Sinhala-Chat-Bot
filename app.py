"""
app.py  —  විමසුම AI
Sinhala Offline Chatbot
Features:
  • Dark / Light mode toggle (top-right corner)
  • Time-based greeting
  • Dual model support (gemma3:4b default, qwen3:4b optional)
  • New Chat button
  • Last 5 chats saved as JSON, reloaded on restart
  • Settings expander in sidebar (functional)
Run with:  streamlit run app.py
"""

import streamlit as st
from datetime import datetime
import json, os, glob

from ollama_client import (
    chat, is_ollama_running, get_available_models,
    get_model_label, is_thinking_model,
)
from config import (
    OLLAMA_MODEL, OLLAMA_MODELS_CONFIG,
    CHAT_HISTORY_DIR, MAX_SAVED_CHATS,
)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="විමසුම AI",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
# CHAT HISTORY HELPERS  (JSON files in chat_histories/)
# ══════════════════════════════════════════════════════════════════════════════
os.makedirs(CHAT_HISTORY_DIR, exist_ok=True)


def _chat_files() -> list[str]:
    """Return saved chat JSON paths sorted newest-first."""
    files = glob.glob(os.path.join(CHAT_HISTORY_DIR, "chat_*.json"))
    return sorted(files, reverse=True)


def save_current_chat(messages: list[dict]) -> None:
    """Save messages to a timestamped JSON file, keep only last 5."""
    if not messages:
        return
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(CHAT_HISTORY_DIR, f"chat_{ts}.json")
    payload = {
        "saved_at": datetime.now().isoformat(timespec="seconds"),
        "title":    messages[0]["content"][:60] if messages else "සංවාදය",
        "messages": messages,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    # Prune: keep only MAX_SAVED_CHATS newest files
    all_files = _chat_files()
    for old in all_files[MAX_SAVED_CHATS:]:
        try:
            os.remove(old)
        except OSError:
            pass


def load_chat(path: str) -> list[dict]:
    """Load messages from a saved JSON file."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data.get("messages", [])
    except Exception:
        return []


def chat_file_label(path: str) -> str:
    """Return a human-friendly label for a saved chat file."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        saved_at = data.get("saved_at", "")
        title    = data.get("title", "සංවාදය")[:40]
        dt       = datetime.fromisoformat(saved_at)
        return f"{dt.strftime('%Y-%m-%d %H:%M')}  —  {title}"
    except Exception:
        return os.path.basename(path)


# ══════════════════════════════════════════════════════════════════════════════
# TIME GREETING
# ══════════════════════════════════════════════════════════════════════════════
def get_greeting() -> tuple[str, str]:
    hour = datetime.now().hour
    if 6 <= hour < 12:
        return "සුභ උදෑසනක්!", "🌤️"
    elif 12 <= hour < 14:
        return "සුභ දහවලක්!", "☀️"
    elif 14 <= hour < 18:
        return "සුభ සවසක්!", "🌇"
    else:
        return "සුභ රාත්‍රියක්!", "🌙"


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE  (initialise once)
# ══════════════════════════════════════════════════════════════════════════════
if "messages"       not in st.session_state: st.session_state.messages       = []
if "selected_model" not in st.session_state: st.session_state.selected_model = OLLAMA_MODEL
if "last_model"     not in st.session_state: st.session_state.last_model     = OLLAMA_MODEL
if "dark_mode"      not in st.session_state: st.session_state.dark_mode      = False
if "temperature"    not in st.session_state: st.session_state.temperature    = 0.7
if "max_tokens"     not in st.session_state: st.session_state.max_tokens     = 512


# ══════════════════════════════════════════════════════════════════════════════
# THEME VARIABLES  (resolved once, used everywhere)
# ══════════════════════════════════════════════════════════════════════════════
DARK = st.session_state.dark_mode

# Palette
if DARK:
    BG_APP      = "#0f0f1a"
    BG_SIDEBAR  = "#16162a"
    BG_CARD     = "#1e1e35"
    BG_INPUT    = "#1e1e35"
    BG_BUBBLE_U = "#2a2a50"
    BG_BUBBLE_A = "#1a1a2e"
    TEXT_PRI    = "#e8e4ff"
    TEXT_SEC    = "#a89fd0"
    TEXT_MUT    = "#6b6490"
    BORDER      = "#2e2e50"
    ACCENT      = "#7c3aed"
    ACCENT2     = "#4f46e5"
    HEADER_GRD  = "linear-gradient(135deg,#2d1b69 0%,#4c1d95 100%)"
    GREET_BG    = "#1e1e35"
    GREET_BDR   = "#4f46e5"
    ERR_BG      = "#2d1518"
    ERR_BDR     = "#ef4444"
    ERR_TXT     = "#fca5a5"
    METRIC_BG   = "#1e1e35"
    SCROLL_TH   = "#4f46e5"
    COLLAPSED_GRD = "linear-gradient(135deg,#2d1b69,#4c1d95)"
else:
    BG_APP      = "linear-gradient(135deg,#f0f4ff 0%,#fafafa 60%,#f5f0ff 100%)"
    BG_SIDEBAR  = "#ffffff"
    BG_CARD     = "#ffffff"
    BG_INPUT    = "#ffffff"
    BG_BUBBLE_U = "#eef2ff"
    BG_BUBBLE_A = "#fafafa"
    TEXT_PRI    = "#1f2937"
    TEXT_SEC    = "#374151"
    TEXT_MUT    = "#9ca3af"
    BORDER      = "#e8e4ff"
    ACCENT      = "#7c3aed"
    ACCENT2     = "#4f46e5"
    HEADER_GRD  = "linear-gradient(135deg,#4f46e5 0%,#7c3aed 100%)"
    GREET_BG    = "#ffffff"
    GREET_BDR   = "#7c3aed"
    ERR_BG      = "#fff1f2"
    ERR_BDR     = "#ef4444"
    ERR_TXT     = "#991b1b"
    METRIC_BG   = "#f5f3ff"
    SCROLL_TH   = "#c4b5fd"
    COLLAPSED_GRD = "linear-gradient(135deg,#4f46e5,#7c3aed)"


# ══════════════════════════════════════════════════════════════════════════════
# CSS  — existing styles kept intact, dark-mode vars injected dynamically
# ══════════════════════════════════════════════════════════════════════════════
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Sinhala:wght@300;400;500;600&family=Inter:wght@300;400;500&display=swap');

/* ── existing base styles (unchanged) ── */
html, body, [class*="css"], .stMarkdown, .stChatMessage, textarea, input {{
    font-family: 'Noto Sans Sinhala', 'Iskoola Pota', 'FM Malithi', sans-serif !important;
}}
.stChatMessage {{ border-radius: 12px; padding: 4px; }}
.stChatInputContainer textarea {{
    font-size: 16px !important;
    font-family: 'Noto Sans Sinhala', sans-serif !important;
}}
.status-online  {{ color: #22c55e; font-weight: 600; }}
.status-offline {{ color: #ef4444; font-weight: 600; }}
.model-badge-gemma {{ background:#d1fae5; color:#065f46; padding:2px 10px;
    border-radius:12px; font-size:0.78rem; font-weight:600; }}
.model-badge-qwen  {{ background:#dbeafe; color:#1e40af; padding:2px 10px;
    border-radius:12px; font-size:0.78rem; font-weight:600; }}
.think-off-badge   {{ background:#fef9c3; color:#854d0e; padding:2px 8px;
    border-radius:12px; font-size:0.75rem; }}

/* ── collapsed sidebar pill (unchanged) ── */
[data-testid="collapsedControl"] {{
    display: flex !important; visibility: visible !important;
    background: {COLLAPSED_GRD} !important;
    border-radius: 0 12px 12px 0 !important;
    padding: 0.5rem 0.6rem !important;
    top: 1.2rem !important; left: 0 !important;
    z-index: 9999 !important;
    box-shadow: 2px 2px 12px rgba(79,70,229,0.25) !important;
    cursor: pointer !important;
}}
[data-testid="collapsedControl"] svg {{ fill: white !important; color: white !important; }}
[data-testid="collapsedControl"]:hover {{ filter: brightness(0.88); }}

/* ══ DARK / LIGHT DYNAMIC STYLES ══════════════════════════════════════════ */

/* App background */
.stApp {{ background: {BG_APP}; color: {TEXT_PRI}; }}

/* Main content */
.block-container {{
    padding-top: 2rem !important;
    padding-bottom: 2rem !important;
    max-width: 780px !important;
}}

/* Sidebar */
[data-testid="stSidebar"] {{
    background: {BG_SIDEBAR} !important;
    border-right: 1px solid {BORDER} !important;
}}
[data-testid="stSidebar"] * {{ color: {TEXT_PRI} !important; }}
[data-testid="stSidebar"] .stButton button {{
    border-radius: 10px !important;
    font-size: 0.88rem !important;
}}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stSlider label,
[data-testid="stSidebar"] caption {{
    color: {TEXT_SEC} !important;
}}

/* Title header card */
.vimasu-header {{
    background: {HEADER_GRD};
    border-radius: 18px;
    padding: 1.4rem 2rem 1.2rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 4px 24px rgba(79,70,229,0.22);
    display: flex;
    align-items: center;
    justify-content: space-between;
}}
.vimasu-header h1 {{
    color: #ffffff !important;
    font-size: 1.9rem !important;
    font-weight: 600 !important;
    margin: 0 0 0.1rem 0 !important;
    letter-spacing: -0.5px;
}}
.vimasu-header .subtitle {{
    color: rgba(255,255,255,0.78);
    font-size: 0.82rem;
    margin: 0;
}}

/* Dark mode toggle button */
.theme-btn {{
    background: rgba(255,255,255,0.15);
    border: 1px solid rgba(255,255,255,0.3);
    border-radius: 20px;
    padding: 0.35rem 0.85rem;
    color: white !important;
    font-size: 0.82rem;
    font-weight: 500;
    cursor: pointer;
    white-space: nowrap;
    transition: background 0.2s;
    text-decoration: none;
    display: inline-block;
}}
.theme-btn:hover {{ background: rgba(255,255,255,0.28); }}

/* Greeting card */
.greeting-card {{
    background: {GREET_BG};
    border: 1px solid {BORDER};
    border-left: 4px solid {GREET_BDR};
    border-radius: 14px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1.4rem;
    box-shadow: 0 2px 12px rgba(124,58,237,0.07);
}}
.greeting-time {{ font-size:1.15rem; font-weight:600; color:{ACCENT2}; margin-bottom:0.25rem; }}
.greeting-help {{ font-size:1.0rem; color:{TEXT_SEC}; margin:0; }}
.greeting-sub  {{ font-size:0.78rem; color:{TEXT_MUT}; margin-top:0.3rem; }}

/* Chat messages */
.stChatMessage {{
    border-radius: 14px !important;
    padding: 0.25rem !important;
    margin-bottom: 0.5rem !important;
}}
[data-testid="stChatMessageContent"] {{
    font-size: 1rem !important;
    line-height: 1.75 !important;
    color: {TEXT_PRI} !important;
}}
[data-testid="stChatMessage"][data-test-attribute="user"] {{
    background: {BG_BUBBLE_U} !important;
}}
[data-testid="stChatMessage"][data-test-attribute="assistant"] {{
    background: {BG_BUBBLE_A} !important;
    border: 1px solid {BORDER} !important;
}}

/* Chat input */
.stChatInputContainer {{
    border-radius: 16px !important;
    border: 2px solid {BORDER} !important;
    box-shadow: 0 2px 16px rgba(79,70,229,0.08) !important;
    background: {BG_INPUT} !important;
    margin-top: 0.5rem;
}}
.stChatInputContainer:focus-within {{
    border-color: {ACCENT} !important;
    box-shadow: 0 2px 20px rgba(124,58,237,0.15) !important;
}}
.stChatInputContainer textarea {{
    font-size: 1rem !important;
    font-family: 'Noto Sans Sinhala', 'Iskoola Pota', sans-serif !important;
    color: {TEXT_PRI} !important;
    background: {BG_INPUT} !important;
    line-height: 1.6 !important;
    padding: 0.75rem 1rem !important;
}}
.stChatInputContainer textarea::placeholder {{ color: #a78bfa !important; font-size:0.92rem !important; }}
.stChatInputContainer button {{
    background: {ACCENT2} !important;
    border-radius: 10px !important;
    color: white !important;
}}
.stChatInputContainer button:hover {{ background: #4338ca !important; }}

/* OLLAMA error banner */
.ollama-error {{
    background: {ERR_BG};
    border: 1px solid {ERR_BDR};
    border-left: 4px solid {ERR_BDR};
    border-radius: 12px;
    padding: 0.9rem 1.2rem;
    margin-bottom: 1rem;
    color: {ERR_TXT};
    font-size: 0.9rem;
}}

/* Badges */
.badge {{
    display: inline-block; padding: 3px 12px;
    border-radius: 20px; font-size: 0.78rem;
    font-weight: 600; line-height: 1.6;
}}
.badge-online  {{ background:#d1fae5; color:#065f46; }}
.badge-offline {{ background:#fee2e2; color:#991b1b; }}
.badge-gemma   {{ background:#ede9fe; color:#4c1d95; }}
.badge-qwen    {{ background:#dbeafe; color:#1e3a8a; }}
.badge-think   {{ background:#fef3c7; color:#92400e; }}

/* Metric */
[data-testid="stMetric"] {{
    background: {METRIC_BG} !important;
    border-radius: 10px;
    padding: 0.5rem 0.75rem !important;
}}
[data-testid="stMetricValue"] {{ color: {ACCENT2} !important; }}

/* History item cards */
.hist-item {{
    background: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 0.55rem 0.85rem;
    margin-bottom: 0.4rem;
    font-size: 0.82rem;
    color: {TEXT_SEC};
    cursor: pointer;
    transition: border-color 0.15s, box-shadow 0.15s;
}}
.hist-item:hover {{
    border-color: {ACCENT};
    box-shadow: 0 2px 8px rgba(124,58,237,0.12);
}}
.hist-title {{ font-weight:600; color:{TEXT_PRI}; font-size:0.85rem; margin-bottom:0.1rem; }}
.hist-date  {{ font-size:0.75rem; color:{TEXT_MUT}; }}

/* Divider */
hr {{ border-color: {BORDER} !important; }}

/* Scrollbar */
::-webkit-scrollbar       {{ width: 5px; }}
::-webkit-scrollbar-track {{ background: {'#1a1a2e' if DARK else '#f1f1f1'}; }}
::-webkit-scrollbar-thumb {{ background: {SCROLL_TH}; border-radius: 10px; }}

/* Selectbox / inputs dark fix */
[data-testid="stSelectbox"] > div > div {{
    background: {BG_CARD} !important;
    color: {TEXT_PRI} !important;
    border-color: {BORDER} !important;
}}
.stSlider [data-baseweb="slider"] {{ background: {BORDER}; }}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown("### ⚙️ සැකසුම්")
    st.caption("Settings")
    st.divider()

    # ── OLLAMA status ──────────────────────────────────────────────────────────
    st.markdown("**🔌 OLLAMA තත්ත්වය**")
    ollama_ok = is_ollama_running()

    if ollama_ok:
        st.markdown('<span class="badge badge-online">✅ සම්බන්ධයි</span>', unsafe_allow_html=True)
        st.write("")
        available_models = get_available_models()

        if available_models:
            model_display    = {m: f"{get_model_label(m)}  ({m})" for m in available_models}
            display_to_model = {v: k for k, v in model_display.items()}
            current_display  = model_display.get(
                st.session_state.selected_model,
                list(model_display.values())[0],
            )
            chosen_display = st.selectbox(
                "🤖 ආකෘතිය තෝරන්න",
                options=list(model_display.values()),
                index=list(model_display.values()).index(current_display),
            )
            chosen_model = display_to_model[chosen_display]

            if chosen_model != st.session_state.last_model:
                save_current_chat(st.session_state.messages)
                st.session_state.messages   = []
                st.session_state.last_model = chosen_model
                st.info("ආකෘතිය වෙනස් විය — කතාබස් ඉවත් විය.")

            st.session_state.selected_model = chosen_model

            st.write("")
            if "qwen" in chosen_model.lower():
                st.markdown(
                    '<span class="badge badge-qwen">Qwen3</span>&nbsp;'
                    '<span class="badge badge-think">⚡ Think OFF</span>',
                    unsafe_allow_html=True,
                )
                st.caption("Qwen3 — විශ්ලේෂණ ප්‍රශ්නවලට සුදුසුයි. ප්‍රතිචාරය ටිකක් ප්‍රමාද වේ.")
            else:
                st.markdown(
                    '<span class="badge badge-gemma">Gemma 3</span>&nbsp;'
                    '<span class="badge badge-online">සාමාන්‍ය</span>',
                    unsafe_allow_html=True,
                )
                st.caption("Gemma 3 — වේගවත්, විශ්වාසදායක. නිර්දේශිත ආකෘතිය.")
        else:
            st.warning("ආකෘතියක් නොමැත.\n```\nollama pull gemma3:4b\n```")
    else:
        st.markdown('<span class="badge badge-offline">❌ සම්බන්ධ නැත</span>', unsafe_allow_html=True)
        st.error("OLLAMA ධාවනය නොවේ!\n```\nollama serve\n```")

    st.divider()

    # ── Stats ──────────────────────────────────────────────────────────────────
    user_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
    st.metric("💬 ප්‍රශ්න ගණන", user_count)
    st.caption(f"ආකෘතිය: `{st.session_state.selected_model}`")
    st.write("")

    # ── New Chat button ────────────────────────────────────────────────────────
    if st.button("✏️ නව සංවාදය", use_container_width=True, type="primary"):
        save_current_chat(st.session_state.messages)   # save before clearing
        st.session_state.messages = []
        st.rerun()

    # ── Clear current chat ─────────────────────────────────────────────────────
    if st.button("🗑️ කතාබස් ඉවත් කරන්න", use_container_width=True, type="secondary"):
        st.session_state.messages = []
        st.rerun()

    # ── Download current chat ──────────────────────────────────────────────────
    if st.session_state.messages:
        chat_text = "\n\n".join(
            f"{'ඔබ' if m['role'] == 'user' else 'AI'}: {m['content']}"
            for m in st.session_state.messages
        )
        st.download_button(
            label="📥 සංවාදය සුරකින්න",
            data=chat_text.encode("utf-8"),
            file_name="vimasu_chat.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.divider()

    # ── Last 5 Chats ───────────────────────────────────────────────────────────
    with st.expander("🕐 පෙර සංවාද (Last Chats)", expanded=False):
        saved_files = _chat_files()[:MAX_SAVED_CHATS]
        if not saved_files:
            st.caption("සුරකින ලද සංවාද නොමැත.")
        else:
            for i, fpath in enumerate(saved_files):
                label = chat_file_label(fpath)
                # Split into date and title parts
                parts = label.split("  —  ", 1)
                date_part  = parts[0] if len(parts) > 0 else ""
                title_part = parts[1] if len(parts) > 1 else label

                st.markdown(
                    f'<div class="hist-item">'
                    f'<div class="hist-title">💬 {title_part}</div>'
                    f'<div class="hist-date">🕐 {date_part}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                if st.button(
                    f"ලෝඩ් කරන්න",
                    key=f"load_chat_{i}",
                    use_container_width=True,
                ):
                    save_current_chat(st.session_state.messages)
                    st.session_state.messages = load_chat(fpath)
                    st.rerun()

    st.divider()

    # ── Settings expander (functional) ────────────────────────────────────────
    with st.expander("⚙️ උසස් සැකසුම් (Advanced Settings)", expanded=False):
        st.caption("Response Settings")

        new_temp = st.slider(
            "🌡️ Temperature",
            min_value=0.1,
            max_value=1.0,
            value=st.session_state.temperature,
            step=0.05,
            help="Higher = more creative, Lower = more focused",
        )
        st.session_state.temperature = new_temp

        new_tokens = st.slider(
            "📝 Max Tokens",
            min_value=128,
            max_value=1024,
            value=st.session_state.max_tokens,
            step=64,
            help="Maximum length of each response",
        )
        st.session_state.max_tokens = new_tokens

        st.caption("භාෂා සැකසුම (Language)")
        st.info("සිංහල පමණක් ප්‍රතිචාර — සක්‍රිය\nPure Sinhala responses — Active ✅")

    st.divider()
    st.caption("🔒 සම්පූර්ණ Offline")


# ══════════════════════════════════════════════════════════════════════════════
# DARK MODE TOGGLE  — rendered as a form above the header card so it sits
# in the top-right of the main content area
# ══════════════════════════════════════════════════════════════════════════════
theme_icon  = "☀️ Light Mode" if DARK else "🌙 Dark Mode"
toggle_cols = st.columns([6, 1])
with toggle_cols[1]:
    if st.button(theme_icon, key="theme_toggle"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# MAIN AREA
# ══════════════════════════════════════════════════════════════════════════════

# Title header card
st.markdown("""
<div class="vimasu-header">
    <div>
        <h1>විමසුම AI</h1>
        <p class="subtitle">Sinhala Offline Chatbot &nbsp;·&nbsp; Powered by OLLAMA</p>
    </div>
</div>
""", unsafe_allow_html=True)

# OLLAMA error banner
if not ollama_ok:
    st.markdown(
        f'<div class="ollama-error">'
        f'⚠️ <strong>OLLAMA ධාවනය නොවේ!</strong>&nbsp;'
        f'Terminal: <code>ollama serve</code>'
        f'</div>',
        unsafe_allow_html=True,
    )

# Greeting card (only when no messages)
if not st.session_state.messages:
    greeting_text, greeting_icon = get_greeting()
    st.markdown(f"""
    <div class="greeting-card">
        <div class="greeting-time">{greeting_icon} &nbsp;{greeting_text}</div>
        <div class="greeting-help">අද ඔබට කෙසේ සහාය විය හැකිද?</div>
        <div class="greeting-sub">How can I help you today?</div>
    </div>
    """, unsafe_allow_html=True)

# Chat history render
for message in st.session_state.messages:
    avatar = "🧑" if message["role"] == "user" else "✨"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# Chat input
user_input = st.chat_input(
    placeholder="ඔබේ ප්‍රශ්නය ඉදිරිපත් කරන්න...",
    disabled=not ollama_ok,
)

if user_input and user_input.strip():
    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_input)

    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("assistant", avatar="✨"):
        response_placeholder = st.empty()
        full_response        = ""
        model_name           = st.session_state.selected_model

        spinner_label = "Qwen3 සිතමින්..." if "qwen" in model_name.lower() else "විමසුම සිතමින්..."
        with st.spinner(spinner_label):
            for token in chat(
                user_message=user_input,
                chat_history=st.session_state.messages[:-1],
                model=model_name,
                stream=True,
                temperature=st.session_state.temperature,
                max_tokens=st.session_state.max_tokens,
            ):
                full_response += token
                response_placeholder.markdown(full_response + "▌")

        response_placeholder.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})
