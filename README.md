# 🤖 AI Chatbot with LangGraph

An AI-powered chatbot built with **Python, LangChain, and LangGraph**, featuring tool calling, Retrieval-Augmented Generation (RAG), and persistent conversation history.

The application provides a Streamlit chat interface where users can interact with different LLM providers, search the internet, perform calculations, retrieve weather information, and ask questions about uploaded PDF documents.

## ✨ Features

- **Multiple LLM Providers** — Switch between Google Gemini, Groq, and Ollama.
- **AI Agent with Tool Calling** — Uses LangGraph to determine when external tools are needed.
- **Web Search** — Retrieves current information using Tavily Search.
- **Calculator** — Performs mathematical calculations through a custom tool.
- **Weather Information** — Retrieves current weather data using OpenWeather API.
- **PDF-based RAG** — Upload PDF documents and ask questions based on their content.
- **Vector Search** — Uses Google Gemini Embeddings and FAISS for document retrieval.
- **Conversation Management** — Create new conversations and switch between previous chats.
- **Persistent Chat History** — Stores conversation checkpoints using SQLite.
- **Streaming Responses** — Displays AI responses as they are generated.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | LLM integration and tool development |
| LangGraph | Agent workflow orchestration |
| Streamlit | Chat interface |
| Google Gemini | LLM and embedding provider |
| Groq | LLM provider |
| Ollama | Local LLM provider |
| Tavily | Web search |
| OpenWeather | Weather information |
| FAISS | Vector database |
| SQLite | Conversation persistence |

### Agent Workflow

1. The user sends a message through the Streamlit interface.
2. The chatbot node sends the conversation history and system prompt to the selected LLM.
3. The LLM determines whether a tool is required.
4. LangGraph routes execution to the Tool Node when a tool is requested.
5. The tool executes and returns its result.
6. The chatbot node processes the tool result and generates a response.
7. The conversation state is persisted using SQLite.

## 📄 PDF Retrieval-Augmented Generation (RAG)

The application supports PDF document uploads through the Streamlit chat interface.

### Document Processing Pipeline

1. Upload a PDF document.
2. Load the document using `PyPDFLoader`.
3. Split the document into smaller chunks using `RecursiveCharacterTextSplitter`.
4. Generate embeddings using `GoogleGenerativeAIEmbeddings`.
5. Store document vectors using FAISS.
6. Retrieve relevant document chunks when the user asks a question.

### RAG Configuration

| Parameter | Value |
|---|---|
| Chunk size | 800 |
| Chunk overlap | 100 |
| Embedding model | `gemini-embedding-001` |
| Vector store | FAISS |
| Retrieval method | Similarity search |
| Retrieved documents | Top 3 |

## 🔧 Available Tools

| Tool | Description |
|---|---|
| `search_tool` | Searches the internet using Tavily |
| `calculator_tool` | Evaluates mathematical expressions |
| `get_weather_openweather` | Retrieves weather information using OpenWeather |
| `rag_tool` | Retrieves relevant content from stored PDF documents |

## 🧠 Supported LLM Providers

The application supports three LLM providers:

| Provider | Integration | Model |
|---|---|---|
| Google Gemini | `ChatGoogleGenerativeAI` | `gemini-3.5-flash-lite` |
| Groq | `ChatGroq` | `qwen/qwen3.8-27b` |
| Ollama | `ChatOllama` | `qwen3.5:4b` |

Users can switch between providers using the model selector in the Streamlit sidebar.

## 💾 Conversation Persistence

The application uses LangGraph's SQLite checkpointer to maintain conversation history.

Each conversation is identified by a unique UUID-based `thread_id`.

This enables users to:
- Start a new conversation.
- Switch between existing conversations.
- Maintain conversation context across interactions.

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/Laginjas/chatbot.git
cd chatbot
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

```env
GOOGLE_API_KEY=your_google_api_key
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
OPENWEATHER_API_KEY=your_openweather_api_key

# Optional: Custom FAISS database location
DB_PATH=./data/faiss_db
```

Only configure the API keys for the services you intend to use.

Never commit your `.env` file or API credentials to GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 📁 Project Structure

```text
chatbot/
│
├── app.py              # Streamlit frontend
├── main.py             # LangGraph chatbot and LLM configuration
├── tools.py            # Custom tools
├── rag.py              # PDF processing and vector retrieval
│
├── requirements.txt    # Python dependencies
├── .env                # Environment variables
├── .gitignore
│
└── data/
    ├── chatbot.db      # SQLite conversation database
    └── faiss_db/       # FAISS vector database
```

## 📌 Future Improvements

- Support multiple PDF documents with better document management.
- Improve RAG retrieval accuracy.
- Add document deletion and replacement functionality.
- Improve error handling and tool execution monitoring.
- Add Human-in-the-Loop approval for sensitive actions.
- Improve conversation management and user experience.

## 👨‍💻 Author

**Laginjas**

GitHub: [@Laginjas](https://github.com/Laginjas)

---

Built as a hands-on project to explore LLM applications, AI agents, tool calling, RAG, and stateful workflows using LangGraph.
