import streamlit as st
from modules.dialogue_manager import process_query

from modules.memory import (
    ConversationMemory
)

st.title(
    "🎭 Wardrobe Assistant Chat"
)

if "messages" not in st.session_state:

    st.session_state.messages = []

if "memory" not in st.session_state:

    st.session_state.memory = (
        ConversationMemory()
    )

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )

prompt = st.chat_input(
    "Ask about costumes, inventory, continuity..."
)

if prompt:

    st.session_state.messages.append({

        "role": "user",

        "content": prompt

    })

    with st.chat_message("user"):

        st.markdown(prompt)

    response = process_query(
    prompt,
    st.session_state.memory
)

    with st.chat_message(
        "assistant"
    ):

        st.markdown(response)

    st.session_state.messages.append({

        "role": "assistant",

        "content": response

    })
