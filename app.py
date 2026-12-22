import os
import re
import io
import asyncio
import hashlib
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
        "creator_label": "**Creator:** Sadbin Sadid",
        "header_sub": "Created by <strong>Sadbin Sadid</strong> • Voice & Live Web Search AI",
        "voice_settings": "🔊 Voice Settings",
        "voice_toggle": "Enable AI Voice Replies",
        "voice_gender_label": "Choose AI Voice:",
        "male": "Male Voice",
        "female": "Female Voice",
        "autoplay_toggle": "Auto-play AI Voice",
        "features_md": """
**Features:**
* 🎤 Ask via Voice or Text
* 🔊 Natural AI Voice Replies
* 🌐 Live Google & Wikipedia Search
* 🧠 Custom Trained Knowledge
""",
        "new_chat": "🗑️ Start New Chat",
        "api_error": "API Key not found! Please add `GEMINI_API_KEY` in Streamlit Secrets.",
        "welcome_html": (
            'Hello! I am <span class="sai-inline-s">S</span><strong>AI</strong>, '
            'created by <strong>Sadbin Sadid</strong>. '
            'Type a question below or tap the mic to speak—I can search the live web and answer in voice!'
        ),
        "mic_label": "🎤 Speak to ask (English or Bangla)",
        "chat_placeholder": "Ask anything...",
        "voice_sent": "🎤 Voice message sent",
        "thinking": "S AI is listening, thinking & searching...",
        "sources_title": "🌐 Web Sources",
        "fallback_error": "Sorry, I couldn't generate a response right now. Please try again.",
        "err_prefix": "Something went wrong",
    },
    "bn": {
        "switch_btn": "🌐 English",
        "sidebar_lang_btn": "🌐 Switch to English",
        "creator_label": "**ক্রিয়েটর:** সাদবিন সাদিদ (Sadbin Sadid)",
        "header_sub": "নির্মাতা: <strong>সাদবিন সাদিদ</strong> • ভয়েস ও লাইভ ওয়েব সার্চ AI",
        "voice_settings": "🔊 ভয়েস সেটিংস",
        "voice_toggle": "AI ভয়েসে উত্তর শোনাও",
        "voice_gender_label": "AI কণ্ঠস্বর বেছে নাও:",
        "male": "পুরুষ কণ্ঠ",
        "female": "নারী কণ্ঠ",
        "autoplay_toggle": "উত্তর এলে অটো প্লে হবে",
        "features_md": """
**সুবিধাসমূহ:**
* 🎤 কথা বলে ও লিখে প্রশ্ন করা
* 🔊 ন্যাচারাল AI ভয়েসে উত্তর শোনা
* 🌐 গুগল ও উইকিপিডিয়া লাইভ সার্চ
* 🧠 ক্রিয়েটরের শেখানো কাস্টম তথ্য
""",
        "new_chat": "🗑️ নতুন চ্যাট শুরু করো",
        "api_error": "API Key পাওয়া যায়নি! Streamlit Secrets-এ `GEMINI_API_KEY` সেট করো।",
        "welcome_html": (
            'আসসালামু আলাইকুম! আমি <span class="sai-inline-s">S</span><strong>AI</strong>, '
            'আমাকে তৈরি করেছেন <strong>সাদবিন সাদিদ</strong>। '
            'তুমি নিচে লিখে অথবা মাইক বাটনে চাপ দিয়ে কথা বলে যেকোনো প্রশ্ন করতে পারো!'
        ),
        "mic_label": "🎤 কথা বলে প্রশ্ন করো (বাংলা বা ইংরেজিতে)",
        "chat_placeholder": "যেকোনো কিছু জিজ্ঞাসা করো...",
        "voice_sent": "🎤 ভয়েস মেসেজ পাঠানো হয়েছে",
        "thinking": "S AI শুনছে, ভাবছে ও তথ্য খুঁজছে...",
        "sources_title": "🌐 তথ্যসূত্র (Web Sources)",
        "fallback_error": "দুঃখিত, এই মুহূর্তে উত্তর তৈরি করা যায়নি। আবার চেষ্টা করো।",
        "err_prefix": "একটি সমস্যা হয়েছে",
    },
}

lang = st.session_state.lang
T = TEXTS[lang]


def toggle_language():
    st.session_state.lang = "bn" if st.session_state.lang == "en" else "en"


# ==========================================
# লিকুইড গ্লাস UI + হোয়াটসঅ্যাপ ডুডল ব্যাকগ্রাউন্ড CSS
# ==========================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Great+Vibes&family=Playfair+Display:ital,wght@1,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    /* হোয়াটসঅ্যাপের মতো ছোট ছোট আইকন প্যাটার্ন + স্মোকি ব্লু-গ্রে ব্যাকগ্রাউন্ড */
    .stApp {
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: #f1f5f9;
        background-color: #2c3a47;
        background-image:
            url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220' viewBox='0 0 220 220'%3E%3Cg fill='none' stroke='rgba(255,255,255,0.085)' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M25 25 h22 a6 6 0 0 1 6 6 v12 a6 6 0 0 1 -6 6 h-12 l-7 6 v-6 h-3 a6 6 0 0 1 -6 -6 v-12 a6 6 0 0 1 6 -6 z' transform='rotate(-10 36 37)'/%3E%3Cpath d='M125 22 L128 32 L138 35 L128 38 L125 48 L122 38 L112 35 L122 32 Z'/%3E%3Cpath d='M144 20 L145.5 24.5 L150 26 L145.5 27.5 L144 32 L142.5 27.5 L138 26 L142.5 24.5 Z'/%3E%3Crect x='174' y='34' width='24' height='18' rx='6' transform='rotate(12 186 43)'/%3E%3Ccircle cx='182' cy='43' r='1.5' fill='rgba(255,255,255,0.09)'/%3E%3Ccircle cx='190' cy='43' r='1.5' fill='rgba(255,255,255,0.09)'/%3E%3Cline x1='186' y1='27' x2='186' y2='33'/%3E%3Crect x='38' y='105' width='10' height='17' rx='5' transform='rotate(15 43 113)'/%3E%3Cpath d='M32 115 a11 11 0 0 0 22 0' transform='rotate(15 43 113)'/%3E%3Cline x1='43' y1='126' x2='43' y2='133' transform='rotate(15 43 113)'/%3E%3Ccircle cx='115' cy='115' r='13'/%3E%3Cellipse cx='115' cy='115' rx='6' ry='13'/%3E%3Cline x1='102' y1='115' x2='128' y2='115'/%3E%3Cg transform='translate(175,110) rotate(-12)'%3E%3Cline x1='0' y1='8' x2='0' y2='18'/%3E%3Cline x1='6' y1='3' x2='6' y2='23'/%3E%3Cline x1='12' y1='0' x2='12' y2='26'/%3E%3Cline x1='18' y1='5' x2='18' y2='21'/%3E%3Cline x1='24' y1='9' x2='24' y2='17'/%3E%3C/g%3E%3Ccircle cx='48' cy='182' r='14'/%3E%3Ctext x='42' y='188' font-family='Georgia, serif' font-style='italic' font-size='18' fill='rgba(255,255,255,0.08)' stroke='none'%3ES%3C/text%3E%3Ccircle cx='130' cy='182' r='9'/%3E%3Cline x1='137' y1='189' x2='144' y2='196'/%3E%3Cpath d='M188 174 L191 182 L199 184 L191 186 L188 194 L185 186 L177 184 L185 182 Z'/%3E%3C/g%3E%3C/svg%3E"),
            radial-gradient(circle at 15% 15%, rgba(148, 163, 184, 0.35) 0%, transparent 45%),
            radial-gradient(circle at 85% 80%, rgba(124, 58, 237, 0.22) 0%, transparent 50%),
            linear-gradient(145deg, #4b5c6b 0%, #2d3b48 52%, #1d2733 100%);
        background-attachment: fixed;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    [data-testid="stBottomBlockContainer"],
    [data-testid="stBottom"] {
        background: transparent !important;
    }

    /* সাইডবার লিকুইড গ্লাস */
    [data-testid="stSidebar"] {
        background: linear-gradient(160deg, rgba(255, 255, 255, 0.14), rgba(255, 255, 255, 0.04)) !important;
        backdrop-filter: blur(22px) saturate(160%) !important;
        -webkit-backdrop-filter: blur(22px) saturate(160%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.28) !important;
        box-shadow: inset -1px 0 1px rgba(255, 255, 255, 0.25), 8px 0 30px rgba(0, 0, 0, 0.25);
    }

    [data-testid="stSidebar"] * {
        color: #f8fafc !important;
    }

    /* লিকুইড গ্লাস হেডার ও লোগো */
    .glass-header {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 14px 22px;
        margin-bottom: 16px;
        border-radius: 999px;
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.22), rgba(255, 255, 255, 0.06));
        backdrop-filter: blur(20px) saturate(180%);
        -webkit-backdrop-filter: blur(20px) saturate(180%);
        border: 1.5px solid rgba(255, 255, 255, 0.42);
        box-shadow:
            inset 0 2px 3px rgba(255, 255, 255, 0.6),
            inset 0 -2px 6px rgba(196, 181, 253, 0.35),
            0 12px 32px rgba(0, 0, 0, 0.28);
    }

    .glass-logo-orb {
        width: 54px;
        height: 54px;
        min-width: 54px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(145deg, rgba(255, 255, 255, 0.32), rgba(167, 139, 250, 0.14));
        border: 1.5px solid rgba(255, 255, 255, 0.65);
        box-shadow:
            inset 0 2px 5px rgba(255, 255, 255, 0.8),
            inset 0 -3px 6px rgba(192, 132, 252, 0.45),
            0 6px 18px rgba(0, 0, 0, 0.25);
    }

    .sai-title-wrap {
        display: flex;
        flex-direction: column;
        line-height: 1.1;
    }

    .sai-brand {
        display: flex;
        align-items: baseline;
        gap: 4px;
    }

    /* স্টাইলিশ S */
    .sai-stylish-s {
        font-family: 'Great Vibes', 'Playfair Display', Georgia, serif;
        font-size: 3.1rem;
        font-weight: 400;
        background: linear-gradient(135deg, #ffffff 0%, #e0e7ff 45%, #c4b5fd 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        filter: drop-shadow(0 2px 6px rgba(196, 181, 253, 0.55));
        padding: 0 7px 0 2px;
        line-height: 0.9;
    }

    /* সাধারণ AI */
    .sai-normal-ai {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.85rem;
        font-weight: 700;
        color: #ffffff;
        letter-spacing: 0.06em;
        text-shadow: 0 2px 8px rgba(0, 0, 0, 0.25);
    }

    .sai-sub {
        font-size: 0.8rem;
        color: rgba(241, 245, 249, 0.85);
        margin-top: 2px;
    }

    .sai-inline-s {
        font-family: 'Great Vibes', 'Playfair Display', Georgia, serif;
        font-size: 1.65em;
        color: #e9d5ff;
        padding: 0 4px 0 1px;
    }

    /* চ্যাট মেসেজ বাবল — লিকুইড গ্লাস */
    [data-testid="stChatMessage"] {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.16), rgba(255, 255, 255, 0.05)) !important;
        backdrop-filter: blur(18px) saturate(160%) !important;
        -webkit-backdrop-filter: blur(18px) saturate(160%) !important;
        border: 1px solid rgba(255, 255, 255, 0.32) !important;
        border-radius: 26px !important;
        padding: 14px 18px !important;
        margin-bottom: 12px !important;
        box-shadow:
            inset 0 1px 2px rgba(255, 255, 255, 0.45),
            inset 0 -1px 4px rgba(196, 181, 253, 0.2),
            0 8px 24px rgba(0, 0, 0, 0.22) !important;
        color: #f8fafc !important;
    }

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] span {
        color: #f8fafc !important;
    }

    /* চ্যাট ইনপুট টেক্সট বক্স — পিল শেপ লিকুইড গ্লাস */
    [data-testid="stChatInput"] > div {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.22), rgba(255, 255, 255, 0.07)) !important;
        backdrop-filter: blur(22px) saturate(180%) !important;
        -webkit-backdrop-filter: blur(22px) saturate(180%) !important;
        border: 1.5px solid rgba(255, 255, 255, 0.48) !important;
        border-radius: 999px !important;
        padding: 4px 10px 4px 18px !important;
        box-shadow:
            inset 0 2px 4px rgba(255, 255, 255, 0.6),
            inset 0 -2px 5px rgba(216, 180, 254, 0.35),
            0 10px 30px rgba(0, 0, 0, 0.3) !important;
    }

    [data-testid="stChatInput"] textarea {
        color: #ffffff !important;
        background: transparent !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: rgba(255, 255, 255, 0.78) !important;
    }

    /* সেন্ড আইকন বাটন — গোল লিকুইড গ্লাস */
    [data-testid="stChatInputSubmitButton"] {
        border-radius: 50% !important;
        background: linear-gradient(145deg, rgba(255, 255, 255, 0.32), rgba(255, 255, 255, 0.08)) !important;
        border: 1px solid rgba(255, 255, 255, 0.55) !important;
        color: #ffffff !important;
        box-shadow: inset 0 1px 3px rgba(255, 255, 255, 0.75), 0 4px 12px rgba(0, 0, 0, 0.25) !important;
    }

    /* ভয়েস রেকর্ডার বক্স — লিকুইড গ্লাস */
    [data-testid="stAudioInput"] {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.18), rgba(255, 255, 255, 0.06)) !important;
        backdrop-filter: blur(18px) saturate(160%) !important;
        -webkit-backdrop-filter: blur(18px) saturate(160%) !important;
        border: 1.5px solid rgba(255, 255, 255, 0.38) !important;
        border-radius: 999px !important;
        padding: 10px 18px !important;
        box-shadow:
            inset 0 2px 3px rgba(255, 255, 255, 0.5),
            inset 0 -2px 5px rgba(196, 181, 253, 0.25),
            0 8px 24px rgba(0, 0, 0, 0.22) !important;
    }

    [data-testid="stAudioInput"] label {
        color: #f8fafc !important;
        font-weight: 600 !important;
    }

    /* সব বাটন — লিকুইড গ্লাস পিল */
    .stButton > button {
        border-radius: 999px !important;
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.24), rgba(255, 255, 255, 0.08)) !important;
        backdrop-filter: blur(16px) !important;
        border: 1.5px solid rgba(255, 255, 255, 0.45) !important;
        color: #ffffff !important;
        font-weight: 600 !important;
        box-shadow:
            inset 0 1.5px 3px rgba(255, 255, 255, 0.6),
            inset 0 -2px 4px rgba(196, 181, 253, 0.3),
            0 6px 18px rgba(0, 0, 0, 0.22) !important;
        transition: all 0.2s ease !important;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        border-color: rgba(255, 255, 255, 0.75) !important;
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.32), rgba(255, 255, 255, 0.14)) !important;
    }

    /* Expander (ওয়েব সোর্স) লিকুইড গ্লাস */
    [data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(255, 255, 255, 0.24) !important;
        border-radius: 18px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# AI ভয়েস জেনারেশন ফাংশন (English ও বাংলা)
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


def generate_ai_voice(text: str, voice_gender: str = "male") -> bytes | None:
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
        <div style="display:flex;align-items:baseline;gap:4px;margin-bottom:6px;">
            <span class="sai-stylish-s" style="font-size:2.6rem;">S</span>
            <span class="sai-normal-ai" style="font-size:1.6rem;">AI</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(T["creator_label"])
    st.button(
        T["sidebar_lang_btn"],
        key="sidebar_lang_toggle",
        on_click=toggle_language,
        use_container_width=True,
    )
    st.divider()

    st.subheader(T["voice_settings"])
    voice_enabled = st.toggle(T["voice_toggle"], value=True)
    voice_gender = st.radio(
        T["voice_gender_label"],
        options=["male", "female"],
        format_func=lambda x: T["male"] if x == "male" else T["female"],
        index=0,
    )
    auto_play = st.toggle(T["autoplay_toggle"], value=True)

    st.divider()
    st.markdown(T["features_md"])
    st.divider()
    if st.button(T["new_chat"], use_container_width=True):
        st.session_state.pop("messages", None)
        st.session_state.pop("last_audio_hash", None)
        st.rerun()


# ==========================================
# লিকুইড গ্লাস মেইন হেডার + টপ ল্যাঙ্গুয়েজ সুইচ বাটন
# ==========================================
top_col1, top_col2 = st.columns([4.2, 1.3], vertical_alignment="center")

with top_col1:
    st.markdown(
        f"""
        <div class="glass-header">
            <div class="glass-logo-orb">
                <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="4" y="8" width="16" height="11" rx="4"/>
                    <circle cx="9.5" cy="13.5" r="1.2" fill="white"/>
                    <circle cx="14.5" cy="13.5" r="1.2" fill="white"/>
                    <path d="M12 4v4"/>
                    <circle cx="12" cy="3" r="1" fill="white"/>
                    <path d="M2 13h2M20 13h2"/>
                </svg>
            </div>
            <div class="sai-title-wrap">
                <div class="sai-brand">
                    <span class="sai-stylish-s">S</span>
                    <span class="sai-normal-ai">AI</span>
                </div>
                <div class="sai-sub">{T["header_sub"]}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with top_col2:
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
    "The user's interface is currently set to English. Respond in clear, natural English by default—unless the user explicitly writes or speaks in Bangla (or asks for a Bangla response), in which case respond in natural Bangla."
    if lang == "en"
    else "ইউজারের ইন্টারফেস এখন বাংলায় সেট করা আছে। ডিফল্টভাবে সুন্দর, সহজ ও প্রাঞ্জল বাংলায় উত্তর দাও—তবে ইউজার যদি ইংরেজিতে প্রশ্ন করে বা ইংরেজিতে উত্তর চায়, তবে ইংরেজিতে উত্তর দাও।"
)

SYSTEM_INSTRUCTION = f"""
Your name is **S AI** (এস এআই).
Your creator and developer is **Sadbin Sadid** (সাদবিন সাদিদ).

Core Rules:
1. Identity: If anyone asks "What is your name?", "Who are you?", "Who is the creator of this AI?", or "তোমাকে কে বানিয়েছে?", always answer clearly and proudly that your name is **S AI** and you were created by **Sadbin Sadid**. Never claim to be made by any other company.
2. Personal Knowledge Priority: If someone asks about any person or topic listed in the 'Personal Knowledge Base' below, answer directly and confidently from that information without searching the web.
3. Live Web Search: For general knowledge, news, history, science, Wikipedia facts, or anything outside the Personal Knowledge Base, use Google Search to provide accurate, up-to-date answers.
4. Language Rule: {preferred_lang_rule}
5. Tone: Be friendly, smart, concise, and clear so your responses also sound great when spoken aloud.

=== Personal Knowledge Base (Trained by Creator) ===
{custom_knowledge}
"""


# ==========================================
# চ্যাট হিস্ট্রি প্রদর্শন
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "is_welcome": True}]

for msg in st.session_state.messages:
    avatar = "✨" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        if msg.get("is_welcome"):
            st.markdown(T["welcome_html"], unsafe_allow_html=True)
        else:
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
# ভয়েস ইনপুট (মাইক) এবং টেক্সট ইনপুট নেওয়া
# ==========================================
voice_recording = st.audio_input(T["mic_label"])
text_prompt = st.chat_input(T["chat_placeholder"])

incoming_text = None
incoming_audio_bytes = None

if voice_recording is not None:
    audio_raw = voice_recording.getvalue()
    audio_hash = hashlib.md5(audio_raw).hexdigest()
    if st.session_state.get("last_audio_hash") != audio_hash:
        st.session_state["last_audio_hash"] = audio_hash
        incoming_audio_bytes = audio_raw

if text_prompt:
    incoming_text = text_prompt


# ==========================================
# উত্তর তৈরি (Gemini + Google Search + AI Voice)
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
        if m.get("is_welcome"):
            continue
        role = "user" if m["role"] == "user" else "model"
        chat_contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=m["content"])],
            )
        )

    if incoming_audio_bytes:
        voice_prompt_hint = (
            "Listen carefully to the user's voice message and respond directly in the same language they spoke."
            if lang == "en"
            else "ইউজারের ভয়েস মেসেজটি মনোযোগ দিয়ে শোনো এবং যে ভাষায় কথা বলেছে সেই ভাষায় সরাসরি উত্তর দাও।"
        )
        chat_contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=voice_prompt_hint),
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
