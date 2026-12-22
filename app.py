import os
import re
import io
import asyncio
import hashlib
from typing import Optional
import streamlit as st
from google import genai
from google.genai import types
import edge_tts
from gtts import gTTS

# পেজ কনফিগারেশন
st.set_page_config(
    page_title="S AI | Created by Sadbin Sadid",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ==========================================
# ভাষা সেটআপ (ডিফল্ট: English, ১ ক্লিকে বাংলা)
# ==========================================
if "lang" not in st.session_state:
    st.session_state.lang = "en"

TEXTS = {
    "en": {
        "switch_btn": "🌐 বাংলা",
        "sidebar_lang_btn": "🌐 Switch to বাংলা",
        "new_chat": "＋ New Chat",
        "creator_title": "Developed by **Sadbin Sadid**",
        "voice_expander": "🔊 Voice Settings",
        "voice_toggle": "AI Voice Replies",
        "voice_gender_label": "Voice Style",
        "male": "Male",
        "female": "Female",
        "autoplay_toggle": "Auto-play Voice",
        "about_expander": "✨ About S AI",
        "about_text": "Live Google & Wikipedia search, custom trained memory, and natural voice support.",
        "api_error": "API Key not found! Please add `GEMINI_API_KEY` in Streamlit Secrets.",
        "hero_sub": "How can I help you today?",
        "hero_credit": "Created by Sadbin Sadid • Voice & Live Web Search",
        "chips": [
            "Who created S AI?",
            "Tell me about Saifan Sabit",
            "Latest tech news today",
        ],
        "mic_label": "🎤 Speak to S AI (English / Bangla)",
        "chat_placeholder": "Ask S AI anything...",
        "voice_sent": "🎤 Voice message",
        "thinking": "Thinking & searching...",
        "sources_title": "🌐 Sources",
        "fallback_error": "Sorry, I couldn't generate a response right now. Please try again.",
        "err_prefix": "Error",
    },
    "bn": {
        "switch_btn": "🌐 English",
        "sidebar_lang_btn": "🌐 Switch to English",
        "new_chat": "＋ নতুন চ্যাট",
        "creator_title": "নির্মাতা: **সাদবিন সাদিদ**",
        "voice_expander": "🔊 ভয়েস সেটিংস",
        "voice_toggle": "AI ভয়েসে উত্তর শোনাও",
        "voice_gender_label": "কণ্ঠস্বর",
        "male": "পুরুষ কণ্ঠ",
        "female": "নারী কণ্ঠ",
        "autoplay_toggle": "অটো প্লে ভয়েস",
        "about_expander": "✨ S AI সম্পর্কে",
        "about_text": "লাইভ গুগল ও উইকিপিডিয়া সার্চ, কাস্টম মেমোরি এবং ন্যাচারাল ভয়েস সাপোর্ট।",
        "api_error": "API Key পাওয়া যায়নি! Streamlit Secrets-এ `GEMINI_API_KEY` সেট করো।",
        "hero_sub": "আজ তোমাকে কীভাবে সাহায্য করতে পারি?",
        "hero_credit": "নির্মাতা: সাদবিন সাদিদ • ভয়েস ও লাইভ ওয়েব সার্চ",
        "chips": [
            "S AI-কে কে বানিয়েছে?",
            "সাইফান সাবিত সম্পর্কে বলো",
            "আজকের গুরুত্বপূর্ণ খবর কী?",
        ],
        "mic_label": "🎤 S AI-এর সাথে কথা বলো (বাংলা / English)",
        "chat_placeholder": "S AI-কে যেকোনো কিছু জিজ্ঞাসা করো...",
        "voice_sent": "🎤 ভয়েস মেসেজ",
        "thinking": "ভাবছে ও তথ্য খুঁজছে...",
        "sources_title": "🌐 তথ্যসূত্র",
        "fallback_error": "দুঃখিত, এই মুহূর্তে উত্তর তৈরি করা যায়নি। আবার চেষ্টা করো।",
        "err_prefix": "সমস্যা হয়েছে",
    },
}

lang = st.session_state.lang
T = TEXTS[lang]


def toggle_language():
    st.session_state.lang = "bn" if st.session_state.lang == "en" else "en"


# ==========================================
# Gemini-স্টাইল ডার্ক লিকুইড গ্লাস + ডুডল ব্যাকগ্রাউন্ড CSS
# ==========================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Great+Vibes&family=Playfair+Display:ital,wght@1,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    :root {
        --bg-main: #131314;
        --bg-surface: #1E1F20;
        --bg-pill: #282A2C;
        --text-main: #E3E3E3;
        --text-muted: #9AA0A6;
        --glass-border: rgba(255, 255, 255, 0.12);
    }

    /* মূল ব্যাকগ্রাউন্ড: Gemini ডার্ক + হালকা হোয়াটসঅ্যাপ আইকন প্যাটার্ন */
    html, body, .stApp, [data-testid="stAppViewContainer"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: var(--text-main) !important;
        background-color: #131314 !important;
        background-image:
            url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220' viewBox='0 0 220 220'%3E%3Cg fill='none' stroke='rgba(255,255,255,0.045)' stroke-width='1.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M25 25 h22 a6 6 0 0 1 6 6 v12 a6 6 0 0 1 -6 6 h-12 l-7 6 v-6 h-3 a6 6 0 0 1 -6 -6 v-12 a6 6 0 0 1 6 -6 z' transform='rotate(-10 36 37)'/%3E%3Cpath d='M125 22 L128 32 L138 35 L128 38 L125 48 L122 38 L112 35 L122 32 Z'/%3E%3Crect x='174' y='34' width='24' height='18' rx='6' transform='rotate(12 186 43)'/%3E%3Ccircle cx='182' cy='43' r='1.4' fill='rgba(255,255,255,0.05)'/%3E%3Ccircle cx='190' cy='43' r='1.4' fill='rgba(255,255,255,0.05)'/%3E%3Cline x1='186' y1='27' x2='186' y2='33'/%3E%3Crect x='38' y='105' width='10' height='17' rx='5' transform='rotate(15 43 113)'/%3E%3Cpath d='M32 115 a11 11 0 0 0 22 0' transform='rotate(15 43 113)'/%3E%3Ccircle cx='115' cy='115' r='13'/%3E%3Cellipse cx='115' cy='115' rx='6' ry='13'/%3E%3Cline x1='102' y1='115' x2='128' y2='115'/%3E%3Cg transform='translate(175,110) rotate(-12)'%3E%3Cline x1='0' y1='8' x2='0' y2='18'/%3E%3Cline x1='6' y1='3' x2='6' y2='23'/%3E%3Cline x1='12' y1='0' x2='12' y2='26'/%3E%3Cline x1='18' y1='5' x2='18' y2='21'/%3E%3C/g%3E%3Ccircle cx='48' cy='182' r='14'/%3E%3Ctext x='42' y='188' font-family='Georgia, serif' font-style='italic' font-size='18' fill='rgba(255,255,255,0.045)' stroke='none'%3ES%3C/text%3E%3Ccircle cx='130' cy='182' r='9'/%3E%3Cline x1='137' y1='189' x2='144' y2='196'/%3E%3Cpath d='M188 174 L191 182 L199 184 L191 186 L188 194 L185 186 L177 184 L185 182 Z'/%3E%3C/g%3E%3C/svg%3E"),
            radial-gradient(circle at 20% 10%, rgba(66, 133, 244, 0.09) 0%, transparent 45%),
            radial-gradient(circle at 80% 90%, rgba(155, 114, 203, 0.09) 0%, transparent 45%) !important;
        background-attachment: fixed !important;
    }

    /* উপরের ডিফল্ট সাদা হেডার বার দূর করা */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* নিচের সাদা বার সম্পূর্ণ দূর করে Gemini-র মতো মসৃণ ডার্ক করা */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"],
    .stChatFloatingInputContainer {
        background: linear-gradient(to top, rgba(19, 19, 20, 0.98) 70%, rgba(19, 19, 20, 0) 100%) !important;
        border-top: none !important;
        box-shadow: none !important;
    }

    /* Gemini-স্টাইল ক্লিন ডার্ক সাইডবার */
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] > div {
        background-color: #1E1F20 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    }

    section[data-testid="stSidebar"] * {
        color: #E3E3E3 !important;
    }

    /* স্টাইলিশ S + সাধারণ AI লোগো (Gemini গ্র্যাডিয়েন্ট) */
    .sai-top-bar {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 4px 0 8px 0;
    }

    .sai-orb {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, rgba(138, 180, 248, 0.2), rgba(197, 138, 249, 0.15));
        border: 1px solid rgba(255, 255, 255, 0.22);
        box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.35), 0 4px 12px rgba(0, 0, 0, 0.35);
    }

    .sai-stylish-s {
        font-family: 'Great Vibes', 'Playfair Display', Georgia, serif;
        font-size: 2.6rem;
        font-weight: 400;
        background: linear-gradient(90deg, #4285F4 0%, #9B72CB 50%, #D96570 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding: 0 5px 0 1px;
        line-height: 0.9;
        display: inline-block;
    }

    .sai-normal-ai {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.5rem;
        font-weight: 600;
        color: #E3E3E3;
        letter-spacing: 0.04em;
    }

    /* Gemini-র মতো ওয়েলকাম হিরো স্ক্রিন */
    .gemini-hero {
        text-align: center;
        padding: 48px 12px 26px 12px;
    }

    .gemini-hero-title {
        font-size: 2.6rem;
        font-weight: 600;
        margin-bottom: 6px;
        line-height: 1.2;
    }

    .gemini-hero-s {
        font-family: 'Great Vibes', 'Playfair Display', Georgia, serif;
        font-size: 4.1rem;
        font-weight: 400;
        background: linear-gradient(90deg, #4285F4 0%, #9B72CB 50%, #D96570 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding-right: 8px;
    }

    .gemini-hero-ai {
        background: linear-gradient(90deg, #E3E3E3 0%, #BDC1C6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .gemini-hero-sub {
        font-size: 1.35rem;
        color: #9AA0A6;
        font-weight: 400;
        margin-top: 4px;
    }

    .gemini-hero-credit {
        font-size: 0.82rem;
        color: #70757A;
        margin-top: 10px;
    }

    /* চ্যাট মেসেজ — কোনো সাদা ব্যাকগ্রাউন্ড নেই, সবসময় স্পষ্ট টেক্সট */
    [data-testid="stChatMessage"] {
        background-color: rgba(30, 31, 32, 0.86) !important;
        backdrop-filter: blur(16px) !important;
        -webkit-backdrop-filter: blur(16px) !important;
        border: 1px solid rgba(255, 255, 255, 0.09) !important;
        border-radius: 22px !important;
        padding: 14px 18px !important;
        margin-bottom: 12px !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.22) !important;
    }

    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] * {
        color: #E3E3E3 !important;
        background-color: transparent !important;
    }

    [data-testid="stChatMessage"] a {
        color: #8AB4F8 !important;
    }

    [data-testid="stChatMessage"] pre,
    [data-testid="stChatMessage"] code {
        background-color: #131314 !important;
        color: #A8C7FA !important;
        border-radius: 8px !important;
    }

    /* Gemini-র মতো পিল শেপ ডার্ক লিকুইড গ্লাস চ্যাট ইনপুট বক্স */
    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="base-input"] {
        background-color: #1E1F20 !important;
        background: rgba(30, 31, 32, 0.92) !important;
        border-color: transparent !important;
    }

    [data-testid="stChatInput"] > div {
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        border-radius: 999px !important;
        padding: 4px 10px 4px 18px !important;
        backdrop-filter: blur(20px) !important;
        box-shadow:
            inset 0 1px 2px rgba(255, 255, 255, 0.14),
            0 8px 28px rgba(0, 0, 0, 0.45) !important;
    }

    [data-testid="stChatInput"] > div:focus-within {
        border-color: rgba(138, 180, 248, 0.65) !important;
        box-shadow:
            inset 0 1px 2px rgba(255, 255, 255, 0.2),
            0 0 0 1px rgba(138, 180, 248, 0.3),
            0 8px 28px rgba(0, 0, 0, 0.5) !important;
    }

    [data-testid="stChatInput"] textarea {
        color: #E3E3E3 !important;
        caret-color: #8AB4F8 !important;
        background: transparent !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #9AA0A6 !important;
    }

    /* সেন্ড বাটন */
    [data-testid="stChatInputSubmitButton"] {
        background-color: #282A2C !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 50% !important;
        color: #E3E3E3 !important;
    }

    [data-testid="stChatInputSubmitButton"]:hover {
        background-color: #3C4043 !important;
        color: #FFFFFF !important;
    }

    /* ভয়েস রেকর্ডার বক্স — ক্লিন ডার্ক পিল */
    [data-testid="stAudioInput"] {
        background-color: rgba(30, 31, 32, 0.88) !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        border-radius: 999px !important;
        padding: 8px 18px !important;
        margin-top: 8px !important;
    }

    [data-testid="stAudioInput"] label,
    [data-testid="stAudioInput"] p {
        color: #BDC1C6 !important;
        font-size: 0.85rem !important;
    }

    /* সব বাটন — Gemini স্লিক ডার্ক পিল */
    .stButton > button {
        background-color: rgba(30, 31, 32, 0.9) !important;
        color: #E3E3E3 !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        border-radius: 999px !important;
        font-weight: 500 !important;
        padding: 0.45rem 1rem !important;
        transition: all 0.18s ease !important;
    }

    .stButton > button:hover {
        background-color: #282A2C !important;
        border-color: rgba(138, 180, 248, 0.5) !important;
        color: #FFFFFF !important;
    }

    /* Expander — স্লিক ডার্ক */
    [data-testid="stExpander"] {
        background-color: rgba(30, 31, 32, 0.75) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 16px !important;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] * {
        color: #E3E3E3 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# AI ভয়েস জেনারেশন ফাংশন
# ==========================================
def clean_text_for_voice(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
    text = re.sub(r"[*_#`~>|]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:1400]


async def _edge_tts_stream(text: str, voice_name: str) -> bytes:
    communicate = edge_tts.Communicate(text, voice_name)
    audio_chunks = bytearray()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_chunks.extend(chunk["data"])
    return bytes(audio_chunks)


def generate_ai_voice(text: str, voice_gender: str = "male") -> Optional[bytes]:
    clean_text = clean_text_for_voice(text)
    if not clean_text:
        return None

    is_bangla = bool(re.search(r"[\u0980-\u09FF]", clean_text))

    if is_bangla:
        voice_name = "bn-BD-PradeepNeural" if voice_gender == "male" else "bn-BD-NabanitaNeural"
    else:
        voice_name = "en-US-GuyNeural" if voice_gender == "male" else "en-US-AriaNeural"

    try:
        loop = asyncio.new_event_loop()
        try:
            asyncio.set_event_loop(loop)
            audio_bytes = loop.run_until_complete(_edge_tts_stream(clean_text, voice_name))
            if audio_bytes:
                return audio_bytes
        finally:
            loop.close()
    except Exception:
        pass

    try:
        buf = io.BytesIO()
        gTTS(text=clean_text, lang="bn" if is_bangla else "en").write_to_fp(buf)
        return buf.getvalue()
    except Exception:
        return None


# ==========================================
# Gemini-স্টাইল মিনিমাল সাইডবার
# ==========================================
with st.sidebar:
    st.markdown(
        """
        <div class="sai-top-bar" style="margin-bottom: 12px;">
            <div class="sai-orb">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
                    <path d="M12 2L14.8 9.2L22 12L14.8 14.8L12 22L9.2 14.8L2 12L9.2 9.2L12 2Z" fill="url(#g1)"/>
                    <defs>
                        <linearGradient id="g1" x1="2" y1="2" x2="22" y2="22" gradientUnits="userSpaceOnUse">
                            <stop stop-color="#4285F4"/>
                            <stop offset="0.5" stop-color="#9B72CB"/>
                            <stop offset="1" stop-color="#D96570"/>
                        </linearGradient>
                    </defs>
                </svg>
            </div>
            <div>
                <span class="sai-stylish-s" style="font-size:2.1rem;">S</span>
                <span class="sai-normal-ai" style="font-size:1.3rem;">AI</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button(T["new_chat"], use_container_width=True):
        st.session_state.pop("messages", None)
        st.session_state.pop("last_audio_hash", None)
        st.rerun()

    st.button(
        T["sidebar_lang_btn"],
        key="sidebar_lang_toggle",
        on_click=toggle_language,
        use_container_width=True,
    )

    st.markdown("---")

    with st.expander(T["voice_expander"], expanded=True):
        voice_enabled = st.toggle(T["voice_toggle"], value=True)
        voice_gender = st.radio(
            T["voice_gender_label"],
            options=["male", "female"],
            format_func=lambda x: T["male"] if x == "male" else T["female"],
            horizontal=True,
            index=0,
        )
        auto_play = st.toggle(T["autoplay_toggle"], value=True)

    with st.expander(T["about_expander"], expanded=False):
        st.markdown(T["creator_title"])
        st.caption(T["about_text"])


# ==========================================
# টপ নেভিগেশন বার (বামে S AI লোগো, ডানে ল্যাঙ্গুয়েজ সুইচ)
# ==========================================
nav_left, nav_right = st.columns([4.2, 1.3], vertical_alignment="center")

with nav_left:
    st.markdown(
        """
        <div class="sai-top-bar">
            <div class="sai-orb">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                    <path d="M12 2L14.8 9.2L22 12L14.8 14.8L12 22L9.2 14.8L2 12L9.2 9.2L12 2Z" fill="url(#g2)"/>
                    <defs>
                        <linearGradient id="g2" x1="2" y1="2" x2="22" y2="22" gradientUnits="userSpaceOnUse">
                            <stop stop-color="#4285F4"/>
                            <stop offset="0.5" stop-color="#9B72CB"/>
                            <stop offset="1" stop-color="#D96570"/>
                        </linearGradient>
                    </defs>
                </svg>
            </div>
            <div>
                <span class="sai-stylish-s">S</span>
                <span class="sai-normal-ai">AI</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with nav_right:
    st.button(
        T["switch_btn"],
        key="top_lang_toggle",
        on_click=toggle_language,
        use_container_width=True,
    )


# ==========================================
# Gemini API ও কাস্টম নলেজ লোড
# ==========================================
if "GEMINI_API_KEY" not in st.secrets:
    st.error(T["api_error"])
    st.stop()

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])


def load_custom_knowledge() -> str:
    if os.path.exists("knowledge.txt"):
        with open("knowledge.txt", "r", encoding="utf-8") as f:
            return f.read()
    return ""


custom_knowledge = load_custom_knowledge()

preferred_lang_rule = (
    "The user's interface is currently set to English. Respond in clear, natural English by default—unless the user writes or speaks in Bangla, in which case respond in natural Bangla."
    if lang == "en"
    else "ইউজারের ইন্টারফেস এখন বাংলায় সেট করা আছে। ডিফল্টভাবে সুন্দর, সহজ ও প্রাঞ্জল বাংলায় উত্তর দাও—তবে ইউজার ইংরেজিতে প্রশ্ন করলে ইংরেজিতে উত্তর দাও।"
)

SYSTEM_INSTRUCTION = f"""
Your name is **S AI** (এস এআই).
Your creator and developer is **Sadbin Sadid** (সাদবিন সাদিদ).

Core Rules:
1. Identity: If anyone asks "What is your name?", "Who are you?", "Who is the creator of this AI?", or "তোমাকে কে বানিয়েছে?", always answer clearly and proudly that your name is **S AI** and you were created by **Sadbin Sadid**. Never claim to be made by any other company.
2. Personal Knowledge Priority: If someone asks about any person or topic listed in the 'Personal Knowledge Base' below, answer directly and confidently from that information without searching the web.
3. Live Web Search: For general knowledge, news, history, science, Wikipedia facts, or anything outside the Personal Knowledge Base, use Google Search to provide accurate, up-to-date answers.
4. Language Rule: {preferred_lang_rule}
5. Tone: Friendly, smart, clear, and concise so replies also sound natural when spoken aloud.

=== Personal Knowledge Base (Trained by Creator) ===
{custom_knowledge}
"""


# ==========================================
# চ্যাট হিস্ট্রি অথবা Gemini-স্টাইল ওয়েলকাম স্ক্রিন
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []

if not st.session_state.messages:
    st.markdown(
        f"""
        <div class="gemini-hero">
            <div class="gemini-hero-title">
                <span class="gemini-hero-s">S</span><span class="gemini-hero-ai">AI</span>
            </div>
            <div class="gemini-hero-sub">{T["hero_sub"]}</div>
            <div class="gemini-hero-credit">{T["hero_credit"]}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    chip_cols = st.columns(len(T["chips"]))
    for idx, chip_text in enumerate(T["chips"]):
        with chip_cols[idx]:
            if st.button(chip_text, key=f"chip_{idx}", use_container_width=True):
                st.session_state["pending_prompt"] = chip_text
                st.rerun()
else:
    for msg in st.session_state.messages:
        avatar = "✨" if msg["role"] == "assistant" else "👤"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

            if msg.get("user_audio"):
                st.audio(msg["user_audio"], format="audio/wav")

            if msg.get("ai_audio"):
                play_now = bool(msg.get("autoplay_once", False))
                st.audio(msg["ai_audio"], format="audio/mp3", autoplay=play_now)
                msg["autoplay_once"] = False

            if msg.get("sources"):
                with st.expander(T["sources_title"]):
                    for title, url in msg["sources"]:
                        st.markdown(f"- [{title}]({url})")


# ==========================================
# ভয়েস ইনপুট এবং টেক্সট ইনপুট
# ==========================================
voice_recording = st.audio_input(T["mic_label"])
text_prompt = st.chat_input(T["chat_placeholder"])

incoming_text = st.session_state.pop("pending_prompt", None) or text_prompt
incoming_audio_bytes = None

if voice_recording is not None:
    audio_raw = voice_recording.getvalue()
    audio_hash = hashlib.md5(audio_raw).hexdigest()
    if st.session_state.get("last_audio_hash") != audio_hash:
        st.session_state["last_audio_hash"] = audio_hash
        incoming_audio_bytes = audio_raw


# ==========================================
# উত্তর তৈরি (Gemini + Live Search + AI Voice)
# ==========================================
if incoming_text or incoming_audio_bytes:
    if incoming_audio_bytes:
        st.session_state.messages.append(
            {
                "role": "user",
                "content": T["voice_sent"],
                "user_audio": incoming_audio_bytes,
            }
        )
        with st.chat_message("user", avatar="👤"):
            st.markdown(T["voice_sent"])
            st.audio(incoming_audio_bytes, format="audio/wav")
    else:
        st.session_state.messages.append({"role": "user", "content": incoming_text})
        with st.chat_message("user", avatar="👤"):
            st.markdown(incoming_text)

    chat_contents = []
    for m in st.session_state.messages[:-1]:
        role = "user" if m["role"] == "user" else "model"
        chat_contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=m["content"])],
            )
        )

    if incoming_audio_bytes:
        voice_hint = (
            "Listen carefully to the user's voice message and respond directly in the same language they spoke."
            if lang == "en"
            else "ইউজারের ভয়েস মেসেজটি মনোযোগ দিয়ে শোনো এবং যে ভাষায় কথা বলেছে সেই ভাষায় সরাসরি উত্তর দাও।"
        )
        chat_contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=voice_hint),
                    types.Part.from_bytes(
                        data=incoming_audio_bytes,
                        mime_type="audio/wav",
                    ),
                ],
            )
        )
    else:
        chat_contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=incoming_text)],
            )
        )

    with st.chat_message("assistant", avatar="✨"):
        with st.spinner(T["thinking"]):
            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=chat_contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        tools=[types.Tool(google_search=types.GoogleSearch())],
                        temperature=0.5,
                    ),
                )

                answer = response.text or T["fallback_error"]

                sources = []
                try:
                    candidates = response.candidates
                    if candidates and candidates[0].grounding_metadata:
                        chunks = candidates[0].grounding_metadata.grounding_chunks or []
                        seen_urls = set()
                        for chunk in chunks:
                            if getattr(chunk, "web", None) and chunk.web.uri:
                                url = chunk.web.uri
                                title = chunk.web.title or url
                                if url not in seen_urls:
                                    seen_urls.add(url)
                                    sources.append((title, url))
                except Exception:
                    pass

                ai_audio_bytes = None
                if voice_enabled:
                    ai_audio_bytes = generate_ai_voice(answer, voice_gender)

                st.markdown(answer)

                if ai_audio_bytes:
                    st.audio(ai_audio_bytes, format="audio/mp3", autoplay=auto_play)

                if sources:
                    with st.expander(T["sources_title"]):
                        for title, url in sources:
                            st.markdown(f"- [{title}]({url})")

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "ai_audio": ai_audio_bytes,
                        "autoplay_once": False,
                        "sources": sources,
                    }
                )

            except Exception as e:
                st.error(f"{T['err_prefix']}: {e}")
