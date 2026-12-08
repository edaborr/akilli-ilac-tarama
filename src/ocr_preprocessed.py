from pathlib import Path

import cv2
import pandas as pd
import pytesseract
from rapidfuzz import fuzz

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

PROCESSED_DIR = Path("data/processed")
TRUTH_CSV = Path("data/ground_truth.csv")
BASELINE_CSV = Path("results/baseline_ocr.csv")
OUT_CSV = Path("results/preprocessed_ocr.csv")


def main():
    truth = pd.read_csv(TRUTH_CSV).set_index("ilac_id")
    baseline_df = pd.read_csv(BASELINE_CSV).set_index("file")
    rows = []

    for path in sorted(PROCESSED_DIR.glob("*.jpg")):
        drug_id, condition = path.stem.split("_")
        image = cv2.imread(str(path))
        if image is None:
            print(f"{path.name}: OKUNAMADI")
            continue

        text = pytesseract.image_to_string(image, lang="tur+eng")
        clean_text = " ".join(text.split())

        expected = truth.loc[drug_id, "ilac_adi"]
        score = fuzz.partial_ratio(expected.lower(), clean_text.lower())

        base_score = baseline_df.loc[path.name, "score"] if path.name in baseline_df.index else None
        diff = round(score - base_score, 1) if base_score is not None else None

        rows.append(
            {
                "file": path.name,
                "drug_id": drug_id,
                "condition": condition,
                "expected": expected,
                "baseline_score": base_score,
                "preprocessed_score": round(score, 1),
                "diff": diff,
                "ocr_text": clean_text,
            }
        )
        diff_str = f"{diff:+5.1f}" if diff is not None else "  N/A"
        print(f"{path.name:20} once={base_score:5.1f}  sonra={score:5.1f}  fark={diff_str}")

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    print("\n--- ORTALAMA SKORLAR ---")
    print(f"Baseline ortalama    : {df['baseline_score'].mean():.1f}")
    print(f"Preprocessed ortalama: {df['preprocessed_score'].mean():.1f}")
    print(f"Ortalama fark        : {df['diff'].mean():+.1f}")
    print(f"\nKaydedildi: {OUT_CSV}")


if __name__ == "__main__":
    main()