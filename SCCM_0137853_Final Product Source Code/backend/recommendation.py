import sqlite3
import numpy as np
import os

BASE_DIR = os.path.dirname(__file__)
embeddings_path = os.path.join(BASE_DIR, "book_embeddings.npy")
DB_PATH = os.path.join(BASE_DIR, "books.db")

embeddings = np.load(embeddings_path)

# =========================================================
# 1. MATCH LAYER (COSINE SIMILARITY)
# =========================================================
def search_books(query_embedding, top_k=3):

    query_norm = np.linalg.norm(query_embedding)
    if query_norm == 0:
        return []

    query_embedding = query_embedding / query_norm

    emb_norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    emb_norms[emb_norms == 0] = 1

    norm_embeddings = embeddings / emb_norms

    # cosine similarity compute
    scores = np.dot(norm_embeddings, query_embedding)

    # top books
    top_indices = np.argsort(scores)[::-1][:top_k]

    # connect database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    results = []

    # Retrieve books
    for idx in top_indices:
        idx = int(idx)

        cursor.execute("""
            SELECT book_id, title, description, genres
            FROM books
            ORDER BY book_id
            LIMIT 1 OFFSET ?
        """, (idx,))

        row = cursor.fetchone()

        if row:
            results.append({
                "book_id": row[0],
                "title": row[1],
                "description": row[2],
                "genres": row[3],
                "score": float(scores[idx])
            })

    conn.close()
    return results

# =========================================================
# 2. EMOTION TO UPLIFT CATEGORY
# =========================================================
EMOTION_TO_UPLIFT = {
    "joy": "jolly",
    "sadness": "comfort",
    "anger": "calm",
    "fear": "grounding",
    "love": "lovesick",
    "surprise": "curiosity"
}

# =========================================================
# 3. UPLIFT CATEGORY TO GENRES
# =========================================================

UPLIFT_TO_GENRES = {
       "jolly": [
        "Biography",
        "Memoir",
        "Self Help",
        "Personal Development",
        "Business",
        "Leadership",
        "Adventure",
        "History",
        "Science"
    ],

    "comfort": [
        "Fiction",
        "Contemporary",
        "Drama",
        "Family",
        "Romance",
        "Young Adult",
        "Classics",
        "Humor",
        "Fantasy",
        "Science Fiction",
        "Literary Fiction"
    ],

    "calm": [
        "Poetry",
        "Philosophy",
        "Nature",
        "Self Help",
        "Psychology",
        "Spirituality",
        "Religion",
        "Fantasy",
        "Science Fiction",
        "Classics"
    ],

    "grounding": [
        "Self Help",
        "Psychology",
        "Biography",
        "Memoir",
        "Personal Development",
        "Philosophy",
        "Mental Health",
        "Health"
    ],

    "lovesick": [
        "Romance",
        "Contemporary",
        "Young Adult",
        "Family",
        "Drama",
        "Contemporary Romance",
        "New Adult"
    ],

    "curiosity": [
        "Mystery",
        "Thriller",
        "Fantasy",
        "Science Fiction",
        "Adventure",
        "Historical Fiction",
        "Crime",
        "Horror",
        "Speculative Fiction",
        "Time Travel"
    ]
}

# =========================================================
# 4. GENRE PARSING HELPER
# =========================================================
def parse_genres(raw_genres):

    if isinstance(raw_genres, str):
        genres = raw_genres.replace("[", "").replace("]", "")
        genres = [g.strip().strip("'").strip('"') for g in genres.split(",") if g.strip()]
        return genres

    if isinstance(raw_genres, list):
        return raw_genres

    return []

# =========================================================
# 5. UPLIFT SCORING (HYBRID BLENDED APPROACH)
# =========================================================
def apply_uplift(results, emotion):

    emotion = emotion.lower().strip()

    uplift_category = EMOTION_TO_UPLIFT.get(emotion, "comfort")
    target_genres = set(UPLIFT_TO_GENRES.get(uplift_category, []))

    max_genres = len(target_genres) if target_genres else 1

    for book in results:

        genres = parse_genres(book.get("genres", ""))
        genre_set = set(genres)

        match_count = len(genre_set & target_genres)
        genre_score = match_count / max_genres

        # Keep track of everything for debugging 
        book["uplift_category"] = uplift_category
        book["match_count"] = match_count
        book["genre_score"] = genre_score

        # =====================================================
        # BLENDED SCORING
        # 70% weight on emotional genre alignment, 30% on semantic context
        # =====================================================
        semantic_weight = 0.3
        genre_weight = 0.7
        
        # book.get("score", 0) contains the raw cosine similarity score
        cosine_score = book.get("score", 0)
        
        book["final_score"] = (cosine_score * semantic_weight) + (genre_score * genre_weight)

    # Sort candidates by the new blended score
    results.sort(key=lambda x: x["final_score"], reverse=True)

    return results

# =========================================================
# 6. MATCH PIPELINE (semantic only)
# =========================================================
def recommend_match(query_embedding, top_k=3):
    return search_books(query_embedding, top_k=top_k)


# =========================================================
# 7. UPLIFT PIPELINE (EMOTION ONLY)
# =========================================================
def recommend_uplift(query_embedding, emotion, top_k=3):

    # still use semantic pool for diversity
    candidates = search_books(query_embedding, top_k=15)

    ranked = apply_uplift(candidates, emotion)

    return ranked[:top_k]

# =========================================================
# 8. MAIN RECOMMENDER (optional unified entry)
# =========================================================
def recommend(query_embedding, emotion=None, mode="match", top_k=3):

    if mode == "uplift" and emotion:
        return recommend_uplift(query_embedding, emotion, top_k)

    return recommend_match(query_embedding, top_k)