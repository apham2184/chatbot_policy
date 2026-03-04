# RAG Chatbot - Presight.io Privacy Policy

A **FastAPI + Streamlit** web application that allows you to ask questions about the Presight.io Privacy Policy. It works by scraping the privacy policy page, creating semantic embeddings using `sentence-transformers`, and generating accurate responses using Google's **Gemini AI** model (RAG architecture).

## Architecture

```
chatbot_policy/
├── backend/
│   ├── chatbot.py      # Core Chatbot class (crawl, embed, generate)
│   └── api.py          # FastAPI RESTful API server
├── frontend/
│   └── app.py          # Streamlit web UI
├── config.py           # Shared configuration constants
├── requirements.txt
└── README.md
```

| Layer | Technology | Port |
|-------|-----------|------|
| Backend API | FastAPI + Uvicorn | `8000` |
| Frontend UI | Streamlit | `8501` |

## Features

- **RESTful API**: Clean FastAPI backend with auto-generated Swagger docs (`/docs`)
- **Streamlit UI**: Modern chat interface with sidebar configuration
- **Automated Web Scraping:** Extracts content from https://www.presight.io/privacy-policy
- **Semantic Embedding:** Uses `all-mpnet-base-v2` SentenceTransformer model
- **Gemini Powered Answers:** Google Gemini API for natural, detailed answers
- **Context Sources:** View exact text snippets with similarity scores

## Setup & Installation

**Prerequisites:**
- Python 3.10+
- A Google Gemini API Key — [Get one here](https://aistudio.google.com/app/apikey)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/apham2184/chatbot_policy.git
   cd chatbot_policy
   ```

2. **Create & activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows
   .\.venv\Scripts\activate
   # Mac/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

You need to run **two servers** — the backend API and the Streamlit frontend.

### 1. Start the Backend API
```bash
python -m uvicorn backend.api:app --host 0.0.0.0 --port 8000 --reload
```

API docs available at: http://localhost:8000/docs

### 2. Start the Streamlit Frontend
```bash
streamlit run frontend/app.py
```

Open http://localhost:8501 in your browser.

### 3. Chat!
1. Enter your **Gemini API Key** in the sidebar
2. Click ** Start**
3. Ask questions about the privacy policy

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/status` | Chatbot status |
| `POST` | `/api/configure` | Initialize with API key |
| `POST` | `/api/chat` | Send a question |

## Built With

- **Backend:** FastAPI, Uvicorn, Pydantic
- **Frontend:** Streamlit
- **AI / ML:** `google-generativeai`, `sentence-transformers`, `scikit-learn`, `numpy`
- **Web Scraping:** `beautifulsoup4`, `requests`

## License

This project is open-source and available under the MIT License.
