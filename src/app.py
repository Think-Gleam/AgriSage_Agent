"""
app.py — AgriSage Streamlit front-end.

Zero-Literacy design goals
--------------------------
* Large font, high-contrast colors (green / earth tones).
* Single text box + submit button — no menus to navigate.
* Answers displayed as short bullet points when possible.
* Optional voice output via gTTS so illiterate farmers can listen.

Run locally:
    streamlit run src/app.py

Environment variables required:
    GOOGLE_API_KEY — Google Generative AI API key.
"""

from __future__ import annotations

import os
import textwrap
from io import BytesIO

import streamlit as st

# ---------------------------------------------------------------------------
# Page config (must be the first Streamlit call)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AgriSage — Your Farm Advisor",
    page_icon="🌾",
    layout="centered",
)

# ---------------------------------------------------------------------------
# Custom CSS — earth-tone, high-contrast, large text
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
        html, body, [class*="css"] { font-size: 18px; }
        .stApp { background-color: #f5f0e8; }
        .block-container { padding-top: 2rem; }
        h1 { color: #2d6a4f; font-size: 2.4rem !important; }
        h3 { color: #40916c; }
        .stTextInput > label { font-size: 1.1rem; font-weight: 600; }
        .stButton > button {
            background-color: #2d6a4f;
            color: white;
            font-size: 1.1rem;
            border-radius: 8px;
            padding: 0.5rem 2rem;
        }
        .stButton > button:hover { background-color: #40916c; }
        .answer-box {
            background-color: #d8f3dc;
            border-left: 6px solid #2d6a4f;
            padding: 1rem 1.5rem;
            border-radius: 8px;
            margin-top: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("🌾 AgriSage")
st.subheader("Your AI-powered farm advisor — ask anything about your crops!")

st.markdown(
    "_Type your farming question below. AgriSage will give you practical advice "
    "based on trusted agricultural guides._"
)
st.divider()

# ---------------------------------------------------------------------------
# Lazy-load the agent (cached so we only build the vector store once)
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner="Loading agricultural knowledge base…")
def get_agent():
    from agent import create_agent  # local import to keep startup fast
    return create_agent()


# ---------------------------------------------------------------------------
# Check API key
# ---------------------------------------------------------------------------
api_key = os.getenv("GOOGLE_API_KEY", "")
if not api_key:
    st.warning(
        "⚠️ **GOOGLE_API_KEY** is not set. "
        "Please add it to your environment variables before using AgriSage.",
        icon="🔑",
    )
    st.stop()

# ---------------------------------------------------------------------------
# Main interaction form
# ---------------------------------------------------------------------------
with st.form("question_form", clear_on_submit=False):
    question = st.text_input(
        "❓ Your question",
        placeholder="e.g. How do I treat yellow leaves on my maize crop?",
        help="Ask in any language — AgriSage will do its best to help.",
    )
    submitted = st.form_submit_button("Ask AgriSage 🌱")

if submitted and question.strip():
    with st.spinner("Thinking…"):
        try:
            chain = get_agent()
            from agent import ask as agent_ask
            result = agent_ask(chain, question)
            answer = result["answer"]
            sources = result["sources"]
        except Exception as exc:
            st.error(f"Something went wrong: {exc}")
            st.stop()

    # Display answer
    st.markdown(
        f'<div class="answer-box"><strong>AgriSage says:</strong><br><br>{answer}</div>',
        unsafe_allow_html=True,
    )

    # Optional: voice output
    try:
        from gtts import gTTS

        tts_text = textwrap.shorten(answer, width=500, placeholder="…")
        tts = gTTS(tts_text)
        audio_buffer = BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        st.audio(audio_buffer, format="audio/mp3")
    except Exception:
        pass  # gTTS is optional; skip silently if unavailable

    # Show source documents (collapsed)
    if sources:
        with st.expander("📄 Sources used"):
            for i, src in enumerate(sources, 1):
                page = src.get("page", "?")
                fname = src.get("source", "unknown")
                st.markdown(f"**{i}.** `{fname}` — page {page}")

elif submitted:
    st.warning("Please type a question before clicking **Ask AgriSage**.")

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.caption(
    "AgriSage uses AI and may make mistakes. "
    "Always verify critical advice with a local agronomist. 🌿"
)
