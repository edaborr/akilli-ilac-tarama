import sys
from pathlib import Path

import cv2
import pytesseract

from matching import load_drugs, match_drug
from preprocess import preprocess_image

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def analyze_image(image_path: str | Path, drugs_df=None, threshold: float = 75.0) -> dict:
    path = Path(image_path)
    if drugs_df is None:
        drugs_df = load_drugs()

    image = cv2.imread(str(path))
    if image is None:
        return {
            "status": "error",
            "drug_name": None,
            "score": 0.0,
            "ocr_text": "",
            "active_ingredient": None,
            "usage_area": None,
            "warnings": ["Görüntü dosyası okunamadı."],
        }

    processed = preprocess_image(image)
    raw_text = pytesseract.image_to_string(processed, lang="tur+eng")
    clean_text = " ".join(raw_text.split())

    result = match_drug(clean_text, drugs_df, threshold=threshold)
    result["ocr_text"] = clean_text
    return result


def main():
    if len(sys.argv) > 1:
        target = sys.argv[1]
    else:
        target = "data/raw/ilac01_ideal.jpg"

    out = analyze_image(target)
    print(f"Dosya       : {target}")
    print(f"Durum       : {out['status']} (skor: {out['score']})")
    print(f"İlaç        : {out['drug_name']}")
    print(f"Etken Madde : {out['active_ingredient']}")
    print(f"Kullanım    : {out['usage_area']}")
    print(f"OCR Metni   : {out['ocr_text'][:100]}")
    print(f"Uyarılar    : {out['warnings']}")


if __name__ == "__main__":
    main()