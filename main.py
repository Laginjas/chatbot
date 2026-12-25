from typing import TypedDict, Annotated
from langchain_core.messages import HumanMessage, BaseMessage, ToolMessage, AIMessage, SystemMessage
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph.message import add_messages
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition

from tools import search_tool, calculator_tool, get_weather_openweather, rag_tool
from dotenv import load_dotenv

load_dotenv()

import sqlite3
import uuid
import os

def generate_id():
    return str(uuid.uuid4())

def get_all_threads():
    all_threads = set()

    for thread in checkpoint.list(None):
        configurable = thread.config.get("configurable", {})
        thread_id = configurable.get("thread_id")

        if thread_id:
            all_threads.add(thread_id)

    return list(all_threads)

#Establish sqlite connection
os.makedirs("./data", exist_ok=True)
conn = sqlite3.connect("./data/chatbot.db", check_same_thread=False)
checkpoint = SqliteSaver(conn)

#Initialize LLM model
def create_chatbot(model = "Gemini", connect = True):

    if (model == "Ollama"):
        llm = ChatOllama(
        model="qwen3.5:4b",
        num_ctx=8192
        )
    elif (model == "Groq"):
        llm = ChatGroq(
            model = "qwen/qwen3.8-27b",
        )
    elif (model == "Gemini"):
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite"
        )
    else :
        raise ValueError("Invalid Model")

    tools = [search_tool, calculator_tool, get_weather_openweather, rag_tool]
    llm_with_tools = llm.bind_tools(tools)


    #Create the langgraph node
    class ChatState(TypedDict):
        messages : Annotated[list[BaseMessage], add_messages]

    system_prompt ="""
    You are useful AI Assistant with access to several tools.

    Tool usage instruction : 
    Use "rag_tool" for questions about uploaded PDF or document
    Use "search_tool" to find information about current event or information that requires internet search.
    Use "calculator_tool" to calculate mathematical equation. Use this tool to calculate complex equation.
    Use "get_weather_openweather" to find the current whether in given city.
    
    Answer general question directly when no tool is required.
    If the user asks about PDF but no document is available, ask them to upload a PDF.
    After receiving tool result, provide a clear, helpful and structured final answer.
    """

    def chat_node(state : ChatState):
        messages = [SystemMessage(content=system_prompt), *state['messages']]
        response = llm_with_tools.invoke(messages)
        return {'messages' : [response]}

    tool_node = ToolNode(tools, handle_tool_errors=True)

    graph = StateGraph(ChatState)

    graph.add_node('chatbot', chat_node)
    graph.add_node("tools", tool_node)

    graph.add_edge(START, 'chatbot')
    graph.add_conditional_edges('chatbot', tools_condition)
    graph.add_edge("tools", "chatbot")

    chatbot = graph.compile(checkpointer=checkpoint)

    return chatbot

if (__name__ == "__main__"):
    #Testing code

    #Chatbot initialization
    # chatbot = create_chatbot("Gemini")
    # thread = "test_thread"
    # config = {"configurable" : {"thread_id" : thread}}

    # #Invoking example
    # result = chatbot.invoke({"messages" : [HumanMessage("Hello")]}, config=config)
    # print(result['messages'])

    #Streaming Example
    # temp = ""
    # print("Invoking...\n" + "="*50)
    # for message_chunk, metadata in chatbot.stream(
    #     {"messages" : [HumanMessage("Baca SATU email saja dari tools yang dihubungkan")]}, 
    #     config=config,
    #     stream_mode="messages"
    # ):
    #     # print(message_chunk)
    #     # print("\n\n")
    #     if (isinstance(message_chunk, ToolMessage)):
    #         tool_name = getattr(message_chunk, "name", "tool")
    #         print("Calling tool : " + tool_name)
    #         print("="*50)
        
    #     if (isinstance(message_chunk, AIMessage) and message_chunk.content):
    #         # temp += message_chunk.content
    #         print(message_chunk.content[0]["text"], end ="", flush=True)
    # print("\n" + temp)

    # #Getting all threads
    # print(get_all_threads())
    pass

