# -*- coding: utf-8 -*-
"""Core Chatbot class — handles web scraping, embedding, and Gemini AI."""

import re
import time
import numpy as np
import requests
import nltk
from bs4 import BeautifulSoup
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import google.generativeai as genai
from nltk.corpus import stopwords

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import DEFAULT_URL, EMBEDDING_MODEL, GEMINI_MODEL, TOP_K

# Download NLTK data
nltk.download("stopwords", quiet=True)


class Chatbot:
    """RAG Chatbot that crawls a webpage, creates embeddings, and answers
    questions using Google Gemini."""

    def __init__(self, api_key: str, url: str = DEFAULT_URL):
        self.url = url
        self.data: list[dict] = []
        self.ready = False

        # 1. Crawl & clean
        self.crawl_data()

        # 2. Build embeddings
        self.sentence_transformer_model = SentenceTransformer(EMBEDDING_MODEL)
        self.embeddings = self.sentence_transformer_model.encode(
            [item["cleaned"] for item in self.data]
        )

        # 3. Configure Gemini
        genai.configure(api_key=api_key)
        self.gemini_model = genai.GenerativeModel(GEMINI_MODEL)
        self.ready = True

    # ── Web Scraping ────────────────────────────────────────────────────

    def crawl_data(self) -> None:
        """Fetch the target URL and extract text segments."""
        try:
            response = requests.get(self.url, timeout=30)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Could not fetch URL: {e}")

        soup = BeautifulSoup(response.content, "html.parser")
        tags_to_extract = ["h1", "h2", "h3", "p", "li"]
        segments: list[list[str]] = []
        current_segment: list[str] = []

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
                "cleaned": self.clean(text_block),
            })

        if not self.data:
            raise Exception("No content could be extracted from the URL.")

    # ── Text Cleaning ───────────────────────────────────────────────────

    @staticmethod
    def clean(text: str) -> str:
        """Normalise and remove stop-words from *text*."""
        text = text.lower()
        text = re.sub(r"\S+@\S+\.\S+", "email", text)
        text = re.sub(r"[^\w\s]", "", text)
        stop_words = set(stopwords.words("english"))
        text = " ".join(word for word in text.split() if word not in stop_words)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    # ── Semantic Search ─────────────────────────────────────────────────

    def search_query(self, query: str, top_k: int = TOP_K):
        """Return the *top_k* most relevant segments for *query*."""
        query_cleaned = self.clean(query)
        query_embedding = self.sentence_transformer_model.encode([query_cleaned])
        similarities = cosine_similarity(query_embedding, self.embeddings)
        top_indices = np.argsort(similarities[0])[::-1][:top_k]
        contexts = [self.data[idx]["original"] for idx in top_indices]
        scores = [float(similarities[0][idx]) for idx in top_indices]
        return contexts, scores

    # ── Answer Generation ───────────────────────────────────────────────

    def generate_answer(self, context: str, question: str) -> str:
        """Ask Gemini to answer *question* given *context*."""
        prompt = (
            "You are a highly knowledgeable and detail-oriented assistant. "
            "Begin your answer by addressing the general concept or definition of the question directly. "
            "Then, if necessary, use the provided context to elaborate or refine your answer. "
            "Ensure your response is accurate, detailed, and concise. "
            "Do not include irrelevant information or assumptions not supported by the context.\n\n"
            f"Question:\n{question}\n\n"
            f"Context (if relevant):\n{context}\n\n"
            "Answer:"
        )
        try:
            response = self.gemini_model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error generating answer: {e}"

    # ── Public API ──────────────────────────────────────────────────────

    def make_request(self, question: str) -> dict:
        """Full pipeline: search → generate → return structured result."""
        start = time.time()
        results, scores = self.search_query(question, TOP_K)
        context = "\n".join(
            f"(Score: {score:.4f}) {item}"
            for item, score in zip(results, scores)
        )
        answer = self.generate_answer(context, question)
        elapsed = time.time() - start
        sources = [
            {
                "text": item[:200] + "..." if len(item) > 200 else item,
                "score": round(score, 4),
            }
            for item, score in zip(results, scores)
        ]
        return {
            "answer": answer.strip(),
            "sources": sources,
            "time": round(elapsed, 2),
        }
