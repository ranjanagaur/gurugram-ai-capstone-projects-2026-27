"""Text classifier for CivicVoice.

The training sentences are authored examples for the model. They are not
complaints filed with MCG, GMDA, or any other authority.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXAMPLES = [
    ("garbage pile beside the market lane", "waste"),
    ("trash bags left outside the bin", "waste"),
    ("litter around the bus stop", "waste"),
    ("overflowing dustbin near the school gate", "waste"),
    ("kachra collected on the corner", "waste"),
    ("dry leaves and plastic mixed in the heap", "waste"),
    ("waste not lifted since Monday", "waste"),
    ("open dump behind the shops", "waste"),
    ("no water in the tap since morning", "water"),
    ("supply came late and the tank is empty", "water"),
    ("pipeline leak outside the house", "water"),
    ("tanker did not arrive today", "water"),
    ("low pressure on the second floor", "water"),
    ("sewage smell from the water line", "water"),
    ("dirty water from the kitchen tap", "water"),
    ("supply interruption without a notice", "water"),
    ("deep pothole on the main road", "road"),
    ("broken footpath tiles near the crossing", "road"),
    ("road surface is cracked after the rain", "road"),
    ("signal not working at the junction", "road"),
    ("speed breaker is damaged", "road"),
    ("street edge has fallen away", "road"),
    ("patch on the road has opened again", "road"),
    ("uneven road near the school", "road"),
    ("drain is blocked and water is standing", "drainage"),
    ("waterlogging at the underpass", "drainage"),
    ("gutter overflow after a short shower", "drainage"),
    ("rainwater not draining from the lane", "drainage"),
    ("flooded stretch outside the colony gate", "drainage"),
    ("manhole cover missing on the drain", "drainage"),
    ("storm drain full of plastic", "drainage"),
    ("road flooded though the rain has stopped", "drainage"),
    ("streetlight is off on the whole lane", "streetlight"),
    ("lamp flickers and then goes dark", "streetlight"),
    ("no light near the park gate", "streetlight"),
    ("pole light broken after the wind", "streetlight"),
    ("dark stretch between two crossings", "streetlight"),
    ("street lamp hanging loose", "streetlight"),
    ("light stays on in the day and off at night", "streetlight"),
    ("several lamps out in this sector", "streetlight"),
    ("park gate is locked during the evening", "park"),
    ("broken bench in the neighbourhood garden", "park"),
    ("playground equipment is damaged", "park"),
    ("trees in the park need pruning", "park"),
    ("garden path is uneven", "park"),
    ("park toilet is closed", "park"),
    ("no drinking water point in the park", "park"),
    ("grass in the public garden is overgrown", "park"),
    ("stray dogs near the market", "other"),
    ("noise from a generator at night", "other"),
    ("encroachment on the footpath", "other"),
    ("stray cattle on the road", "other"),
    ("construction debris left on the lane", "other"),
    ("public toilet is unusable", "other"),
    ("signboard has fallen on the pavement", "other"),
    ("illegal parking blocking the gate", "other"),
]

NEGATIVE = {
    "broken", "blocked", "dirty", "delay", "empty", "overflow", "smell", "unsafe",
    "filthy", "pothole", "leak", "flooded", "dark", "damaged", "missing", "closed",
    "garbage", "trash", "waste", "waterlogging", "cracked", "off",
}
POSITIVE = {"clean", "fixed", "resolved", "working", "improved", "repaired", "clear"}


def sentiment(text: str) -> tuple[str, int]:
    tokens = [token.strip(".,!?").lower() for token in text.split()]
    score = sum(token in POSITIVE for token in tokens) - sum(token in NEGATIVE for token in tokens)
    if score > 0:
        return "positive", score
    if score < 0:
        return "negative", score
    return "neutral", score


def priority_score(category: str, sentiment_name: str) -> int:
    weight = {"waste": 2, "water": 3, "road": 3, "drainage": 3, "streetlight": 2, "park": 1, "other": 1}.get(category, 1)
    if sentiment_name == "negative":
        weight += 1
    return weight


def train(force: bool = False) -> dict:
    model_path = ROOT / "models" / "complaint_classifier.joblib"
    metrics_path = ROOT / "models" / "text_metrics.json"
    if model_path.exists() and metrics_path.exists() and not force:
        return json.loads(metrics_path.read_text(encoding="utf-8"))
    import joblib
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score, f1_score
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import Pipeline

    texts = [text for text, _ in EXAMPLES]
    labels = [label for _, label in EXAMPLES]
    train_text, test_text, train_y, test_y = train_test_split(
        texts, labels, test_size=0.25, random_state=42, stratify=labels
    )
    model = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            ("clf", LogisticRegression(max_iter=500)),
        ]
    )
    model.fit(train_text, train_y)
    predicted = model.predict(test_text)
    # The held-out score is kept. The file used by the app is then fit on every authored example.
    model.fit(texts, labels)
    metrics = {
        "task": "Classify authored civic sentences",
        "algorithm": "TF-IDF + logistic regression",
        "trained": True,
        "evaluation_domain": "authored_training_examples",
        "train_rows": len(train_text),
        "test_rows": len(test_text),
        "test_accuracy": float(accuracy_score(test_y, predicted)),
        "test_macro_f1": float(f1_score(test_y, predicted, average="macro")),
        "classes": sorted(set(labels)),
        "split": "Stratified 75/25 split of authored example sentences, seed 42. The saved file is refit on all of those examples after the score is calculated.",
        "limitation": (
            "The sentences were written for this project. They are not complaints submitted to MCG, GMDA, "
            "or any other authority. Accuracy describes this example set only."
        ),
        "seed": 42,
    }
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    corpus = ROOT / "data" / "processed" / "training_corpus.csv"
    corpus.parent.mkdir(parents=True, exist_ok=True)
    if not corpus.exists():
        import pandas as pd

        pd.DataFrame(
            {
                "text": texts,
                "category": labels,
                "data_origin": "authored_training_example",
            }
        ).to_csv(corpus, index=False)
    return metrics


def classify(text: str) -> dict:
    import joblib

    train()
    model = joblib.load(ROOT / "models" / "complaint_classifier.joblib")
    label = str(model.predict([text])[0])
    probabilities = model.predict_proba([text])[0]
    classes = list(model.classes_)
    confidence = float(max(probabilities))
    tone, score = sentiment(text)
    return {
        "category": label,
        "confidence": round(confidence, 3),
        "sentiment": tone,
        "sentiment_score": score,
        "priority": priority_score(label, tone),
        "classes": classes,
    }
