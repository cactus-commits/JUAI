import os
import time
from itertools import pairwise
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()


# Backend address without path, e.g. http://backend:8000 in Docker.
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
ASK_URL = f"{BACKEND_URL}/JUAI/ask"

# Max questions per minute for one user. The backend limit is shared by all users.
SESSION_LIMIT = 5
ERROR_MESSAGES = {
    429: "Många frågor just nu, vänta en minut och försök igen.",
    503: "Språkmodellen svarar inte just nu, försök igen.",
}
DEFAULT_ERROR = "Något gick fel, försök igen."
# Same limits as Prompt and ChatMessage in data_models.py (3 questions and 3 answers).
MAX_HISTORY = 6
MAX_CONTENT = 2000
DISCLAIMER = "⚠️ JUAI är ett skolprojekt och inte skatterådgivning. Svaren kan bli fel, så kolla med Skatteverket innan du deklarerar."

EXAMPLE_QUESTIONS = [
    "Får jag dra av resor till jobbet?",
    "Vad är maximibeloppet?",
    "Vad är räntan på bolån?",
]

# Create empty list for chat-history.


def init_session_states():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    # Timestamps of questions sent, used for the limit per session.
    if "question_times" not in st.session_state:
        st.session_state.question_times = []
    # The intro bubble is animated only the first time the page loads.
    if "intro_shown" not in st.session_state:
        st.session_state.intro_shown = False
    # Question from an example button, answered on the next run.
    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None


# Shows one message, with the source as a smaller line under the answer.


def show_message(message):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("source"):
            st.caption(f"Källa: {message['source']}")


# Creates all previous messages and answers as chat bubbles.
# Necessary because streamlit reruns the whole script.


def display_chat_messages():
    for message in st.session_state.messages:
        show_message(message)


# True if the user has sent SESSION_LIMIT questions in the last minute.


def session_limit_reached():
    now = time.time()
    st.session_state.question_times = [t for t in st.session_state.question_times if now - t < 60]
    return len(st.session_state.question_times) >= SESSION_LIMIT


# Sends the question to the backend. Returns (data, None) or (None, error message).


def ask_backend(prompt, history):
    try:
        # Send question in same format as Prompt in data_models.py.
        response = requests.post(ASK_URL, json={"prompt": prompt, "history": history}, timeout=60)
    except (requests.ConnectionError, requests.Timeout):
        return None, "Tjänsten går inte att nå just nu, försök igen om en stund."
    if response.status_code != 200:
        return None, ERROR_MESSAGES.get(response.status_code, DEFAULT_ERROR)
    return response.json(), None


# Earlier questions that got an answer, with the answers, as role and text only.
# Questions without an answer (error or limit) are skipped.


def build_history():
    history = []
    for message, next_message in pairwise(st.session_state.messages):
        if message["role"] == "user" and next_message["role"] == "assistant":
            history.append({"role": "user", "content": message["content"][:MAX_CONTENT]})
            history.append({"role": "assistant", "content": next_message["content"][:MAX_CONTENT]})
    return history[-MAX_HISTORY:]


# Builds the source line from the answer, or None if the answer has no paragraph.


def build_source(data):
    if not data.get("paragraph_nr"):
        return None
    source = f"12 kap. {data['paragraph_nr']} §"
    if data.get("title"):
        source += f" - {data['title']}"
    # The link is built in the backend (url in RagResponse).
    if data.get("url"):
        source = f"[{source}]({data['url']})"
    return source


# Callbacks run before the script reruns, so the buttons are already hidden on that run.


def ask_example(question):
    st.session_state.pending_question = question


# Empties the chat. question_times is kept, otherwise clearing would bypass the limit.


def clear_chat():
    st.session_state.messages = []


# Three example questions in a row, only before the first question.


def example_buttons():
    columns = st.columns(3)
    for column, question in zip(columns, EXAMPLE_QUESTIONS, strict=False):
        with column:
            st.button(question, on_click=ask_example, args=(question,), width="stretch")


# Sends the question to the backend and displays the question and the answer.


def answer_question(prompt):
    # Built before the new question is added, so it only holds earlier messages.
    history = build_history()

    # Displays the question and stores in history.
    show_message({"role": "user", "content": prompt})
    st.session_state.messages.append({"role": "user", "content": prompt})

    if session_limit_reached():
        st.warning(f"Du kan ställa {SESSION_LIMIT} frågor i minuten. Vänta en stund och försök igen.")
        return
    st.session_state.question_times.append(time.time())

    with st.spinner("Letar i lagtexten..."):
        data, error = ask_backend(prompt, history)
    if error:
        st.error(error)
        return

    # Answer has same fields as RagResponse in data_models.py.
    message = {"role": "assistant", "content": data["answer"], "source": build_source(data)}
    # Display answer and store in history.
    show_message(message)
    st.session_state.messages.append(message)


def header():
    st.title("Kan jag dra av det här?")
    st.markdown("Fråga om resor till jobbet, arbetsrum, verktyg och andra avdrag i tjänsten. Svaren bygger på 12 kap. inkomstskattelagen.")


INTRO_PARTS = [
    "**Det här kan jag:** svara på frågor om avdrag i inkomstslaget tjänst, alltså för dig som är anställd, och visa vilken paragraf svaret bygger på.",
    "**Det här kan jag inte:** sånt som inte står i 12 kap. (t.ex. ränteavdrag, ROT/RUT eller avdrag i ett företag), räkna på din deklaration eller ge personliga råd.",
    "Du kan ställa följdfrågor, jag minns de tre senaste frågorna och svaren. Vill du börja om, töm chatten.",
]

# Yields the intro word by word, with a short pause between the parts.


def intro_stream():
    for i, part in enumerate(INTRO_PARTS):
        if i > 0:
            time.sleep(0.6)
            yield "\n\n"
        for word in part.split(" "):
            yield word + " "
            time.sleep(0.03)


# Chat bubble about what the bot can and cannot do.
# Animated only on first page load, Streamlit reruns the script on every question.


def intro_message():
    with st.chat_message("assistant"):
        if st.session_state.intro_shown:
            st.markdown("\n\n".join(INTRO_PARTS))
        else:
            st.write_stream(intro_stream())
            st.session_state.intro_shown = True


def layout():
    image_path = Path(__file__).parent / "logo" / "image.png"

    st.set_page_config(page_title="Kan jag dra av det här?", page_icon=str(image_path))

    # Logo centered and small at the top.
    left, mid, right = st.columns([1.5, 3, 1.5])
    with mid:
        st.image(str(image_path), width="stretch")

    header()
    intro_message()

    # The square of text at the bottom, with the disclaimer under it.
    # The clear button is filled in last, when we know if the chat has messages.
    with st.bottom:
        clear_slot = st.empty()
        typed = st.chat_input("Ställ en fråga om avdrag i tjänst")
        st.caption(DISCLAIMER)

    # A typed question or one from an example button.
    prompt = typed or st.session_state.pending_question
    st.session_state.pending_question = None

    display_chat_messages()
    if not st.session_state.messages and not prompt:
        example_buttons()
    if prompt:
        answer_question(prompt)

    if st.session_state.messages:
        clear_slot.button("Töm chatten", icon=":material/delete:", type="tertiary", on_click=clear_chat)


# Runs when app starts with streamlit run.
# History must exist before layout() tries to display it.
if __name__ == "__main__":
    init_session_states()
    layout()
