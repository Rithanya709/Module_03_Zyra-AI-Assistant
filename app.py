import os
import uuid

import gradio as gr
from google import genai


# =========================================================
# ZYRA AI - CONFIGURATION
# =========================================================

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Add it to your environment "
        "variables or your Hugging Face Space Secrets."
    )

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"

SYSTEM_INSTRUCTION = """
You are Zyra, a friendly AI assistant.
Explain technical topics in simple English.
Give examples whenever possible.
Keep answers clear and easy to understand.
"""


# =========================================================
# GEMINI RESPONSE
# =========================================================

def chatbot(message, history):
    """Generate a response using the current conversation's history."""
    try:
        conversation = SYSTEM_INSTRUCTION.strip() + "\n\n"

        for item in history or []:
            role = item.get("role", "")
            content = item.get("content", "")

            # Support Gradio message content represented as text or text parts.
            if isinstance(content, list):
                text_content = "".join(
                    part.get("text", "")
                    for part in content
                    if isinstance(part, dict)
                )
            elif isinstance(content, str):
                text_content = content
            else:
                continue

            if role == "user":
                conversation += f"User: {text_content}\n"
            elif role == "assistant":
                conversation += f"Assistant: {text_content}\n"

        conversation += f"User: {message}\nAssistant:"

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=conversation
        )
        return response.text or "I couldn't generate a response. Please try again."

    except Exception as exc:
        print("Gemini API error:", repr(exc))
        return "Sorry, something went wrong while generating a response. Please try again."


# =========================================================
# CONVERSATION MANAGEMENT
# =========================================================

def create_chat():
    return str(uuid.uuid4())


def get_chat_choices(chats):
    return [
        (data["title"], chat_id)
        for chat_id, data in chats.items()
    ]


def send_message(message, chats, active_id):
    if not message or not message.strip():
        return (
            chats[active_id]["messages"],
            chats,
            gr.update(choices=get_chat_choices(chats), value=active_id),
            active_id,
            ""
        )

    history = chats[active_id]["messages"]
    answer = chatbot(message, history)

    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": answer})

    if chats[active_id]["title"] == "New conversation":
        chats[active_id]["title"] = message.strip().replace("\n", " ")[:35]

    chats[active_id]["messages"] = history

    return (
        history,
        chats,
        gr.update(choices=get_chat_choices(chats), value=active_id),
        active_id,
        ""
    )


def new_chat(chats):
    new_id = create_chat()
    chats[new_id] = {
        "title": "New conversation",
        "messages": []
    }

    return (
        chats,
        new_id,
        [],
        gr.update(choices=get_chat_choices(chats), value=new_id)
    )


def open_chat(chat_id, chats):
    if chat_id and chat_id in chats:
        return chats[chat_id]["messages"], chat_id
    return [], chat_id


# =========================================================
# ZYRA AI - DARK NAVY / PURPLE CSS
# =========================================================

custom_css = """
:root, .dark, .gradio-container {
    --body-background-fill: #070B18 !important;
    --background-fill-primary: #0D1428 !important;
    --background-fill-secondary: #111B32 !important;
    --block-background-fill: #111B32 !important;
    --block-border-color: #293653 !important;
    --input-background-fill: #111B32 !important;
    --body-text-color: #F8FAFC !important;
    --block-label-text-color: #F8FAFC !important;
    --block-title-text-color: #F8FAFC !important;
    --input-placeholder-color: #A5AEC3 !important;
    --color-accent-soft: #392665 !important;
}

body, .gradio-container, .gradio-container .main {
    background: #070B18 !important;
    color: #F8FAFC !important;
}

/* Sidebar */
#sidebar {
    background: #0D1428 !important;
    border: 1px solid #293653 !important;
    border-radius: 15px !important;
    padding: 15px !important;
}
#sidebar h1, #sidebar h2, #sidebar h3,
#sidebar p, #sidebar span, #sidebar label {
    color: #F8FAFC !important;
}

/* New conversation */
#new-chat-btn, #new-chat-btn button {
    background: linear-gradient(135deg, #673DE6, #9147FF) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}

/* Conversation history */
#history-list,
#history-list > div,
#history-list fieldset {
    background: #0D1428 !important;
    border: 1px solid #293653 !important;
    border-radius: 10px !important;
}
#history-list label,
#history-list [role="radio"] {
    background: #17223B !important;
    color: #FFFFFF !important;
    border: 1px solid #344363 !important;
    border-radius: 8px !important;
    margin: 5px 0 !important;
}
#history-list label *,
#history-list [role="radio"] * {
    color: #FFFFFF !important;
    opacity: 1 !important;
}
#history-list label:has(input:checked),
#history-list [role="radio"][aria-checked="true"] {
    background: #392665 !important;
    border-color: #A477FF !important;
}
#history-list input[type="radio"] {
    accent-color: #A477FF !important;
}

/* Conversation panel and message text */
#chat-display,
#chat-display > div {
    background: #0D1428 !important;
    border: 1px solid #293653 !important;
    color: #FFFFFF !important;
    border-radius: 12px !important;
}
#chat-display p, #chat-display span, #chat-display li,
#chat-display strong, #chat-display em {
    color: #F8FAFC !important;
}
#chat-display pre, #chat-display code {
    background: #080D1C !important;
    color: #D9C8FF !important;
}
#chat-display a {
    color: #B99AFF !important;
}

/* Message input */
#message-input textarea,
#message-input input {
    background: #111B32 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    caret-color: #FFFFFF !important;
    border: 1px solid #7047EB !important;
    border-radius: 10px !important;
}
#message-input textarea::placeholder {
    color: #A5AEC3 !important;
    -webkit-text-fill-color: #A5AEC3 !important;
    opacity: 1 !important;
}

/* Send button */
#send-btn, #send-btn button {
    background: linear-gradient(135deg, #7047EB, #9B5CFF) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}

/* Dividers and scrollbars */
#sidebar hr {
    border-color: #34405C !important;
    opacity: 1 !important;
}
.gradio-container ::-webkit-scrollbar {
    width: 7px;
}
.gradio-container ::-webkit-scrollbar-thumb {
    background: #514078 !important;
    border-radius: 10px !important;
}
"""


# =========================================================
# GRADIO INTERFACE
# =========================================================

initial_id = create_chat()
initial_chats = {
    initial_id: {
        "title": "New conversation",
        "messages": []
    }
}

with gr.Blocks(title="Zyra AI Assistant") as demo:
    chats_state = gr.State(initial_chats)
    active_state = gr.State(initial_id)

    with gr.Row():
        with gr.Column(scale=1, min_width=240, elem_id="sidebar"):
            gr.Markdown("## ✨ Zyra AI")
            gr.Markdown("Your personal AI assistant")

            new_button = gr.Button(
                "+ New Chat",
                elem_id="new-chat-btn"
            )

            gr.Markdown("### Recent conversations")

            history_list = gr.Radio(
                choices=get_chat_choices(initial_chats),
                value=initial_id,
                label="Chat history",
                interactive=True,
                elem_id="history-list"
            )

            gr.Markdown("---\nPowered by Google Gemini")

        with gr.Column(scale=4):
            gr.Markdown("# ✨ Zyra AI Assistant")
            gr.Markdown(
                "Ask questions, explore ideas, and discover something new."
            )

            chat_display = gr.Chatbot(
                value=[],
                height=480,
                elem_id="chat-display"
            )

            message_box = gr.Textbox(
                placeholder="Message Zyra...",
                show_label=False,
                lines=2,
                elem_id="message-input"
            )

            send_button = gr.Button(
                "Send",
                variant="primary",
                elem_id="send-btn"
            )

    send_button.click(
        send_message,
        inputs=[message_box, chats_state, active_state],
        outputs=[
            chat_display,
            chats_state,
            history_list,
            active_state,
            message_box
        ]
    )

    message_box.submit(
        send_message,
        inputs=[message_box, chats_state, active_state],
        outputs=[
            chat_display,
            chats_state,
            history_list,
            active_state,
            message_box
        ]
    )

    new_button.click(
        new_chat,
        inputs=[chats_state],
        outputs=[
            chats_state,
            active_state,
            chat_display,
            history_list
        ]
    )

    history_list.change(
        open_chat,
        inputs=[history_list, chats_state],
        outputs=[chat_display, active_state]
    )


if __name__ == "__main__":
    demo.launch(
        theme=gr.themes.Base(
            primary_hue="violet",
            neutral_hue="slate"
        ),
        css=custom_css
    )
