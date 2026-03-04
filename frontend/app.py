# -*- coding: utf-8 -*-
"""Streamlit frontend for the RAG Chatbot."""

import streamlit as st
import requests

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import API_BASE_URL

# ── Page Config ─────────────────────────────────────────────────────────

st.set_page_config(
    page_title="RAG Chatbot — Presight.io Privacy Policy",
    page_icon="🤖",
    layout="centered",
)

# ── Custom CSS ──────────────────────────────────────────────────────────

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* Global */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f2d 0%, #1a1a3e 100%);
    }
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #e8e8f0;
    }
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown label {
        color: #9090b0;
    }

    /* Status badges */
    .status-online {
        background: rgba(0, 214, 143, 0.12);
        border: 1px solid rgba(0, 214, 143, 0.3);
        color: #00d68f;
        padding: 6px 16px;
        border-radius: 20px;
        font-size: 0.82rem;
        font-weight: 600;
        text-align: center;
    }
    .status-offline {
        background: rgba(255, 107, 107, 0.12);
        border: 1px solid rgba(255, 107, 107, 0.3);
        color: #ff6b6b;
        padding: 6px 16px;
        border-radius: 20px;
        font-size: 0.82rem;
        font-weight: 600;
        text-align: center;
    }
    .status-loading {
        background: rgba(254, 202, 87, 0.12);
        border: 1px solid rgba(254, 202, 87, 0.3);
        color: #feca57;
        padding: 6px 16px;
        border-radius: 20px;
        font-size: 0.82rem;
        font-weight: 600;
        text-align: center;
    }

    /* Source cards */
    .source-card {
        background: rgba(108, 92, 231, 0.06);
        border: 1px solid rgba(108, 92, 231, 0.15);
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 8px;
        font-size: 0.84rem;
        line-height: 1.5;
    }
    .source-score {
        color: #a855f7;
        font-weight: 600;
        font-size: 0.78rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Session State ───────────────────────────────────────────────────────

if "messages" not in st.session_state:
    st.session_state.messages = []
if "bot_ready" not in st.session_state:
    st.session_state.bot_ready = False
if "segments" not in st.session_state:
    st.session_state.segments = 0


# ── Helper Functions ────────────────────────────────────────────────────

def api_url(path: str) -> str:
    return f"{API_BASE_URL}{path}"


def check_backend_health() -> bool:
    """Return True if the backend is reachable."""
    try:
        r = requests.get(api_url("/api/health"), timeout=3)
        return r.status_code == 200
    except Exception:
        return False


def configure_chatbot(api_key: str) -> dict:
    """Send the API key to the backend to initialise the chatbot."""
    r = requests.post(
        api_url("/api/configure"),
        json={"api_key": api_key},
        timeout=120,
    )
    return r.json() if r.status_code == 200 else {"error": r.json().get("detail", "Unknown error")}


def send_chat(message: str) -> dict:
    """Send a chat message and return the response."""
    r = requests.post(
        api_url("/api/chat"),
        json={"message": message},
        timeout=120,
    )
    return r.json() if r.status_code == 200 else {"error": r.json().get("detail", "Unknown error")}


# ── Sidebar ─────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("# 🤖 RAG Chatbot")
    st.markdown("Ask questions about the **Presight.io Privacy Policy**")
    st.divider()

    # Status indicator
    backend_ok = check_backend_health()
    if st.session_state.bot_ready:
        st.markdown('<div class="status-online">● Online</div>', unsafe_allow_html=True)
        st.caption(f"📄 {st.session_state.segments} segments loaded")
    elif backend_ok:
        st.markdown('<div class="status-offline">● Awaiting API Key</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="status-offline">● Backend Offline</div>', unsafe_allow_html=True)
        st.error("Cannot reach backend. Start it with:\n```\npython -m uvicorn backend.api:app --port 8000\n```")

    st.divider()

    # Configuration form
    st.markdown("### ⚙️ Configuration")
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        placeholder="AIza...",
        disabled=not backend_ok,
    )

    col1, col2 = st.columns(2)
    with col1:
        start_btn = st.button(
            "🚀 Start" if not st.session_state.bot_ready else "🔄 Restart",
            disabled=not backend_ok,
            use_container_width=True,
        )
    with col2:
        clear_btn = st.button("🗑️ Clear Chat", use_container_width=True)

    if start_btn and api_key:
        with st.spinner("Initializing chatbot… (crawling & embedding)"):
            result = configure_chatbot(api_key)
        if "error" in result:
            st.error(f"⚠️ {result['error']}")
        else:
            st.session_state.bot_ready = True
            st.session_state.segments = result.get("segments", 0)
            st.session_state.messages = []
            st.rerun()
    elif start_btn and not api_key:
        st.warning("Please enter your Gemini API key.")

    if clear_btn:
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Built with FastAPI + Streamlit")


# ── Main Chat Area ──────────────────────────────────────────────────────

st.title("💬 RAG Chatbot")

if not st.session_state.bot_ready:
    st.info("👈 Enter your Gemini API key in the sidebar and click **Start** to begin chatting.")
else:
    # Render chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"], avatar="👤" if msg["role"] == "user" else "🤖"):
            st.markdown(msg["content"])

            # Show sources for bot messages
            if msg["role"] == "assistant" and msg.get("sources"):
                with st.expander(f"📄 View Sources ({len(msg['sources'])} segments) · {msg.get('time', '')}s"):
                    for src in msg["sources"]:
                        st.markdown(
                            f'<div class="source-card">'
                            f'<span class="source-score">Score: {src["score"]}</span> — {src["text"]}'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

    # Chat input
    if prompt := st.chat_input("Type your question…"):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)

        # Get bot response
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Thinking…"):
                result = send_chat(prompt)

            if "error" in result:
                response_text = f"❌ {result['error']}"
                st.error(response_text)
                st.session_state.messages.append({"role": "assistant", "content": response_text})
            else:
                st.markdown(result["answer"])
                sources = result.get("sources", [])
                resp_time = result.get("time", 0)

                if sources:
                    with st.expander(f"📄 View Sources ({len(sources)} segments) · {resp_time}s"):
                        for src in sources:
                            st.markdown(
                                f'<div class="source-card">'
                                f'<span class="source-score">Score: {src["score"]}</span> — {src["text"]}'
                                f'</div>',
                                unsafe_allow_html=True,
                            )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": sources,
                    "time": resp_time,
                })
