# RAG Website Chatbot

A Flask-based web application that allows you to ask questions about the text content of any website. It works by scraping the website, creating semantic embeddings using `sentence-transformers`, and generating accurate responses using Google's **Gemini AI** model (RAG architecture).

## ✨ Features

- **Dynamic Web Scraping:** Input any URL; the app extracts paragraphs and lists automatically.
- **Semantic File Embedding:** Uses the robust `all-mpnet-base-v2` SentenceTransformer model for highly accurate semantic search.
- **Gemini Powered Answers:** Uses Google's Gemini API to formulate natural, detailed answers strictly based on the provided website context.
- **Beautiful Dark UI:** A modern, glassmorphism-inspired dark theme with responsive design, typing indicators, and smooth animations.
- **Context Sources:** View the exact text snippets (with similarity scores) that the AI used to generate its answer.

## 🚀 Setup & Installation

**Prerequisites:**
- Python 3.8+
- An active Internet connection
- A Google Gemini API Key. Get one [here](https://aistudio.google.com/app/apikey).

1. **Clone or Download the repository.**

2. **Create a virtual environment (Recommended):**
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment:**
   - On Windows:
     ```bash
     .\.venv\Scripts\activate
     ```
   - On Mac/Linux:
     ```bash
     source .venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: The first run might take a few moments to download the SentenceTransformer model ~420MB).*

## 💻 Usage

1. **Start the Flask Server:**
   ```bash
   python app.py
   ```

2. **Open the App:** Navigate to [http://localhost:5000](http://localhost:5000) in your web browser.

3. **Configure:** 
   - Enter your target **Website URL** (e.g., a Terms of Service page, a Wikipedia article).
   - Enter your **Gemini API Key**.
   - Click **Start Chatbot**. The app will scrape the site and build the semantic search index.

4. **Chat:** Ask questions! The bot will only answer based on the knowledge found on that specific webpage.

## 🛠️ Built With

- **Backend:** Flask, Python
- **AI / ML:** `google-generativeai`, `sentence-transformers`, `scikit-learn`, `numpy`
- **Web Scraping:** `beautifulsoup4`, `requests`
- **Frontend:** HTML5, CSS3 (Vanilla + CSS Variables), Vanilla JavaScript

## 📝 License

This project is open-source and available under the MIT License.
