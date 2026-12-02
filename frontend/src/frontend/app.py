import os
import time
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

# Create empty list for chat-history.
def init_session_states():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    # Timestamps of questions sent, used for the limit per session.
    if "question_times" not in st.session_state:
        st.session_state.question_times = []

# Creates all previous messages and answers as chat bubbles.
# Necessary because streamlit reruns the whole script.
def display_chat_messages():
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# True if the user has sent SESSION_LIMIT questions in the last minute.
def session_limit_reached():
    now = time.time()
    st.session_state.question_times = [
        t for t in st.session_state.question_times if now - t < 60
    ]
    return len(st.session_state.question_times) >= SESSION_LIMIT

# Sends the question to the backend. Returns (data, None) or (None, error message).
def ask_backend(prompt):
    try:
        # Send question in same format as Prompt in data_models.py.
        response = requests.post(ASK_URL, json={"prompt": prompt}, timeout=60)
    except (requests.ConnectionError, requests.Timeout):
        return None, "JUAI går inte att nå just nu, försök igen om en stund."
    if response.status_code != 200:
        return None, ERROR_MESSAGES.get(response.status_code, DEFAULT_ERROR)
    return response.json(), None

# Receives a new question, sends it to backend and displays the answer.
def handle_user_input():
    # The square of text at the bottom. Only runs if user-input.
    if prompt := st.chat_input("Ställ en fråga om avdrag i tjänst"):
        # Displays the question and stores in history.
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        if session_limit_reached():
            st.warning(f"Du kan ställa {SESSION_LIMIT} frågor i minuten. Vänta en stund och försök igen.")
            return
        st.session_state.question_times.append(time.time())

        with st.spinner("JUAI letar i lagtexten..."):
            data, error = ask_backend(prompt)
        if error:
            st.error(error)
            return

        # Answer has same fields as RagResponse in data_models.py.
        answer = data["answer"]
        # Only show a source when the answer is based on a paragraph.
        if data.get("paragraph_nr"):
            source = f"12 kap. {data['paragraph_nr']} §"
            if data.get("title"):
                source += f" - {data['title']}"
            # The link is built in the backend (url in RagResponse).
            if data.get("url"):
                source = f"[{source}]({data['url']})"
            answer += f"\n\n**Källa:** {source}"
        # Display answer and store in history.
        with st.chat_message("assistant"):
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
            

def layout():
    st.markdown("# JUAI")
    st.markdown("Ställ en fråga om avdrag i inkomstslaget tjänst (12 kap. inkomstskattelagen)")
    st.caption("Disclaimer: Detta är inte skatterådgivning")

    display_chat_messages()
    handle_user_input()

# Runs when app starts with streamlit run.
# History must exist before layout() tries to display it.
if __name__ == "__main__":
    init_session_states()
    layout()