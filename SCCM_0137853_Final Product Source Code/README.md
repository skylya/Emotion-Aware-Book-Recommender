# SereneShelf – Emotion-Aware Book Recommender

## 1. Project Overview

**SereneShelf** is an emotion-aware book recommendation system that recommends books based on the user's emotional input and preferred recommendation mode.

The system uses a fine-tuned **DistilBERT emotion classification model** to identify the user's emotion. The detected emotion is then used together with **SentenceTransformer semantic embeddings** to recommend books that are relevant to the user's current emotional state.

SereneShelf provides two recommendation modes:

* **Match** – Recommends books that semantically match the user's current emotional state.
* **Uplift** – Recommends books intended to help shift the user's emotional state toward a more positive or suitable emotional experience.

---

## 2. System Workflow

The system follows this general workflow:

```text
User enters emotional text
          ↓
Input validation
          ↓
DistilBERT Emotion Classification
          ↓
Detected Emotion
          ↓
User selects Match / Uplift
          ↓
SentenceTransformer Semantic Embedding
          ↓
Cosine Similarity & Recommendation Scoring
          ↓
Retrieve Books from SQLite Database
          ↓
Display Recommended Books
```

---

## 3. Project Structure

```text
Final Product/
│
├── backend/
│   ├── distilbert_emotion_model/
│   │   ├── config.json
│   │   ├── model.safetensors
│   │   ├── special_tokens_map.json
│   │   ├── tokenizer_config.json
│   │   ├── training_args.bin
│   │   └── vocab.txt
│   │
│   ├── __pycache__/
│   │
│   ├── app.py
│   ├── book_embeddings.npy
│   ├── books.db
│   ├── create_db.py
│   ├── import_books.py
│   ├── label_encoder.pkl
│   ├── model_loader.py
│   └── recommendation.py
│
├── dataset/
│   └── books_preprocessed.csv
│
├── frontend/
│   ├── images/
│   ├── views/
│   ├── app.js
│   ├── index.html
│   └── style.css
│
└── requirements.txt
```

### Main Components

| File / Folder                       | Description                                                  |
| ----------------------------------- | ------------------------------------------------------------ |
| `backend/app.py`                    | Flask backend that provides the system API                   |
| `backend/model_loader.py`           | Loads the trained DistilBERT emotion classification model    |
| `backend/recommendation.py`         | Handles book recommendation and similarity calculations      |
| `backend/distilbert_emotion_model/` | Contains the fine-tuned DistilBERT model and tokenizer files |
| `backend/label_encoder.pkl`         | Stores the emotion label encoding used by the model          |
| `backend/book_embeddings.npy`       | Contains pre-computed semantic embeddings for the books      |
| `backend/books.db`                  | SQLite database containing the book information              |
| `backend/create_db.py`              | Script used to create the SQLite database                    |
| `backend/import_books.py`           | Script used to import book data into the database            |
| `dataset/books_preprocessed.csv`    | Preprocessed book dataset                                    |
| `frontend/index.html`               | Main frontend HTML page                                      |
| `frontend/app.js`                   | Frontend JavaScript and API communication                    |
| `frontend/style.css`                | Frontend styling                                             |
| `frontend/views/`                   | Additional frontend views                                    |
| `frontend/images/`                  | Images used by the application                               |
| `requirements.txt`                  | Python dependencies required to run the backend              |

---

## 4. Technologies Used

### Backend

* Python
* Flask
* SQLite
* Pandas
* NumPy
* Scikit-learn
* SentenceTransformers
* PyTorch
* Hugging Face Transformers

### Machine Learning

* DistilBERT for emotion classification
* SentenceTransformer for semantic embedding generation
* Cosine similarity for semantic matching

### Frontend

* HTML
* CSS
* JavaScript

---

## 5. Requirements

Before running the system, make sure the following are installed:

* Python 3.12 or compatible Python version
* Visual Studio Code or another code editor
* A modern web browser

The required Python packages are listed in:

```text
requirements.txt
```

---

## 6. Installation

### Step 1: Open the Project

Open the `Final Product` folder in Visual Studio Code.

Example:

```text
D:\Final Product
```

---

### Step 2: Open the Terminal

In Visual Studio Code, open:

**Terminal → New Terminal**

Navigate to the backend folder:

```powershell
cd backend
```

---

### Step 3: Install Required Dependencies

From the `Final Product` directory, install the required Python packages:

```powershell
pip install -r requirements.txt
```

If the terminal is already inside the `backend` folder, use:

```powershell
pip install -r ..\requirements.txt
```

---

## 7. Database

The project already contains the required SQLite database:

```text
backend/books.db
```

Therefore, **users do not need to create or import the database when running the submitted version of the system**.

The database is used by the recommendation system to retrieve book information.

The following scripts are included for database preparation purposes:

```text
create_db.py
import_books.py
```

These scripts were used during the development process and are **not required for normal execution of the submitted system**, since `books.db` is already provided.

---

## 8. Running the Backend

Navigate to the backend directory:

```powershell
cd backend
```

Run the Flask application:

```powershell
python app.py
```

If the application starts successfully, the terminal will display the Flask development server information.

The backend should remain running while using the frontend.

The system provides API functionality for:

```text
/predict
/recommend
```

The `/predict` endpoint is responsible for emotion prediction, while `/recommend` handles book recommendation requests.

---

## 9. Running the Frontend

After starting the backend, open the frontend folder:

```text
Final Product/
└── frontend/
    └── index.html
```

The frontend can be opened using Visual Studio Code.

### Recommended Method

Install and use the **Live Server** extension in Visual Studio Code.

1. Open `frontend/index.html`.
2. Right-click inside the file.
3. Select **Open with Live Server**.
4. The SereneShelf interface will open in the web browser.

Keep the Flask backend running in the terminal while using the frontend.

---

## 10. Using the System

### Step 1 – Enter Emotional Input

Enter a description of your current emotional state into the text input area.

For example:

```text
I have been feeling overwhelmed and exhausted lately because of my studies. 
I want to take a break from everything and find something peaceful and comforting 
to read before going to sleep.
```

### Step 2 – Select Recommendation Mode

Choose one of the available recommendation modes:

**Match**

Recommends books that are semantically related to the user's current emotional state.

**Uplift**

Recommends books intended to provide a more uplifting or emotionally suitable reading experience.

### Step 3 – Get Recommendations

Submit the input.

The system will:

1. Validate the input.
2. Predict the user's emotion using DistilBERT.
3. Generate a semantic embedding for the input.
4. Compare the input with pre-computed book embeddings.
5. Apply the selected recommendation strategy.
6. Retrieve relevant books from `books.db`.
7. Display the recommended books.

---

## 11. Machine Learning Components

### Emotion Classification

The system uses a fine-tuned **DistilBERT** model to classify the user's emotional input.

The trained model is stored in:

```text
backend/distilbert_emotion_model/
```

The directory contains the model weights, tokenizer configuration, vocabulary, and other required model files.

The emotion label mapping is stored separately in:

```text
backend/label_encoder.pkl
```

Both the trained model and label encoder are required for correct emotion prediction.

---

### Semantic Embedding

SereneShelf uses a **SentenceTransformer** model to convert textual input into numerical vector representations.

The user's input is compared with the pre-computed book embeddings stored in:

```text
backend/book_embeddings.npy
```

Semantic similarity is calculated using cosine similarity.

---

### Recommendation Strategy

The system supports two recommendation strategies.

#### Match Mode

Match Mode prioritizes semantic similarity between:

```text
User Emotional Input ↔ Book Description
```

Books with higher semantic similarity are ranked higher.

#### Uplift Mode

Uplift Mode combines semantic relevance with emotion-based genre alignment.

The recommendation scoring strategy is:

```text
Uplift Score =
30% Semantic Similarity
+
70% Genre Alignment
```

This allows the system to recommend books that are both semantically relevant and aligned with the desired emotional direction.

---

## 12. Important Files

The following files are required for the system to operate correctly:

```text
backend/
├── app.py
├── model_loader.py
├── recommendation.py
├── books.db
├── book_embeddings.npy
├── label_encoder.pkl
└── distilbert_emotion_model/
```

Do not remove or rename these files unless the corresponding paths in the Python code are also updated.

---

## 13. Troubleshooting

### Backend Does Not Start

Make sure you are inside the backend directory:

```powershell
cd backend
```

Then run:

```powershell
python app.py
```

If a package is missing, install the project dependencies:

```powershell
pip install -r ..\requirements.txt
```

---

### Frontend Does Not Display Recommendations

Make sure:

1. The Flask backend is running.
2. `python app.py` was executed successfully.
3. The frontend is opened after starting the backend.
4. `app.js` is communicating with the correct backend address.
5. `books.db` is located inside the `backend` folder.

---

### Database Error

Make sure the following file exists:

```text
backend/books.db
```

The submitted project already includes the database, so normally it should not be necessary to run `create_db.py` or `import_books.py`.

---

### Model Loading Error

Make sure the complete model directory exists:

```text
backend/distilbert_emotion_model/
```

The directory should contain the required DistilBERT model and tokenizer files.

Also make sure:

```text
backend/label_encoder.pkl
```

is present.

---

## 14. Quick Start

For users who only need to run the completed system:

### Terminal 1 – Backend

```powershell
cd "D:\Final Product\backend"
python app.py
```

### Frontend

Open:

```text
Final Product/frontend/index.html
```

using **Live Server** in Visual Studio Code.

Then open the URL provided by Live Server in your browser.

---

## 15. Notes

* The project is intended for local deployment.
* The provided `books.db` database is already populated and does not need to be recreated.
* The trained DistilBERT model is included in the project.
* The pre-computed book embeddings are included in `book_embeddings.npy`.
* No user login is required.
* No user account is required to use the recommendation system.
* The Flask backend must be running before making recommendation requests from the frontend.

---

## 16. Project Information

**Project Name:** SereneShelf – Emotion-Aware Book Recommender

**Project Type:** Final Year Project

**System Purpose:** Emotion-aware book recommendation

**Core Machine Learning Model:** Fine-tuned DistilBERT

**Recommendation Technique:** Semantic Embedding and Cosine Similarity

**Database:** SQLite

**Backend:** Flask

**Frontend:** HTML, CSS and JavaScript
