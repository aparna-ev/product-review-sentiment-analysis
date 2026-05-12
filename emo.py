
import pandas as pd
import numpy as np
import nltk
import re

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

nltk.download('stopwords')
from nltk.corpus import stopwords

# ==============================
# STEP 1: LOAD TXT DATASET
# ==============================
# Format: sentence;emotion

data = []
with open("train.txt", "r", encoding="utf-8") as file:
    for line in file:
        parts = line.strip().split(";")
        if len(parts) == 2:
            text, emotion = parts
            data.append([text, emotion])

df = pd.DataFrame(data, columns=["text", "emotion"])

print("Dataset Loaded:")
print(df.head())

# ==============================
# STEP 2: PREPROCESS TEXT
# ==============================
stop_words = set(stopwords.words('english'))

def preprocess(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z]', ' ', text)
    words = text.split()
    words = [w for w in words if w not in stop_words]
    return " ".join(words)

df["clean_text"] = df["text"].apply(preprocess)

# ==============================
# STEP 3: FEATURES
# ==============================
X = df["clean_text"]
y = df["emotion"]

# ==============================
# STEP 4: SPLIT DATA
# ==============================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ==============================
# STEP 5: TF-IDF
# ==============================
vectorizer = TfidfVectorizer(max_features=5000)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# ==============================
# STEP 6: TRAIN MODEL
# ==============================
model = LogisticRegression(max_iter=200)
model.fit(X_train_vec, y_train)

# ==============================
# STEP 7: EMOTION SCORE FUNCTION
# ==============================
def get_emotion_scores(text):
    clean = preprocess(text)
    vec = vectorizer.transform([clean])

    probs = model.predict_proba(vec)[0]
    labels = model.classes_

    scores = dict(zip(labels, probs))
    return scores

# ==============================
# STEP 8: TOP EMOTION
# ==============================
def get_top_emotion(text):
    scores = get_emotion_scores(text)
    return max(scores, key=scores.get)

# ==============================
# STEP 9: TEST LOOP
# ==============================
while True:
    user_input = input("\nEnter text (or 'exit'): ")
    if user_input.lower() == "exit":
        break

    scores = get_emotion_scores(user_input)

    print("\nEmotion Scores:")
    for emotion, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
        print(f"{emotion}: {score:.4f}")

    print("\nTop Emotion:", get_top_emotion(user_input))