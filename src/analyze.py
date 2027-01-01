import sys
import re
import shutil
from pathlib import Path

import cv2
import pytesseract
from rapidocr import RapidOCR

from src.matching import load_drugs, match_drug
from src.preprocess import preprocess_image


tesseract_path = shutil.which("tesseract") or shutil.which(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path
else:
    raise RuntimeError(
        "Tesseract bulunamadı. Lütfen Tesseract OCR kurulumunu kontrol edin."
    )

rapid_ocr = RapidOCR(params={"Global.log_level": "error"})


def full_name_found(text, drugs_df):
    """İlaç listesindeki bir ad metinde eksiksiz geçiyor mu?"""
    clean = re.sub(r"[^\w\s-]", " ", text)
    clean = " ".join(clean.split())
    return any(
        re.search(r"(?<!\w)" + re.escape(str(name)) + r"(?!\w)", clean, re.IGNORECASE)
        for name in drugs_df["drug_name"]
    )


def rapid_texts(image, drugs_df):
    """Derin öğrenme tabanlı OCR. Ad bulunana kadar farklı yön ve filtreleri dener."""
    texts = []
    for variant in (lambda: image, lambda: cv2.medianBlur(image, 3)):
        picture = variant()
        for rotation in (None, cv2.ROTATE_180, cv2.ROTATE_90_CLOCKWISE,
                         cv2.ROTATE_90_COUNTERCLOCKWISE):
            turned = picture if rotation is None else cv2.rotate(picture, rotation)
            text = " ".join(rapid_ocr(turned).txts or [])
            texts.append(text)
            if full_name_found(text, drugs_df):
                return texts
    return texts


def ocr_variants(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if max(gray.shape) < 1500:
        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    median = cv2.medianBlur(gray, 3)  # nokta gürültüsünü temizler
    h, w = median.shape
    rotated = [
        (cv2.warpAffine(median, cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1),
                        (w, h), borderValue=255), "--psm 11")
        for angle in (-20, -10, 10, 20)  # eğik kutular
    ]
    return rotated + [
        (median, ""),
        (median, "--psm 11"),  # dağınık yazıları arar
        (cv2.rotate(median, cv2.ROTATE_180), "--psm 11"),  # ters kutular
    ]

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

    # Görsel ön işleme
    processed = preprocess_image(image)

    # Orijinal görselden OCR
    original_text = pytesseract.image_to_string(
        image,
        lang="tur+eng"
    )

    # İşlenmiş görselden OCR
    raw_text = pytesseract.image_to_string(
        processed,
        lang="tur+eng"
    )

    # Terminalde iki sonucu karşılaştır
    print("\n========== OCR KARŞILAŞTIRMASI ==========")
    print("ORİJİNAL GÖRSEL OCR:")
    print(original_text)

    print("\nİŞLENMİŞ GÖRSEL OCR:")
    print(raw_text)
    print("=========================================\n")

    # Okunan metni temizle
    clean_text = " ".join(raw_text.split())

        # Farklı okumaları dene, en iyi eşleşmeyi seç
    texts = [clean_text, " ".join(original_text.split())]
    texts += rapid_texts(image, drugs_df)

    # Ad hâlâ bulunamadıysa Tesseract ile ek denemeler yap
    if not any(full_name_found(t, drugs_df) for t in texts):
        for variant, config in ocr_variants(image):
            text = pytesseract.image_to_string(variant, lang="tur+eng", config=config)
            texts.append(" ".join(text.split()))

    # "APRANAX: FORT" gibi okumalardaki noktalama işaretlerini temizle
    texts = [" ".join(re.sub(r"[^\w\s-]", " ", t).split()) for t in texts]

    best_key, result, best_text = None, None, ""
    for text in texts:
        candidate = match_drug(text, drugs_df, threshold=threshold)
        name = candidate.get("drug_name")
        full = bool(name) and re.search(
            r"(?<!\w)" + re.escape(name) + r"(?!\w)", text, re.IGNORECASE
        ) is not None
        key = (full, candidate.get("score") or 0)
        if best_key is None or key > best_key:
            best_key, result, best_text = key, candidate, text

    result["ocr_text"] = best_text
    result["original_ocr_text"] = " ".join(original_text.split())
    result["processed_ocr_text"] = best_text

    # Adın tamamı okunmadıysa (ör. çeşidi kesik kalmışsa) doğrulanmış sayma
    missing_part = None
    if result["status"] == "matched":
        name = result["drug_name"]
        words = " ".join(re.sub(r"[^\w\s-]", " ", best_text).split())
        if not re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", words, re.IGNORECASE):
            result["status"] = "uncertain"
            if name.split()[0].lower() in words.lower():
                missing_part = name.split()[0]

    # Emin olunmayan sonuçta yanlış ilaç bilgisi gösterme
    if result["status"] != "matched":
        result["drug_name"] = None
        result["score"] = 0.0
        result["active_ingredient"] = None
        result["usage_area"] = None
        result["warnings"] = [
            "İlaç doğrulanamadı. Lütfen kutuyu kontrol edin."
        ]

        if missing_part:
            result["warnings"] = [
                f"'{missing_part}' okundu ama ilacın tam adı görünmüyor. "
                "Adın tamamı görünecek şekilde yeniden çekin."
            ]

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