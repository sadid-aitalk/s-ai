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
        "hero_greeting": "Hi, what’s the move?",
        "hero_credit": "Created by Sadbin Sadid • Voice & Live Web Search",
        "chips": [
            ("✨", "Who created S AI?"),
            ("👤", "Tell me about Saifan Sabit"),
            ("🌐", "Latest tech news today"),
        ],
        "mic_label": "🎤 Tap to speak (English / Bangla)",
        "chat_placeholder": "Ask S AI...",
        "voice_sent": "🎤 Voice message",
        "thinking": "S AI is thinking...",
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
        "hero_greeting": "আজ কীভাবে সাহায্য করতে পারি?",
        "hero_credit": "নির্মাতা: সাদবিন সাদিদ • ভয়েস ও লাইভ ওয়েব সার্চ",
        "chips": [
            ("✨", "S AI-কে কে বানিয়েছে?"),
            ("👤", "সাইফান সাবিত সম্পর্কে বলো"),
            ("🌐", "আজকের গুরুত্বপূর্ণ খবর কী?"),
        ],
        "mic_label": "🎤 কথা বলে প্রশ্ন করো (বাংলা / English)",
        "chat_placeholder": "S AI-কে জিজ্ঞাসা করো...",
        "voice_sent": "🎤 ভয়েস মেসেজ",
        "thinking": "S AI ভাবছে...",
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
# Gemini-স্টাইল লিকুইড গ্লাস UI + ডাবল-বক্স ফিক্স + ব্যাজ হাইড CSS
# ==========================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Great+Vibes&family=Playfair+Display:ital,wght@1,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    /* Streamlit-এর উপরের Fork, GitHub, 3-dot ও ফুটার লোগো লুকানো (বাম পাশের সাইডবার বাটন চালু রেখে) */
    #MainMenu,
    footer,
    [data-testid="stToolbarActions"],
    [data-testid="stMainMenu"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    [data-testid="stAppDeployButton"],
    .stAppDeployButton,
    [data-testid="manage-app-button"],
    [class*="viewerBadge"],
    [class*="CreatorBadge"],
    [class*="StatusWidget"] {
        display: none !important;
        visibility: hidden !important;
    }

    /* মূল ব্যাকগ্রাউন্ড: Gemini-র মতো ডিপ ডার্ক + নিচে হালকা ব্লু গ্লো + সূক্ষ্ম হোয়াটসঅ্যাপ ডুডল */
    html, body, .stApp, [data-testid="stAppViewContainer"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: #F1F5F9 !important;
        background-color: #05070D !important;
        background-image:
            url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220' viewBox='0 0 220 220'%3E%3Cg fill='none' stroke='rgba(255,255,255,0.032)' stroke-width='1.3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M25 25 h22 a6 6 0 0 1 6 6 v12 a6 6 0 0 1 -6 6 h-12 l-7 6 v-6 h-3 a6 6 0 0 1 -6 -6 v-12 a6 6 0 0 1 6 -6 z' transform='rotate(-10 36 37)'/%3E%3Cpath d='M125 22 L128 32 L138 35 L128 38 L125 48 L122 38 L112 35 L122 32 Z'/%3E%3Crect x='174' y='34' width='24' height='18' rx='6' transform='rotate(12 186 43)'/%3E%3Ccircle cx='182' cy='43' r='1.3' fill='rgba(255,255,255,0.04)'/%3E%3Ccircle cx='190' cy='43' r='1.3' fill='rgba(255,255,255,0.04)'/%3E%3Crect x='38' y='105' width='10' height='17' rx='5' transform='rotate(15 43 113)'/%3E%3Cpath d='M32 115 a11 11 0 0 0 22 0' transform='rotate(15 43 113)'/%3E%3Ccircle cx='115' cy='115' r='13'/%3E%3Cellipse cx='115' cy='115' rx='6' ry='13'/%3E%3Cline x1='102' y1='115' x2='128' y2='115'/%3E%3Ccircle cx='48' cy='182' r='14'/%3E%3Ctext x='42' y='188' font-family='Georgia, serif' font-style='italic' font-size='18' fill='rgba(255,255,255,0.035)' stroke='none'%3ES%3C/text%3E%3Cpath d='M188 174 L191 182 L199 184 L191 186 L188 194 L185 186 L177 184 L185 182 Z'/%3E%3C/g%3E%3C/svg%3E"),
            radial-gradient(ellipse 90% 45% at 50% 100%, rgba(37, 99, 235, 0.26) 0%, rgba(15, 23, 42, 0.08) 55%, transparent 100%),
            radial-gradient(circle at 20% 15%, rgba(99, 102, 241, 0.08) 0%, transparent 45%) !important;
        background-attachment: fixed !important;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* কন্টেন্ট স্পেসিং যাতে মোবাইলেও পারফেক্ট দেখায় */
    .block-container {
        padding-top: 2.8rem !important;
        padding-bottom: 1.5rem !important;
        max-width: 760px !important;
    }

    /* নিচের ফ্লোটিং এরিয়া সম্পূর্ণ স্বচ্ছ — কোনো বক্স থাকবে না */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"],
    .stChatFloatingInputContainer {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }

    /* সাইডবার — লিকুইড গ্লাস ডার্ক */
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] > div {
        background: rgba(12, 16, 28, 0.88) !important;
        backdrop-filter: blur(24px) !important;
        -webkit-backdrop-filter: blur(24px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.1) !important;
    }

    section[data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }

    /* স্টাইলিশ S + সাধারণ AI */
    .sai-nav-brand {
        display: flex;
        align-items: baseline;
        gap: 4px;
    }

    .sai-stylish-s {
        font-family: 'Great Vibes', 'Playfair Display', Georgia, serif;
        font-size: 2.6rem;
        font-weight: 400;
        background: linear-gradient(90deg, #60A5FA 0%, #A78BFA 50%, #F472B6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding: 0 5px 0 1px;
        line-height: 0.9;
        display: inline-block;
    }

    .sai-normal-ai {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.4rem;
        font-weight: 600;
        color: #F8FAFC;
        letter-spacing: 0.05em;
    }

    /* Gemini-র মতো সেন্টার্ড হিরো স্ক্রিন */
    .gemini-hero {
        text-align: center;
        padding: 46px 12px 28px 12px;
    }

    .gemini-star-wrap {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 18px;
        filter: drop-shadow(0 0 18px rgba(96, 165, 250, 0.45));
    }

    .gemini-hero-brand {
        margin-bottom: 6px;
        line-height: 1.1;
    }

    .gemini-hero-s {
        font-family: 'Great Vibes', 'Playfair Display', Georgia, serif;
        font-size: 4rem;
        font-weight: 400;
        background: linear-gradient(90deg, #60A5FA 0%, #A78BFA 50%, #F472B6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding-right: 7px;
    }

    .gemini-hero-ai {
        font-size: 2.2rem;
        font-weight: 600;
        color: #F8FAFC;
    }

    .gemini-hero-sub {
        font-size: 1.55rem;
        font-weight: 500;
        color: #E2E8F0;
        margin-top: 4px;
    }

    .gemini-hero-credit {
        font-size: 0.8rem;
        color: #94A3B8;
        margin-top: 10px;
    }

    /* চ্যাট বাবল — সিঙ্গেল লিকুইড গ্লাস, কোনো ডাবল বক্স নেই */
    [data-testid="stChatMessage"] {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.09), rgba(255, 255, 255, 0.03)) !important;
        backdrop-filter: blur(20px) saturate(160%) !important;
        -webkit-backdrop-filter: blur(20px) saturate(160%) !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        border-radius: 24px !important;
        padding: 14px 18px !important;
        margin-bottom: 12px !important;
        box-shadow:
            inset 0 1px 1px rgba(255, 255, 255, 0.2),
            0 8px 24px rgba(0, 0, 0, 0.32) !important;
    }

    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] * {
        color: #F1F5F9 !important;
        background: transparent !important;
    }

    [data-testid="stChatMessage"] a {
        color: #93C5FD !important;
    }

    /* =======================================================
       ডাবল-বক্স ফিক্স: চ্যাট ইনপুট বক্স (একদম Gemini-র মতো সিঙ্গেল লিকুইড গ্লাস পিল)
       ======================================================= */
    [data-testid="stChatInput"] {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 0 !important;
    }

    [data-testid="stChatInput"] > div {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.13), rgba(255, 255, 255, 0.05)) !important;
        backdrop-filter: blur(24px) saturate(180%) !important;
        -webkit-backdrop-filter: blur(24px) saturate(180%) !important;
        border: 1px solid rgba(255, 255, 255, 0.24) !important;
        border-radius: 999px !important;
        padding: 4px 10px 4px 18px !important;
        box-shadow:
            inset 0 1.5px 2px rgba(255, 255, 255, 0.32),
            inset 0 -1px 3px rgba(147, 197, 253, 0.18),
            0 10px 32px rgba(0, 0, 0, 0.5) !important;
    }

    /* ভেতরের সব সাব-বক্স স্বচ্ছ করা যাতে চারকোনা বর্ডার না আসে */
    [data-testid="stChatInput"] > div > div,
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="base-input"] {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }

    [data-testid="stChatInput"] > div:focus-within {
        border-color: rgba(147, 197, 253, 0.6) !important;
        box-shadow:
            inset 0 1.5px 2px rgba(255, 255, 255, 0.4),
            0 0 0 1px rgba(96, 165, 250, 0.3),
            0 10px 32px rgba(0, 0, 0, 0.55) !important;
    }

    [data-testid="stChatInput"] textarea {
        color: #FFFFFF !important;
        caret-color: #60A5FA !important;
        background: transparent !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: rgba(226, 232, 240, 0.65) !important;
    }

    /* সেন্ড বাটন — গোল লিকুইড গ্লাস বাবল */
    [data-testid="stChatInputSubmitButton"] {
        background: linear-gradient(135deg, rgba(96, 165, 250, 0.35), rgba(167, 139, 250, 0.25)) !important;
        border: 1px solid rgba(255, 255, 255, 0.32) !important;
        border-radius: 50% !important;
        color: #FFFFFF !important;
        box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.45) !important;
    }

    [data-testid="stChatInputSubmitButton"]:hover {
        background: linear-gradient(135deg, rgba(96, 165, 250, 0.55), rgba(167, 139, 250, 0.45)) !important;
    }

    /* =======================================================
       ডাবল-বক্স ফিক্স: ভয়েস রেকর্ডার পিল (ভেতরে কোনো চারকোনা বক্স নেই)
       ======================================================= */
    [data-testid="stAudioInput"] {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 0 !important;
        margin-top: 6px !important;
    }

    [data-testid="stAudioInput"] label,
    [data-testid="stAudioInput"] label p {
        color: rgba(226, 232, 240, 0.72) !important;
        font-size: 0.82rem !important;
        margin-bottom: 4px !important;
    }

    [data-testid="stAudioInput"] > div {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.11), rgba(255, 255, 255, 0.04)) !important;
        backdrop-filter: blur(20px) saturate(160%) !important;
        -webkit-backdrop-filter: blur(20px) saturate(160%) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 999px !important;
        overflow: hidden !important;
        padding: 2px 12px !important;
        box-shadow:
            inset 0 1px 1.5px rgba(255, 255, 255, 0.25),
            0 6px 20px rgba(0, 0, 0, 0.35) !important;
    }

    [data-testid="stAudioInput"] > div > div {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }

    /* সব বাটন — ক্লিন লিকুইড গ্লাস পিল */
    .stButton > button {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.09), rgba(255, 255, 255, 0.03)) !important;
        backdrop-filter: blur(18px) !important;
        -webkit-backdrop-filter: blur(18px) !important;
        color: #E2E8F0 !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 999px !important;
        font-weight: 500 !important;
        padding: 0.5rem 1.1rem !important;
        box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.2) !important;
        transition: all 0.2s ease !important;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.16), rgba(255, 255, 255, 0.06)) !important;
        border-color: rgba(147, 197, 253, 0.45) !important;
        color: #FFFFFF !important;
    }

    /* Expander — লিকুইড গ্লাস */
    [data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 18px !important;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] * {
        color: #E2E8F0 !important;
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
# সাইডবার সেটিংস
# ==========================================
with st.sidebar:
    st.markdown(
        """
        <div class="sai-nav-brand" style="margin-bottom: 14px;">
            <span class="sai-stylish-s" style="font-size:2.3rem;">S</span>
            <span class="sai-normal-ai" style="font-size:1.35rem;">AI</span>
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
# টপ নেভিগেশন বার
# ==========================================
nav_left, nav_right = st.columns([3.8, 1.5], vertical_alignment="center")

with nav_left:
    st.markdown(
        """
        <div class="sai-nav-brand">
            <span class="sai-stylish-s">S</span>
            <span class="sai-normal-ai">AI</span>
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

# নতুন সক্রিয় মডেল (404 এরর ফিক্স)
MODEL_NAME = "gemini-3.5-flash-lite"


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
# চ্যাট হিস্ট্রি অথবা Gemini-স্টাইল হিরো স্ক্রিন
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []

if not st.session_state.messages:
    st.markdown(
        f"""
        <div class="gemini-hero">
            <div class="gemini-star-wrap">
                <svg width="44" height="44" viewBox="0 0 24 24" fill="none">
                    <path d="M12 1.5C12.8 7.5 16.5 11.2 22.5 12C16.5 12.8 12.8 16.5 12 22.5C11.2 16.5 7.5 12.8 1.5 12C7.5 11.2 11.2 7.5 12 1.5Z" fill="url(#starGrad)"/>
                    <defs>
                        <linearGradient id="starGrad" x1="2" y1="2" x2="22" y2="22" gradientUnits="userSpaceOnUse">
                            <stop offset="0%" stop-color="#34D399"/>
                            <stop offset="35%" stop-color="#60A5FA"/>
                            <stop offset="70%" stop-color="#A78BFA"/>
                            <stop offset="100%" stop-color="#F43F5E"/>
                        </linearGradient>
                    </defs>
                </svg>
            </div>
            <div class="gemini-hero-brand">
                <span class="gemini-hero-s">S</span><span class="gemini-hero-ai">AI</span>
            </div>
            <div class="gemini-hero-sub">{T["hero_greeting"]}</div>
            <div class="gemini-hero-credit">{T["hero_credit"]}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Gemini অ্যাপের মতো পরপর সাজানো সাজেশন লিস্ট
    for idx, (icon, chip_text) in enumerate(T["chips"]):
        if st.button(f"{icon}  {chip_text}", key=f"chip_{idx}", use_container_width=True):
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
# উত্তর তৈরি (gemini-3.5-flash-lite + Live Search + AI Voice)
# ==========================================
def ask_gemini(contents):
    try:
        return client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=[types.Tool(google_search=types.GoogleSearch())],
                temperature=0.5,
            ),
        )
    except Exception:
        # কোনো কারণে সার্চ টুলসহ ভয়েসে সমস্যা হলে সার্চ ছাড়া ব্যাকআপ কল
        return client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.5,
            ),
        )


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
                role=role if False else "user",
                parts=[types.Part.from_text(text=incoming_text)],
            )
        )

    with st.chat_message("assistant", avatar="✨"):
        with st.spinner(T["thinking"]):
            try:
                response = ask_gemini(chat_contents)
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
