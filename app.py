from main import create_chatbot, generate_id, get_all_threads
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from rag import upload_document

import streamlit as st
import tempfile
import os

def new_chat():
    new_id = generate_id()
    while new_id in st.session_state["thread_list"]:
        new_id = generate_id()

    st.session_state['thread_id'] = new_id
    st.session_state['messages'] = []

    st.rerun()

def change_conversation(thread):
    st.session_state['thread_id'] = thread
    st.session_state['messages'] = []
    messages = chatbot.get_state({ 'configurable' : { 'thread_id' : thread }}).values['messages']

    for message in messages:
        if (isinstance(message, HumanMessage)):
            st.session_state['messages'].append({ 'role' : 'user', 'message' : message.content})
        elif (isinstance(message, AIMessage)):
            st.session_state['messages'].append({ 'role' : 'ai', 'message' : message.content})
        else :
            continue

    st.rerun()

#Initialize state
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'thread_list' not in st.session_state:
    st.session_state["thread_list"] = get_all_threads()

if 'thread_id' not in st.session_state:
    new_id = generate_id()

    st.session_state["thread_id"] = new_id
    # st.session_state['thread_list'].append(new_id)

config = { 'configurable' : {'thread_id' : st.session_state["thread_id"]}}

#============================== Sidebar ==============================
with st.sidebar:
    st.title("My conversation")
    st.text("Current ID : " + st.session_state['thread_id'])
    select_model = st.selectbox(
            "Model",
            ("Ollama", "Groq", "Gemini"),
            index=2
        )

    if st.button("New Chat"):
        new_chat()

    chatbot = create_chatbot(select_model)

    for thread in st.session_state['thread_list'][::-1]:
        if st.button(thread, key=thread):
            change_conversation(thread)

#============================== Main Chat ==============================
st.title("Chatbot with LangGraph")

#Load message conversation
for message in st.session_state.messages:
    with st.chat_message(message['role']):
        st.text(message['message'])

#Take user input from the chat

submission = st.chat_input(
    "Type here",
    accept_file=True,
    file_type=["pdf"]
)

user_input = None

if submission:
    #Get the text entered by the user
    user_input = submission.text

    #Get the file given by the user
    uploaded_file = submission.files

    if uploaded_file:
        pdf = uploaded_file[0]
        temporary_file_path = None

        try : 
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf"
            ) as temporary_file :
                temporary_file.write(pdf.getvalue())

            temporary_file_path = temporary_file.name

            with st.spinner(
                f"Processing {pdf.name}...",
                show_time=True
            ):
                upload_document(temporary_file_path)

            st.toast(
                f"{pdf.name} processed successfully."
            )

        except Exception as e:
            st.error(
                f"PDF processing failed : {e}"
            )

        finally:
            if (temporary_file_path and os.path.exists(temporary_file_path)):
                os.remove(temporary_file_path)


    if user_input:
        with st.chat_message('user'):
            st.text(user_input)

        if (st.session_state["thread_id"] not in st.session_state["thread_list"]):
            st.session_state["thread_list"].append(st.session_state["thread_id"])
            with st.sidebar:
                st.button(st.session_state["thread_id"], key = st.session_state["thread_id"])

        st.session_state.messages.append({'role' : 'user', 'message' : user_input})
        
        with st.chat_message('ai'):
            status_holder = { 'box' : None}

            def ai_stream():
                for message_chunk, metadata in chatbot.stream(
                    {"messages" : [HumanMessage(content = user_input)]},
                    config=config,
                    stream_mode="messages",
                ):
                    if isinstance(message_chunk, ToolMessage):
                        tool_name = getattr(message_chunk, "name", "tool")
                        if status_holder['box'] is None:
                            status_holder["box"] = st.status(
                                f"Using ${tool_name} ...", expanded=False
                            )
                        else :
                            status_holder['box'].update(
                                label=f"Using ${tool_name} ...",
                                state='running',
                                expanded=False,
                            )

                    if (isinstance(message_chunk, AIMessage)):
                        if (select_model == "Ollama" or select_model == "Groq"):
                            yield message_chunk.content
                        elif(select_model == "Gemini"):
                            if (message_chunk.content):
                                yield message_chunk.content[0]['text']

            ai_message = st.write_stream(ai_stream)

            if (status_holder['box'] is not None):
                status_holder['box'].update(
                    label="Tool Finished",
                    state='complete',
                    expanded=False,
                )

        st.session_state.messages.append({'role' : 'ai', 'message' : ai_message})