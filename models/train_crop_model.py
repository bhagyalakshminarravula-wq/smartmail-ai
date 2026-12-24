import argparse
import csv
from pathlib import Path

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction import DictVectorizer
from sklearn.pipeline import Pipeline

NUMERIC_FIELDS = ("soil_ph", "temperature_c", "humidity_percent", "rainfall_mm")
CATEGORICAL_FIELDS = ("soil_type", "season")
REQUIRED_FIELDS = (*NUMERIC_FIELDS, *CATEGORICAL_FIELDS, "crop")


def load_training_rows(csv_path):
    rows = []
    with Path(csv_path).open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or not set(REQUIRED_FIELDS).issubset(reader.fieldnames):
            raise ValueError(f"CSV must include columns: {', '.join(REQUIRED_FIELDS)}")
        for line, row in enumerate(reader, start=2):
            try:
                features = {
                    "soil_ph": float(row["soil_ph"]),
                    "temperature_c": float(row["temperature_c"]),
                    "humidity_percent": float(row["humidity_percent"]),
                    "rainfall_mm": float(row["rainfall_mm"]),
                    "soil_type": row["soil_type"].strip(),
                    "season": row["season"].strip(),
                }
                crop = row["crop"].strip()
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Invalid feature value on CSV line {line}.") from exc
            if not crop or not features["soil_type"] or not features["season"]:
                raise ValueError(f"Crop, soil type, and season are required on CSV line {line}.")
            if not 0 <= features["soil_ph"] <= 14:
                raise ValueError(f"soil_ph is outside 0-14 on CSV line {line}.")
            if not -20 <= features["temperature_c"] <= 60:
                raise ValueError(f"temperature_c is outside -20-60 on CSV line {line}.")
            if not 0 <= features["humidity_percent"] <= 100:
                raise ValueError(f"humidity_percent is outside 0-100 on CSV line {line}.")
            if not 0 <= features["rainfall_mm"] <= 10000:
                raise ValueError(f"rainfall_mm is outside 0-10000 on CSV line {line}.")
            rows.append((features, crop))
    if len(rows) < 20 or len({crop for _, crop in rows}) < 2:
        raise ValueError("Provide at least 20 reviewed examples across at least two crop classes.")
    return rows


def train_model(csv_path, output_path):
    rows = load_training_rows(csv_path)
    model = Pipeline([
        ("features", DictVectorizer(sparse=False)),
        ("classifier", RandomForestClassifier(
            n_estimators=300,
            min_samples_leaf=2,
            class_weight="balanced",
            random_state=42,
        )),
    ])
    model.fit([features for features, _ in rows], [crop for _, crop in rows])
    target = Path(output_path).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, target)
    return target, len(rows), len(model.named_steps["classifier"].classes_)


def main():
    parser = argparse.ArgumentParser(
        description="Train a crop recommender from locally reviewed agronomic examples."
    )
    parser.add_argument("csv_path", help="Reviewed CSV with soil/climate features and crop labels")
    parser.add_argument("--output", default="models/crop_recommender.joblib")
    args = parser.parse_args()
    target, row_count, class_count = train_model(args.csv_path, args.output)
    print(f"Saved {class_count}-class model from {row_count} reviewed examples to {target}")
    print("Validate the model with local agronomists and held-out regional data before field use.")


if __name__ == "__main__":
    main()
