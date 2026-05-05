import json
import os
import re

INPUT_DIR = "data/raw/reviews"
OUTPUT_PATH = "data/processed/clean_reviews.json"

all_reviews = []


def clean_text(text):
    if not text:
        return ""

    text = text.lower()
    text = re.sub(r"\n+", " ", text)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^a-z0-9\s]", "", text)

    return text.strip()


def load_reviews(source):
    source_path = os.path.join(INPUT_DIR, source)

    for property_name in os.listdir(source_path):
        file_path = os.path.join(source_path, property_name, "all_reviews.json")

        if not os.path.exists(file_path):
            continue

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

            for r in data:
                cleaned = clean_text(r.get("text", ""))

                if cleaned:
                    all_reviews.append({
                        "property": r.get("property"),
                        "source": r.get("source"),
                        "text": cleaned
                    })


def deduplicate(reviews):
    seen = set()
    unique = []

    for r in reviews:
        key = r["text"]

        if key not in seen:
            seen.add(key)
            unique.append(r)

    return unique


def main():
    print("Loading Agoda reviews...")
    load_reviews("agoda")

    print("Loading Booking reviews...")
    load_reviews("booking")

    print(f"Total before dedup: {len(all_reviews)}")

    clean_data = deduplicate(all_reviews)

    print(f"Total after dedup: {len(clean_data)}")

    os.makedirs("data/processed", exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(clean_data, f, indent=2, ensure_ascii=False)

    print(f"Saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()