from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import sqlite3
import os

from sentence_transformers import SentenceTransformer
from recommendation import recommend   
from model_loader import predict_emotion
import joblib

app = Flask(__name__)
CORS(app)

# =========================
# PATH SETUP
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "books.db")

# =========================
# LOAD MODEL ONCE
# =========================
model = SentenceTransformer("all-MiniLM-L6-v2")

# =========================
# LOAD LABEL ENCODER
# =========================
label_encoder = joblib.load("label_encoder.pkl")


# =========================
# MAIN RECOMMENDATION API
# =========================
@app.route("/recommend", methods=["POST"])
def recommend_route():

    try:
        data = request.get_json(silent=True) or {}

        query = data.get("query", "")
        emotion = data.get("emotion", None)
        mode = data.get("mode", "match")
        top_k = data.get("top_k", 3)

        if not query:
            return jsonify({"error": "Query is required"}), 400

        query_embedding = model.encode(query)

        results = recommend(
            query_embedding=query_embedding,
            emotion=emotion,
            mode=mode,
            top_k=top_k
        )

        return jsonify({
            "query": query,
            "emotion": emotion,
            "mode": mode,
            "results": results
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
# =========================
# EMOTION PREDICTION
# =========================
@app.route("/predict", methods=["POST"])
def predict():

    data = request.json
    text = data["text"]

    result = predict_emotion(text, label_encoder)

    return jsonify(result)


# =========================
# GET BOOK BY ID
# =========================
@app.route("/book/<int:book_id>")
def get_book(book_id):

    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM books WHERE book_id = ?", (book_id,))
        row = cursor.fetchone()

        conn.close()

        if not row:
            return jsonify({"error": "Book not found"}), 404

        return jsonify(dict(row))

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================
# HOME
# =========================
@app.route("/")
def home():
    return jsonify({"message": "Book Recommendation API is running"})


# =========================
# RUN SERVER
# =========================
if __name__ == "__main__":
    app.run(debug=True)