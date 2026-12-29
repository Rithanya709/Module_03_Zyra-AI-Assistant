import os
from typing import Dict, List

import streamlit as st
from google import genai
from google.genai import types


# ---------------------------------------------------------
# Zyra AI configuration
# ---------------------------------------------------------
MODEL_NAME = "gemini-3.5-flash-lite"  # Retained from the existing Gradio app.
DEFAULT_INSTRUCTIONS = (
    "You are Zyra, a friendly AI assistant. "
    "Explain technical topics in simple English. "
    "Give examples whenever possible. "
    "Keep answers clear and easy to understand."
)
MAX_OUTPUT_TOKENS = 1024

st.set_page_config(page_title="Zyra AI Assistant", page_icon="✨", layout="wide")

st.markdown(
    """
    <style>
      .stApp { background: #070B18; color: #F8FAFC; }
      [data-testid="stSidebar"] { background: #0D1428; }
      .stChatMessage { border: 1px solid #293653; border-radius: 12px; }
      .stButton > button { border-radius: 9px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("✨ Zyra AI Assistant")
st.caption("Your friendly AI assistant, powered by Gemini.")

api_key = None
try:
    api_key = st.secrets.get("GEMINI_API_KEY")
except (FileNotFoundError, AttributeError):
    pass
api_key = api_key or os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Gemini API key is missing. Add GEMINI_API_KEY in Streamlit Cloud → App settings → Secrets.")
    st.stop()

try:
    client = genai.Client(api_key=api_key)
except Exception as exc:
    st.error(f"Could not initialize the Gemini client: {exc}")
    st.stop()


# ---------------------------------------------------------
# Session state: separate history for each chat
# ---------------------------------------------------------
if "chats" not in st.session_state:
    st.session_state.chats = {"chat_1": {"title": "New conversation", "messages": []}}
if "active_chat" not in st.session_state:
    st.session_state.active_chat = "chat_1"
if "custom_instructions" not in st.session_state:
    st.session_state.custom_instructions = DEFAULT_INSTRUCTIONS

with st.sidebar:
    st.header("Conversations")
    if st.button("＋ New chat", use_container_width=True):
        new_id = f"chat_{len(st.session_state.chats) + 1}"
        st.session_state.chats[new_id] = {"title": "New conversation", "messages": []}
        st.session_state.active_chat = new_id
        st.rerun()

    chat_ids = list(st.session_state.chats.keys())
    labels = {chat_id: st.session_state.chats[chat_id]["title"] for chat_id in chat_ids}
    selected = st.radio(
        "Chat history",
        options=chat_ids,
        format_func=lambda chat_id: labels[chat_id],
        index=chat_ids.index(st.session_state.active_chat),
        label_visibility="collapsed",
        key="chat_selector",
    )
    if selected != st.session_state.active_chat:
        st.session_state.active_chat = selected
        st.rerun()

    st.divider()
    st.subheader("Custom instructions")
    st.session_state.custom_instructions = st.text_area(
        "Tell Zyra how to respond",
        value=st.session_state.custom_instructions,
        height=150,
        help="These instructions apply to new responses in the current app session.",
    )
    if st.button("Reset instructions", use_container_width=True):
        st.session_state.custom_instructions = DEFAULT_INSTRUCTIONS
        st.rerun()
    st.caption(f"Response limit: {MAX_OUTPUT_TOKENS:,} output tokens per reply")

active_chat = st.session_state.chats[st.session_state.active_chat]
messages: List[Dict[str, str]] = active_chat["messages"]

for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Message Zyra...")
if prompt:
    prompt = prompt.strip()
    if prompt:
        messages.append({"role": "user", "content": prompt})
        if active_chat["title"] == "New conversation":
            active_chat["title"] = prompt.replace("\n", " ")[:35]

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Zyra is thinking..."):
                try:
                    contents = [
                        types.Content(
                            role="user" if item["role"] == "user" else "model",
                            parts=[types.Part.from_text(text=item["content"])],
                        )
                        for item in messages
                    ]
                    response = client.models.generate_content(
                        model=MODEL_NAME,
                        contents=contents,
                        config=types.GenerateContentConfig(
                            system_instruction=st.session_state.custom_instructions,
                            temperature=0.7,
                            max_output_tokens=MAX_OUTPUT_TOKENS,
                        ),
                    )
                    answer = response.text or "I couldn't generate a text response. Please try again."
                    st.markdown(answer)

                    usage = getattr(response, "usage_metadata", None)
                    if usage:
                        input_tokens = getattr(usage, "prompt_token_count", None)
                        output_tokens = getattr(usage, "candidates_token_count", None)
                        if input_tokens is not None or output_tokens is not None:
                            st.caption(
                                "Token usage — "
                                f"input: {input_tokens if input_tokens is not None else 'N/A'}, "
                                f"output: {output_tokens if output_tokens is not None else 'N/A'}"
                            )
                except Exception as exc:
                    answer = (
                        "Sorry, I couldn't get a response from Gemini. "
                        "Please check the API key, model availability, network, and quota, then try again."
                    )
                    st.error(answer)
                    # Keep diagnostic detail in server logs, not in the public chat.
                    print(f"Gemini API error ({type(exc).__name__}): {exc}")

        messages.append({"role": "assistant", "content": answer})
        st.session_state.chats[st.session_state.active_chat]["messages"] = messages
