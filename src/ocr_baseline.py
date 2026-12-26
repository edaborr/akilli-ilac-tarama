from pathlib import Path

import cv2
import pandas as pd
import pytesseract
from rapidfuzz import fuzz

import shutil

tesseract_path = shutil.which("tesseract") or shutil.which(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path
else:
    raise RuntimeError(
        "Tesseract bulunamadı. Lütfen Tesseract OCR kurulumunu kontrol edin."
    )

RAW_DIR = Path("data/raw")
TRUTH_CSV = Path("data/ground_truth.csv")
OUT_CSV = Path("results/baseline_ocr.csv")


def main():
    truth = pd.read_csv(TRUTH_CSV).set_index("ilac_id")
    rows = []

    for path in sorted(RAW_DIR.glob("*.jpg")):
        drug_id, condition = path.stem.split("_")
        image = cv2.imread(str(path))
        if image is None:
            print(f"{path.name}: OKUNAMADI")
            continue

        text = pytesseract.image_to_string(image, lang="tur+eng")
        clean_text = " ".join(text.split())

        expected = truth.loc[drug_id, "ilac_adi"]
        score = fuzz.partial_ratio(expected.lower(), clean_text.lower())

        rows.append(
            {
                "file": path.name,
                "drug_id": drug_id,
                "condition": condition,
                "expected": expected,
                "score": round(score, 1),
                "ocr_text": clean_text,
            }
        )
        print(f"{path.name:20} skor={score:5.1f}  okunan: {clean_text[:60]}")

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    print(f"\nKaydedildi: {OUT_CSV}")


if __name__ == "__main__":
    main()