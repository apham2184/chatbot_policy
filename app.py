# -*- coding: utf-8 -*-
import re
import time
import numpy as np
import requests
import nltk
from bs4 import BeautifulSoup
from flask import Flask, render_template, request, jsonify
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import google.generativeai as genai
from nltk.corpus import stopwords

# Download NLTK data
nltk.download('stopwords', quiet=True)

app = Flask(__name__)

# Global chatbot instance
chatbot_instance = None


class Chatbot:
    def __init__(self, api_key, url):
        self.url = url
        self.data = []
        self.ready = False
        self.crawl_data()
        self.sentence_transformer_model = SentenceTransformer('all-mpnet-base-v2')
        self.embeddings = self.sentence_transformer_model.encode(
            [item["cleaned"] for item in self.data]
        )
        genai.configure(api_key=api_key)
        self.gemini_model = genai.GenerativeModel("models/gemini-2.0-flash")
        self.ready = True

    def crawl_data(self):
        try:
            response = requests.get(self.url, timeout=30)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Could not fetch URL: {e}")

        soup = BeautifulSoup(response.content, "html.parser")
        tags_to_extract = ["h1", "h2", "h3", "p", "li"]
        segments = []
        current_segment = []

        for element in soup.find_all(tags_to_extract):
            text = element.text.strip()
            if not text:
                continue
            if element.name in ["h1", "h2", "h3"]:
                if current_segment:
                    segments.append(current_segment)
                current_segment = [text.upper() + ":"]
            elif element.name == "li":
                current_segment.append("- " + text.rstrip(".") + ";")
            else:
                current_segment.append(text)

        if current_segment:
            segments.append(current_segment)

        for segment in segments:
            text_block = " ".join(segment).strip()
            self.data.append({
                "original": text_block,
                "cleaned": self.clean(text_block)
            })

        if not self.data:
            raise Exception("No content could be extracted from the URL.")

    def clean(self, text):
        text = text.lower()
        text = re.sub(r'\S+@\S+\.\S+', 'email', text)
        text = re.sub(r'[^\w\s]', '', text)
        stop_words = set(stopwords.words('english'))
        text = ' '.join(word for word in text.split() if word not in stop_words)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def search_query(self, query, top_k=3):
        query_cleaned = self.clean(query)
        query_embedding = self.sentence_transformer_model.encode([query_cleaned])
        similarities = cosine_similarity(query_embedding, self.embeddings)
        top_indices = np.argsort(similarities[0])[::-1][:top_k]
        contexts = [self.data[idx]["original"] for idx in top_indices]
        scores = [float(similarities[0][idx]) for idx in top_indices]
        return contexts, scores

    def generate_answer(self, context, question):
        prompt = (
            f"You are a highly knowledgeable and detail-oriented assistant. "
            f"Begin your answer by addressing the general concept or definition of the question directly. "
            f"Then, if necessary, use the provided context to elaborate or refine your answer. "
            f"Ensure your response is accurate, detailed, and concise. "
            f"Do not include irrelevant information or assumptions not supported by the context.\n\n"
            f"Question:\n{question}\n\n"
            f"Context (if relevant):\n{context}\n\n"
            f"Answer:"
        )
        try:
            response = self.gemini_model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error generating answer: {e}"

    def make_request(self, question):
        start = time.time()
        results, scores = self.search_query(question, 3)
        context = "\n".join(
            [f"(Score: {score:.4f}) {item}" for item, score in zip(results, scores)]
        )
        answer = self.generate_answer(context, question)
        elapsed = time.time() - start
        sources = [
            {"text": item[:200] + "..." if len(item) > 200 else item, "score": round(score, 4)}
            for item, score in zip(results, scores)
        ]
        return {
            "answer": answer.strip(),
            "sources": sources,
            "time": round(elapsed, 2)
        }


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/status")
def status():
    if chatbot_instance and chatbot_instance.ready:
        return jsonify({"status": "ready", "url": chatbot_instance.url})
    return jsonify({"status": "not_initialized"})


@app.route("/api/configure", methods=["POST"])
def configure():
    global chatbot_instance
    data = request.get_json()
    url = data.get("url", "").strip()
    api_key = data.get("api_key", "").strip()

    if not url or not api_key:
        return jsonify({"error": "URL and API Key are required."}), 400

    try:
        chatbot_instance = Chatbot(api_key=api_key, url=url)
        return jsonify({
            "status": "ready",
            "message": f"Chatbot initialized! Crawled {len(chatbot_instance.data)} segments from the URL.",
            "segments": len(chatbot_instance.data)
        })
    except Exception as e:
        chatbot_instance = None
        return jsonify({"error": str(e)}), 500


@app.route("/api/chat", methods=["POST"])
def chat():
    global chatbot_instance
    if not chatbot_instance or not chatbot_instance.ready:
        return jsonify({"error": "Chatbot not initialized. Please configure it first."}), 400

    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Message is required."}), 400

    try:
        result = chatbot_instance.make_request(message)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
