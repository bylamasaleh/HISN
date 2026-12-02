"""
تدريب نموذج كشف الروابط الخبيثة.
الاستخدام:  python train.py dataset.csv
الملف لازم يحتوي عمود الرابط (url / URL) وعمود التصنيف (label / Label / type / status).
"""
import sys
import json
import joblib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, ConfusionMatrixDisplay)
from sklearn.model_selection import train_test_split
from features import extract_features, FEATURE_NAMES

BAD = {"phishing", "bad", "malicious", "defacement", "malware", "1", "-1", "spam"}
GOOD = {"benign", "good", "legitimate", "0", "safe"}


def load(path):
    df = pd.read_csv(path)
    cols = {c.lower(): c for c in df.columns}
    url_col = next(cols[c] for c in ("url", "urls", "link") if c in cols)
    lab_col = next(cols[c] for c in ("label", "type", "status", "class", "result") if c in cols)

    df = df[[url_col, lab_col]].dropna().drop_duplicates(subset=url_col)
    lab = df[lab_col].astype(str).str.lower().str.strip()
    df = df[lab.isin(BAD | GOOD)].copy()
    df["y"] = lab[df.index].isin(BAD).astype(int)
    return df.rename(columns={url_col: "url"})[["url", "y"]]


def main(path):
    df = load(path)
    # عينة متوازنة لتسريع التدريب
    n = min(df.y.value_counts().min(), 50000)
    df = pd.concat([df[df.y == 0].sample(n, random_state=42),
                    df[df.y == 1].sample(n, random_state=42)])
    print(f"عدد العينات: {len(df)}  (آمن={n}, خبيث={n})")

    X = pd.DataFrame([extract_features(u) for u in df.url], columns=FEATURE_NAMES)
    y = df.y.values
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

    model = RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=42)
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)

    metrics = {
        "accuracy": accuracy_score(yte, pred),
        "precision": precision_score(yte, pred),
        "recall": recall_score(yte, pred),
        "f1": f1_score(yte, pred),
    }
    print(json.dumps(metrics, indent=2))
    json.dump(metrics, open("metrics.json", "w"), indent=2)

    # مصفوفة الارتباك
    ConfusionMatrixDisplay(confusion_matrix(yte, pred),
                           display_labels=["Safe", "Phishing"]).plot(cmap="Blues")
    plt.title("Confusion Matrix")
    plt.savefig("confusion_matrix.png", dpi=150, bbox_inches="tight")
    plt.close()

    # أهمية الخصائص
    imp = pd.Series(model.feature_importances_, index=FEATURE_NAMES).sort_values()
    imp.plot(kind="barh", figsize=(7, 5), color="#1f6feb")
    plt.title("Feature Importance")
    plt.savefig("feature_importance.png", dpi=150, bbox_inches="tight")
    plt.close()

    joblib.dump(model, "model.joblib")
    print("تم الحفظ: model.joblib, metrics.json, confusion_matrix.png, feature_importance.png")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("الاستخدام: python train.py dataset.csv")
    main(sys.argv[1])
